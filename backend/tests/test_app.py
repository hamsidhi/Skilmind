import json
import os
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ["SKILLMIND_DB"] = os.path.join(_tmp, "test.db")
os.environ["SKILLMIND_KEY_DIR"] = os.path.join(_tmp, "keys")
for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "SKILLMIND_USE_PROFILE"):
    os.environ.pop(k, None)  # tests always use offline lessons

import pytest
from fastapi.testclient import TestClient

from app import credential, mastery, profile, sandbox, tutor
from app.grader import run_cases, run_exercise
from app.main import BY_ID, CONCEPTS, COURSE, EXAM, PROBLEMS, app

# A correct solution for every exercise: proves each exercise is solvable and its tests are right.
SOLUTIONS = {
    "m1c1": 'print("Hello, SkillMind!")\nprint("I am learning Python")\n',
    "m1c2": '# total of two items\ntotal = 150 + 150\nprint("Total:", total)\n',
    "m1c3": 'def greet(name, city):\n    return f"Welcome {name} from {city}!"\n',
    "m2c1": "coins = 50\ncoins += 25\ndoubled = coins * 2\n",
    "m2c2": "def next_year_age(age_text):\n    return int(age_text) + 1\n",
    "m2c3": "def clean_email(raw):\n    return raw.strip().lower()\n",
    "m2c4": 'def result_line(score):\n    passed = score >= 40\n    return f"Score: {score} | Passed: {passed}"\n',
    "m3c1": "def teams(people, size):\n    return people // size, people % size\n",
    "m3c2": "def is_eligible(age):\n    return 18 <= age <= 60\n",
    "m3c3": "def gets_scholarship(marks, attendance, topper):\n    return (marks >= 85 and attendance >= 75) or topper\n",
    "m3c4": "def cart_total(price, qty, discount):\n    total = 0\n    total += price * qty\n    total -= discount\n    return total\n",
}

EXAM_SOLUTIONS = json.loads((Path(__file__).parent / "exam_solutions.json").read_text(encoding="utf-8"))
SOLUTIONS |= json.loads((Path(__file__).parent / "solutions_part2.json").read_text(encoding="utf-8"))

ALL_ANSWERS = {q["id"]: 0 for q in profile.QUESTIONS} | {"mt_explain": 0, "mt_order": 0}


@pytest.fixture(autouse=True)
def _tmp_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # file-handling exercises write files


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


# ---------- content ----------
def test_every_concept_has_a_solution():
    assert set(SOLUTIONS) == set(BY_ID)


@pytest.mark.parametrize("cid", list(SOLUTIONS))
def test_exercise_solution_passes(cid):
    r = run_exercise(SOLUTIONS[cid], BY_ID[cid]["exercise"]["tests"])
    assert r["ok"], r


@pytest.mark.parametrize("cid", list(SOLUTIONS))
def test_starter_code_does_not_pass(cid):
    r = run_exercise(BY_ID[cid]["exercise"]["starter"], BY_ID[cid]["exercise"]["tests"])
    assert not r["ok"], f"{cid}: starter code already passes"


@pytest.mark.parametrize("c", CONCEPTS, ids=lambda c: c["id"])
def test_concept_shape(c):
    for k in ("title", "objectives", "facts", "hook", "analogy", "formal", "example", "example_output", "pitfall"):
        assert c[k], (c["id"], k)
    assert len(c["quiz"]) >= 2
    for q in c["quiz"]:
        assert 0 <= q["answer"] < len(q["options"]) and q["why"]


@pytest.mark.parametrize("c", CONCEPTS, ids=lambda c: c["id"])
def test_worked_example_output_is_true(c):
    r = run_exercise(c["example"], "")
    assert r["ok"] and r["output"] == c["example_output"] + "\n", (c["id"], r)


def test_runner_reports_errors_with_line():
    r = run_exercise("x = 1\nprint(y)\n", "")
    assert not r["ok"] and r["stage"] == "run" and "NameError (line 2)" in r["error"]
    r = run_exercise("print('hi'\n", "")
    assert not r["ok"] and "SyntaxError" in r["error"]


# ---------- profile / mastery ----------
def test_profile_extremes_and_labels():
    practical = profile.build_profile({"q_new_gadget": 0, "q_speed": 0, "mt_order": 0}, 20, 1)["dims"]
    theory = profile.build_profile({"q_new_gadget": 1, "q_speed": 1, "mt_order": 1}, 300, 4)["dims"]
    assert practical["approach"] > 0.5 > theory["approach"]
    assert practical["pace"] > 0.5 > theory["pace"]
    assert profile.persona_label(practical)["label"] == "The Builder"
    assert profile.persona_label(theory)["label"] == "The Thinker"
    assert profile.teaching_style(practical)["order"] == "practice_first"
    assert profile.teaching_style(theory)["order"] == "theory_first"


def test_dims_stay_in_range():
    d = {k: 1.0 for k in profile.DIMENSIONS}
    for _ in range(50):
        d = profile.apply_event(d, "exercise_fast_pass")
    assert all(0 <= v <= 1 for v in d.values())


def test_explain_differently_flips_abstraction():
    dims = {"approach": 0.5, "pace": 0.5, "abstraction": 0.2, "session": 0.5}
    assert profile.teaching_style(dims, 0)["explain"] == "analogy"
    assert profile.teaching_style(dims, 1)["explain"] == "formal"


def test_mastery_needs_exercise_and_quiz():
    m = mastery.update(0, "exercise", True)
    assert m < mastery.MASTERED
    m = mastery.update(mastery.update(m, "quiz", True), "quiz", True)
    assert m >= mastery.MASTERED
    assert mastery.update(0, "quiz", True) < mastery.MASTERED


def test_offline_lessons_differ_by_style():
    c = BY_ID["m2c1"]
    p = tutor.offline_lesson(c, {"order": "practice_first", "depth": "concise", "explain": "analogy", "length": "short"})
    t = tutor.offline_lesson(c, {"order": "theory_first", "depth": "step_by_step", "explain": "formal", "length": "full"})
    assert p.index("## The problem") < p.index("## The idea")
    assert t.index("## The idea") < t.index("## The problem")
    assert c["analogy"] in p and c["formal"] in t


# ---------- API ----------
def signup(client, email, name="Asha"):
    r = client.post("/api/learners", json={"name": name, "email": email, "password": "correct-horse-1",
                                            "answers": ALL_ANSWERS, "coding_seconds": 30, "coding_attempts": 1})
    assert r.status_code == 201, r.text
    body = r.json()
    return body["learner"], {"Authorization": f"Bearer {body['token']}"}


def master_everything(client, lid, h):
    for c in CONCEPTS:
        client.post(f"/api/learners/{lid}/concepts/{c['id']}/exercise", json={"passed": True, "attempts": 1, "seconds": 40}, headers=h)
        for i, q in enumerate(c["quiz"]):
            client.post(f"/api/learners/{lid}/concepts/{c['id']}/quiz", json={"question": i, "choice": q["answer"]}, headers=h)


def test_full_learner_journey(client):
    assert client.get("/api/health").json()["ok"]
    ob = client.get("/api/onboarding").json()
    assert "effects" not in ob["questions"][0]["options"][0]  # scoring stays server-side

    course = client.get("/api/course").json()
    assert "answer" not in course["modules"][0]["concepts"][0]["quiz"][0]  # answers stay server-side
    assert "skillmind_run" in course["harness"]

    learner, h = signup(client, "asha@example.com")
    lid = learner["id"]
    assert learner["next_concept"] == "m1c1" and learner["persona"]["label"]

    assert client.get(f"/api/learners/{lid}/lessons/m2c1", headers=h).status_code == 403  # locked

    lesson = client.get(f"/api/learners/{lid}/lessons/m1c1", headers=h).json()
    assert lesson["source"] == "offline" and "print" in lesson["markdown"]
    alt = client.get(f"/api/learners/{lid}/lessons/m1c1?variant=1", headers=h).json()
    assert alt["style"]["explain"] != lesson["style"]["explain"] and alt["markdown"] != lesson["markdown"]

    bad = client.post(f"/api/learners/{lid}/concepts/m1c1/quiz", json={"question": 0, "choice": 3}, headers=h).json()
    assert bad["correct"] is False and bad["why"]
    client.post(f"/api/learners/{lid}/concepts/m1c1/exercise", json={"passed": True, "attempts": 1, "seconds": 40}, headers=h)
    for i in range(2):
        r = client.post(f"/api/learners/{lid}/concepts/m1c1/quiz", json={"question": i, "choice": BY_ID["m1c1"]["quiz"][i]["answer"]}, headers=h).json()
        assert r["correct"]
    me = client.get(f"/api/learners/{lid}", headers=h).json()
    assert me["mastery"]["m1c1"] >= mastery.MASTERED and me["next_concept"] == "m1c2"

    ev = client.post(f"/api/learners/{lid}/events", json={"type": "jumped_to_practice", "concept_id": "m1c2"}, headers=h).json()
    assert ev["dims"]["approach"] >= me["dims"]["approach"]

    s = client.patch(f"/api/learners/{lid}/settings", json={"language": "hinglish"}, headers=h).json()
    assert s["language"] == "hinglish"
    assert client.patch(f"/api/learners/{lid}/settings", json={"language": "klingon"}, headers=h).status_code == 422


def test_auth(client):
    learner, h = signup(client, "ravi@example.com", "Ravi")
    lid = learner["id"]
    assert client.get(f"/api/learners/{lid}").status_code == 401  # no token
    assert client.get(f"/api/learners/{lid}", headers={"Authorization": "Bearer nope"}).status_code == 401
    other, h2 = signup(client, "meera@example.com", "Meera")
    assert client.get(f"/api/learners/{lid}", headers=h2).status_code == 403  # someone else's token
    # duplicate email, bad email, short password
    dup = client.post("/api/learners", json={"name": "R", "email": "RAVI@example.com", "password": "12345678", "answers": ALL_ANSWERS})
    assert dup.status_code == 409
    assert client.post("/api/learners", json={"name": "R", "email": "not-an-email", "password": "12345678", "answers": ALL_ANSWERS}).status_code == 422
    assert client.post("/api/learners", json={"name": "R", "email": "r@x.io", "password": "short", "answers": ALL_ANSWERS}).status_code == 422
    # login / logout
    assert client.post("/api/auth/login", json={"email": "ravi@example.com", "password": "wrong-pass"}).status_code == 401
    tok = client.post("/api/auth/login", json={"email": " Ravi@Example.com", "password": "correct-horse-1"}).json()["token"]
    h3 = {"Authorization": f"Bearer {tok}"}
    assert client.get(f"/api/learners/{lid}", headers=h3).status_code == 200
    client.post("/api/auth/logout", headers=h3)
    assert client.get(f"/api/learners/{lid}", headers=h3).status_code == 401


def test_validation(client):
    assert client.post("/api/learners", json={"name": "X", "email": "x@y.io", "password": "12345678", "answers": {"q_speed": 0}}).status_code == 422
    assert client.post("/api/learners", json={"name": "X", "email": "x@y.io", "password": "12345678", "answers": ALL_ANSWERS | {"q_speed": 9}}).status_code == 422
    assert client.post("/api/learners", json={"name": "", "email": "x@y.io", "password": "12345678", "answers": ALL_ANSWERS}).status_code == 422
    learner, h = signup(client, "val@example.com")
    assert client.post(f"/api/learners/{learner['id']}/events", json={"type": "hack"}, headers=h).status_code == 422


# ---------- exam, sandbox, certificate ----------
GOOD_EXPLANATION = ("I sort the names with sorted and a key lambda using negative marks so the highest come first, and the name "
                    "breaks a tie in alphabetical order. I use a dict with self, raise ValueError for a bad price or qty, "
                    "apply the discount over 1000 and round. I lower the text, replace punctuation, split, count with get in a for loop.")


@pytest.mark.parametrize("pid", list(EXAM_SOLUTIONS))
def test_exam_solutions_pass_hidden_and_sample_tests(pid):
    p = PROBLEMS[pid]
    assert run_exercise(EXAM_SOLUTIONS[pid], p["sample_tests"])["ok"]
    values = run_cases(EXAM_SOLUTIONS[pid], [c["run"] for c in p["hidden_cases"]])["values"]
    assert [json.loads(v) for v in values] == [c["expect"] for c in p["hidden_cases"]]
    assert sandbox.grade_cases(EXAM_SOLUTIONS[pid], p["hidden_cases"])["ok"]
    assert not sandbox.grade_cases(p["starter"], p["hidden_cases"])["ok"]


HAS_DENO = sandbox.deno_path() is not None
needs_deno = pytest.mark.skipif(not HAS_DENO, reason="run `npm install` in backend/sandbox")


@needs_deno
def test_deno_sandbox_blocks_host_access():
    attacks = [
        "import js; js.Function('return Deno.readTextFileSync(\"C:/Windows/win.ini\")')()",
        "import js; js.Function('return Deno.readTextFileSync(\"/etc/passwd\")')()",
        "import js; js.Function('return Deno.writeTextFileSync(\"pwned.txt\", \"x\")')()",
        "import js; js.Function('return Deno.env.toObject()')()",
        "import js; js.Function('return new Deno.Command(\"C:/Windows/System32/cmd.exe\").outputSync()')()",
        "import js; js.Function('return new Deno.Command(\"/bin/sh\").outputSync()')()",
    ]
    for code in attacks:
        r = sandbox.grade(code, "")
        assert not r["ok"] and "NotCapable" in r["error"], (code, r)
    # network, ffi etc. are async or indirect; check that Deno grants nothing (with --no-prompt, "prompt" means denied)
    perms = sandbox.grade("import js; print(js.Function('return [\"read\",\"write\",\"net\",\"env\",\"run\",\"ffi\",\"sys\",\"import\"]"
                          ".map(n => Deno.permissions.querySync({name: n}).state).join(\" \")')())", "")
    assert perms["ok"] and "granted" not in perms["output"] and perms["output"].count("prompt") == 8, perms
    assert not Path("pwned.txt").exists()
    assert "too long" in sandbox.grade(LOOP, "")["error"]


LOOP = "while True:\n    pass\n"


def test_exam_grading_cannot_be_forged():
    cases = PROBLEMS["p1"]["hidden_cases"]
    always_equal = "class Any:\n    def __eq__(self, o): return True\ndef top_scorers(s, n):\n    return Any()\n"
    assert not sandbox.grade_cases(always_equal, cases)["ok"]
    hardcoded = 'def top_scorers(s, n):\n    return ["Asha", "Meera", "John"]\n'  # passes the sample, not the hidden cases
    assert not sandbox.grade_cases(hardcoded, cases)["ok"]
    if HAS_DENO:  # writes a fake "all passed" straight to the grader's output, then exits
        forged = ("import js\njs.Function('Deno.stdout.writeSync(new TextEncoder().encode(\"\\\\u0000RESULT\" + "
                  "JSON.stringify({ok: true, error: \"\", output: \"\", values: [\"1\", \"1\", \"1\", \"1\", \"1\"]}))); Deno.exit(0)')()\n")
        assert not sandbox.grade_cases(forged, cases)["ok"]
        forged_right_shape = forged.replace('[\\"1\\", \\"1\\", \\"1\\", \\"1\\", \\"1\\"]', "[]")
        assert not sandbox.grade_cases(forged_right_shape, cases)["ok"]


def test_fallback_jail_blocks_escape_and_infinite_loops(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "deno_path", lambda: None)
    secret = tmp_path / "secret.txt"
    secret.write_text("TOP SECRET")
    r = sandbox.grade(f"print(open({str(secret)!r}).read())", "")
    assert not r["ok"] and "PermissionError" in r["error"]
    assert not sandbox.grade("import subprocess", "")["ok"]
    assert not sandbox.grade("import socket", "")["ok"]
    assert not sandbox.grade("import os\nos.system('echo hi')", "")["ok"]
    assert "too long" in sandbox.grade(LOOP, "")["error"]
    assert sandbox.grade_cases(EXAM_SOLUTIONS["p3"], PROBLEMS["p3"]["hidden_cases"])["ok"]
    monkeypatch.setenv("SKILLMIND_ENV", "production")
    with pytest.raises(RuntimeError):
        sandbox.grade("print(1)", "")


def test_viva_rule_based():
    assert tutor.rule_based_viva("it works", ["sort"])["score"] < 6
    assert tutor.rule_based_viva(GOOD_EXPLANATION, ["sort", "key", "tie", "alphabetical"])["score"] >= 6


def test_exam_certificate_and_talent(client):
    learner, h = signup(client, "cert@example.com", "Priya")
    lid = learner["id"]
    answers = {pid: {"code": code, "explanation": GOOD_EXPLANATION} for pid, code in EXAM_SOLUTIONS.items()}
    assert client.post(f"/api/learners/{lid}/exam", json={"answers": answers}, headers=h).status_code == 403  # not eligible yet
    master_everything(client, lid, h)
    ex = client.get(f"/api/learners/{lid}/exam", headers=h).json()
    assert ex["eligible"] and "hidden_cases" not in ex["problems"][0]

    wrong = {**answers, "p1": {"code": EXAM["problems"][0]["starter"], "explanation": GOOD_EXPLANATION}}
    r = client.post(f"/api/learners/{lid}/exam", json={"answers": wrong}, headers=h).json()
    assert r["passed"] is False and r["certificate_id"] is None

    r = client.post(f"/api/learners/{lid}/exam", json={"answers": answers}, headers=h).json()
    assert r["passed"] is True, r
    cid = r["certificate_id"]
    cert = client.get(f"/api/certificates/{cid}").json()
    assert cert["verified"] is True
    subj = cert["credential"]["credentialSubject"]
    assert subj["name"] == "Priya" and len(subj["skillTranscript"]) == len(COURSE["modules"])

    tampered = json.loads(json.dumps(cert["credential"]))
    tampered["credentialSubject"]["name"] = "Someone Else"
    assert client.post("/api/certificates/verify", json=tampered).json()["verified"] is False
    assert client.post("/api/certificates/verify", json=cert["credential"]).json()["verified"] is True
    assert client.get(f"/api/learners/{lid}", headers=h).json()["certificate_id"] == cid

    assert all(t["certificate_id"] != cid for t in client.get("/api/talent").json())  # private by default
    client.patch(f"/api/learners/{lid}/settings", json={"public_profile": True}, headers=h)
    assert any(t["certificate_id"] == cid for t in client.get("/api/talent").json())


def test_base58_roundtrip():
    for data in (b"", b"\0\0abc", bytes(range(64))):
        assert credential.b58decode(credential.b58encode(data)) == data


# ---------- Phase 4: login safety, admin, feedback ----------
@pytest.fixture(autouse=True)
def _fresh_rate_limits():
    from app import auth
    auth._hits.clear()


def test_email_verification_and_exam_gate(client, monkeypatch):
    r = client.post("/api/learners", json={"name": "Vee", "email": "vee@example.com", "password": "correct-horse-1", "answers": ALL_ANSWERS})
    body = r.json()
    lid, h = body["learner"]["id"], {"Authorization": f"Bearer {body['token']}"}
    assert body["learner"]["email_verified"] is False and "/verify?token=" in body["dev_link"]
    master_everything(client, lid, h)
    answers = {pid: {"code": code, "explanation": GOOD_EXPLANATION} for pid, code in EXAM_SOLUTIONS.items()}
    monkeypatch.setenv("SMTP_HOST", "smtp.invalid")  # once email works, the certificate needs a verified address
    monkeypatch.setattr("app.mailer.send", lambda *a: None)
    r = client.post(f"/api/learners/{lid}/exam", json={"answers": answers}, headers=h)
    assert r.status_code == 403 and "confirm your email" in r.json()["detail"]
    assert client.post(f"/api/learners/{lid}/resend-verification", headers=h).json()["dev_link"] is None  # never leaked with SMTP on
    monkeypatch.delenv("SMTP_HOST")
    token = client.post(f"/api/learners/{lid}/resend-verification", headers=h).json()["dev_link"].split("token=")[1]
    assert client.post("/api/auth/verify", json={"token": body["dev_link"].split("token=")[1]}).status_code == 400  # replaced by newer link
    assert client.post("/api/auth/verify", json={"token": token}).status_code == 200
    assert client.post("/api/auth/verify", json={"token": token}).status_code == 400  # single use
    assert client.get(f"/api/learners/{lid}", headers=h).json()["email_verified"] is True
    monkeypatch.setenv("SMTP_HOST", "smtp.invalid")
    assert client.post(f"/api/learners/{lid}/exam", json={"answers": answers}, headers=h).json()["passed"] is True


def test_password_reset_logs_out_everywhere(client):
    learner, h = signup(client, "reset@example.com")
    assert client.post("/api/auth/forgot", json={"email": "nobody@example.com"}).json() == {"ok": True, "dev_link": None}
    link = client.post("/api/auth/forgot", json={"email": "Reset@Example.com"}).json()["dev_link"]
    token = link.split("token=")[1]
    assert client.post("/api/auth/reset", json={"token": token, "password": "short"}).status_code == 422
    r = client.post("/api/auth/reset", json={"token": token, "password": "new-password-9"})
    assert r.status_code == 200 and r.json()["learner"]["email_verified"] is True
    assert client.get(f"/api/learners/{learner['id']}", headers=h).status_code == 401  # old session ended
    assert client.post("/api/auth/reset", json={"token": token, "password": "another-pass-9"}).status_code == 400
    assert client.post("/api/auth/login", json={"email": "reset@example.com", "password": "correct-horse-1"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "reset@example.com", "password": "new-password-9"}).status_code == 200


def test_login_throttling_and_session_expiry(client):
    from app import db
    learner, _ = signup(client, "throttle@example.com")
    for _ in range(5):
        assert client.post("/api/auth/login", json={"email": "throttle@example.com", "password": "wrong-guess"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "throttle@example.com", "password": "correct-horse-1"}).status_code == 429
    from app import auth
    auth._hits.clear()
    tok = client.post("/api/auth/login", json={"email": "throttle@example.com", "password": "correct-horse-1"}).json()["token"]
    h = {"Authorization": f"Bearer {tok}"}
    assert client.get(f"/api/learners/{learner['id']}", headers=h).status_code == 200
    with db.conn() as c:
        c.execute("UPDATE sessions SET created_at = ? WHERE token_hash = ?", ("2020-01-01 00:00:00", auth._token_hash(tok)))
    assert client.get(f"/api/learners/{learner['id']}", headers=h).status_code == 401


def test_feedback_and_admin_dashboard(client, monkeypatch):
    learner, h = signup(client, "boss@example.com", "Boss")
    lid = learner["id"]
    assert client.post(f"/api/learners/{lid}/concepts/m1c1/feedback", json={"helpful": False, "comment": "Too fast"}, headers=h).status_code == 200
    assert client.post(f"/api/learners/{lid}/concepts/nope/feedback", json={"helpful": True}, headers=h).status_code == 404
    assert client.get("/api/admin/overview", headers=h).status_code == 403
    assert client.get("/api/admin/overview").status_code == 401
    monkeypatch.setenv("SKILLMIND_ADMIN_EMAILS", "someone@x.io, BOSS@example.com")
    assert client.get(f"/api/learners/{lid}", headers=h).json()["is_admin"] is True
    o = client.get("/api/admin/overview", headers=h).json()
    assert o["totals"]["learners"] >= 1 and o["totals"]["feedback"] >= 1
    assert any(f["comment"] == "Too fast" and f["helpful"] is False for f in o["feedback"])
    m1 = next(c for c in o["concepts"] if c["id"] == "m1c1")
    assert m1["not_helpful"] >= 1 and any(p["email"] == "boss@example.com" for p in o["learners"])


def test_export_key_is_one_line():
    import subprocess, sys
    from pathlib import Path
    out = subprocess.run([sys.executable, "-m", "app.credential", "--export-key"], capture_output=True, text=True,
                         check=True, cwd=Path(__file__).resolve().parent.parent).stdout.strip()
    assert len(out.splitlines()) == 1 and "BEGIN PRIVATE KEY" in out


def test_free_llm_provider_path(monkeypatch):
    from app import tutor
    monkeypatch.setenv("LLM_API_KEY", "test")
    monkeypatch.setattr(tutor, "_chat", lambda system, user, n: '```json\n{"score": 8, "feedback": "Clear."}\n```' if "JSON" in system else "## Lesson")
    assert tutor.ai_available()
    assert tutor.grade_viva("q", "print(1)", "it prints one", [])["method"] == "ai"
    from app.main import CONCEPTS
    c = CONCEPTS[0]
    assert tutor.generate_ai_lesson(c, {"explain": "formal", "order": "theory_first", "depth": "concise", "length": "short"}, "curiosity") == "## Lesson"
