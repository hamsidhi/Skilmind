"""Exercise harness. The SAME Python source runs in the browser (Pyodide) and in backend tests,
so what learners see graded is exactly what the test suite checks."""

HARNESS = r'''
import sys, io, traceback, json as _json

def _skillmind_exec(user_code):
    """Run the learner's code; returns (namespace, printed output, error result or None)."""
    ns = {"__name__": "__main__"}
    buf, old = io.StringIO(), sys.stdout
    sys.stdout = buf
    try:
        exec(compile(user_code, "your_code.py", "exec"), ns)
    except BaseException as e:
        sys.stdout = old
        line = next((f.lineno for f in reversed(traceback.extract_tb(e.__traceback__)) if f.filename == "your_code.py"), getattr(e, "lineno", None))
        where = f" (line {line})" if line else ""
        return ns, buf.getvalue(), {"ok": False, "stage": "run", "output": buf.getvalue(), "error": f"{type(e).__name__}{where}: {e}"}
    finally:
        sys.stdout = old
    return ns, buf.getvalue(), None

def __raises(f, *a, **k):
    try:
        f(*a, **k)
    except Exception as e:
        return type(e).__name__
    return None

def skillmind_cases(user_code, exprs):
    """Exam mode: evaluate each expression and return its JSON. Expected values never enter the sandbox."""
    ns, out, err = _skillmind_exec(user_code)
    if err:
        return err
    ns["__raises"] = __raises
    values, old = [], sys.stdout
    sys.stdout = io.StringIO()
    try:
        for e in exprs:
            try:
                values.append(_json.dumps(eval(e, ns), sort_keys=True))
            except BaseException as x:
                values.append("!" + type(x).__name__ + ": " + str(x)[:200])
    finally:
        sys.stdout = old
    return {"ok": True, "stage": "test", "output": out, "error": "", "values": values}

def skillmind_run(user_code, tests):
    ns, out, err = _skillmind_exec(user_code)
    if err:
        return err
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


def run_cases(user_code: str, exprs: list[str]) -> dict:
    """CPython twin of the exam-mode runner (used by tests)."""
    ns: dict = {}
    exec(HARNESS, ns)
    return ns["skillmind_cases"](user_code, exprs)
