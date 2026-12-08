"""Server-side grading for the certification exam.

Learner code runs in Pyodide (CPython compiled to WebAssembly) inside a Deno process that has no permissions
except reading the Pyodide files: no network, no file writes, no environment, no subprocesses. That is a real
isolation boundary (V8/WASM + Deno's permission system), with a wall-clock timeout on top.

shortcut: memory is bounded only by the timeout and the host; give the API container a memory limit
(or move grading to its own worker) before large public traffic.
If Deno is missing (local dev without `npm install` in backend/sandbox), it falls back to the older
CPython audit-hook jail, which is not a hard boundary; SKILLMIND_ENV=production refuses that fallback."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from .grader import HARNESS

TIMEOUT_S = 15  # includes ~2 s to boot Pyodide
# Each sandbox needs ~150 MB; cap how many run at once so a small server doesn't run out of memory.
_slots = threading.BoundedSemaphore(int(os.getenv("SKILLMIND_SANDBOX_CONCURRENCY", "2")))
MAX_OUTPUT = 8000
SANDBOX_DIR = Path(__file__).resolve().parent.parent / "sandbox"
PYODIDE_DIR = SANDBOX_DIR / "node_modules" / "pyodide"


def deno_path() -> str | None:
    for p in (os.getenv("SKILLMIND_DENO"), SANDBOX_DIR / "node_modules" / "deno" / ("deno.exe" if os.name == "nt" else "deno"), shutil.which("deno")):
        if p and Path(p).is_file() and PYODIDE_DIR.is_dir():
            return str(p)
    return None


def _parse(stdout: str, stderr: str) -> dict:
    marker = stdout.rfind("\x00RESULT")
    if marker == -1:
        tail = stderr.strip().splitlines()[-1][:200] if stderr.strip() else ""
        return {"ok": False, "stage": "run", "output": "", "error": "Your code stopped the grader unexpectedly." + (f" ({tail})" if tail else "")}
    try:
        result = json.loads(stdout[marker + len("\x00RESULT"):])
        result["output"] = str(result.get("output", ""))[:MAX_OUTPUT]
    except (ValueError, TypeError, AttributeError):
        return {"ok": False, "stage": "run", "output": "", "error": "The grader could not read your result."}
    return result


def _timeout() -> dict:
    return {"ok": False, "stage": "run", "output": "", "error": "Your code ran for too long and was stopped (check for a loop that never ends)."}


def _run(fn: str, code: str, arg) -> dict:
    payload = json.dumps({"harness": HARNESS, "fn": fn, "code": code, "tests": arg, "index_dir": str(PYODIDE_DIR) + os.sep})
    deno = deno_path()
    if deno is None:
        if os.getenv("SKILLMIND_ENV") == "production":
            raise RuntimeError("Exam sandbox (Deno + Pyodide) is not installed")
        return _grade_jail(payload)
    cmd = [deno, "run", "--no-prompt", "--no-remote", "--no-npm", "--no-config", "--no-lock", "--unstable-detect-cjs",
           "--v8-flags=--max-old-space-size=256", f"--allow-read={PYODIDE_DIR}", str(SANDBOX_DIR / "runner.mjs")]
    try:
        with _slots:
            proc = subprocess.run(cmd, input=payload, capture_output=True, text=True, encoding="utf-8", timeout=TIMEOUT_S,
                              env={"NO_COLOR": "1", "DENO_DIR": os.getenv("DENO_DIR", str(Path(tempfile.gettempdir()) / "skillmind-deno")),
                                   "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})
    except subprocess.TimeoutExpired:
        return _timeout()
    return _parse(proc.stdout, proc.stderr)


def grade(code: str, tests: str) -> dict:
    """Assert-style tests (sample tests). The result can be forged from inside, so never use it for certificates."""
    return _run("skillmind_run", code, tests)


def grade_cases(code: str, cases: list[dict]) -> dict:
    """Certificate grading: the sandbox only reports what the learner's code returned; the comparison with the
    expected values happens here, outside the sandbox, so forging a pass means knowing the hidden answers."""
    r = _run("skillmind_cases", code, [c["run"] for c in cases])
    if not r.get("ok"):
        return {k: r.get(k, "") for k in ("ok", "stage", "output", "error")} | {"ok": False}
    values = r.get("values")
    if not isinstance(values, list) or len(values) != len(cases):
        return {"ok": False, "stage": "test", "output": r["output"], "error": "The grader could not read your result."}
    for i, (case, got) in enumerate(zip(cases, values), 1):
        label = f"Hidden test {i}" + (f" ({case['hint']})" if case.get("hint") else "")
        if not isinstance(got, str) or got.startswith("!"):
            return {"ok": False, "stage": "test", "output": r["output"], "error": f"{label} raised {str(got)[1:]}"}
        try:
            ok = json.loads(got) == case["expect"]
        except ValueError:
            ok = False
        if not ok:
            return {"ok": False, "stage": "test", "output": r["output"], "error": f"{label} gave a wrong result."}
    return {"ok": True, "stage": "test", "output": r["output"], "error": ""}


# ---- fallback for local development only (not a hard security boundary) ----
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
run = ns[payload["fn"]]
sys.addaudithook(_hook)
print("\x00RESULT" + json.dumps(run(payload["code"], payload["tests"])))
'''


def _grade_jail(payload: str) -> dict:
    with tempfile.TemporaryDirectory(prefix="skillmind-exam-") as tmp:
        try:
            proc = subprocess.run([sys.executable, "-I", "-c", JAIL], input=payload, capture_output=True, text=True,
                                  timeout=5, cwd=tmp, env={"PYTHONIOENCODING": "utf-8", "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})
        except subprocess.TimeoutExpired:
            return _timeout()
    return _parse(proc.stdout, proc.stderr)
