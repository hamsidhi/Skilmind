"""Server-side grading for the certification exam: runs learner code in a separate, time-limited Python process.

shortcut: an audit-hook jail + timeout + throwaway directory stops casual abuse (no network, no subprocesses,
no files outside its temp dir) but is NOT a hard security boundary. Before a public launch, run this in a real
sandbox (container with no network / gVisor / a hosted code sandbox)."""
import json
import os
import subprocess
import sys
import tempfile

from .grader import HARNESS

TIMEOUT_S = 5
MAX_OUTPUT = 8000

JAIL = r'''
import sys, os, json
_ALLOWED_ROOTS = tuple(os.path.realpath(p) for p in {os.getcwd(), sys.base_prefix, sys.prefix})
_BLOCKED_IMPORTS = {"ctypes", "_ctypes", "socket", "_socket", "subprocess", "_posixsubprocess", "multiprocessing", "_winapi", "winreg", "_winreg"}
_BLOCKED_PREFIXES = ("socket.", "subprocess.", "os.system", "os.exec", "os.spawn", "os.posix_spawn", "os.startfile",
                     "os.fork", "os.kill", "os.chdir", "os.putenv", "os.unsetenv", "os.remove", "os.rmdir", "os.rename",
                     "shutil.", "ctypes.", "urllib.", "http.", "webbrowser.", "winreg.", "sys.addaudithook", "code.__new__")

def _hook(event, args):
    if event == "import" and args and str(args[0]).split(".")[0] in _BLOCKED_IMPORTS:
        raise PermissionError(f"Importing {args[0]} is not allowed in the exam")
    if event.startswith(_BLOCKED_PREFIXES):
        raise PermissionError(f"{event} is not allowed in the exam")
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        p = os.path.realpath(os.fsdecode(args[0]))
        if not p.startswith(_ALLOWED_ROOTS):
            raise PermissionError("Files outside your working folder are not accessible")

payload = json.loads(sys.stdin.read())
ns = {}
exec(payload["harness"], ns)
run = ns["skillmind_run"]
sys.addaudithook(_hook)
print("\x00RESULT" + json.dumps(run(payload["code"], payload["tests"])))
'''


def grade(code: str, tests: str) -> dict:
    with tempfile.TemporaryDirectory(prefix="skillmind-exam-") as tmp:
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-c", JAIL],
                input=json.dumps({"harness": HARNESS, "code": code, "tests": tests}),
                capture_output=True, text=True, timeout=TIMEOUT_S, cwd=tmp,
                env={"PYTHONIOENCODING": "utf-8", "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")},
            )
        except subprocess.TimeoutExpired:
            return {"ok": False, "stage": "run", "output": "", "error": f"Your code ran for more than {TIMEOUT_S} seconds (check for a loop that never ends)."}
    marker = proc.stdout.rfind("\x00RESULT")
    if marker == -1:
        return {"ok": False, "stage": "run", "output": "", "error": "Your code stopped the grader unexpectedly." + (f" ({proc.stderr.strip().splitlines()[-1][:200]})" if proc.stderr.strip() else "")}
    result = json.loads(proc.stdout[marker + len("\x00RESULT"):])
    result["output"] = result.get("output", "")[:MAX_OUTPUT]
    return result
