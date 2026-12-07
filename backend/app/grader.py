"""Exercise harness. The SAME Python source runs in the browser (Pyodide) and in backend tests,
so what learners see graded is exactly what the test suite checks."""

HARNESS = r'''
import sys, io, traceback

def skillmind_run(user_code, tests):
    ns = {"__name__": "__main__"}
    buf, old = io.StringIO(), sys.stdout
    sys.stdout = buf
    try:
        exec(compile(user_code, "your_code.py", "exec"), ns)
    except BaseException as e:
        sys.stdout = old
        line = next((f.lineno for f in reversed(traceback.extract_tb(e.__traceback__)) if f.filename == "your_code.py"), getattr(e, "lineno", None))
        where = f" (line {line})" if line else ""
        return {"ok": False, "stage": "run", "output": buf.getvalue(), "error": f"{type(e).__name__}{where}: {e}"}
    finally:
        sys.stdout = old
    out = buf.getvalue()
    if not tests:
        return {"ok": True, "stage": "run", "output": out, "error": ""}
    ns["__out"], ns["__code"] = out, user_code
    try:
        exec(tests, ns)
    except AssertionError as e:
        return {"ok": False, "stage": "test", "output": out, "error": str(e) or "A check failed."}
    except BaseException as e:
        return {"ok": False, "stage": "test", "output": out, "error": f"{type(e).__name__}: {e}"}
    return {"ok": True, "stage": "test", "output": out, "error": ""}
'''


def run_exercise(user_code: str, tests: str) -> dict:
    """CPython twin of the browser runner (used by tests)."""
    ns: dict = {}
    exec(HARNESS, ns)
    return ns["skillmind_run"](user_code, tests)
