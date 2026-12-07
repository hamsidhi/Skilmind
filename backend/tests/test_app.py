import os
import tempfile

os.environ["SKILLMIND_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")
for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "SKILLMIND_USE_PROFILE"):
    os.environ.pop(k, None)  # tests always use offline lessons

import pytest
from fastapi.testclient import TestClient

from app import mastery, profile, tutor
from app.grader import run_exercise
from app.main import BY_ID, CONCEPTS, app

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

ALL_ANSWERS = {q["id"]: 0 for q in profile.QUESTIONS} | {"mt_explain": 0, "mt_order": 0}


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
def test_full_learner_journey(client):
    assert client.get("/api/health").json()["ok"]
    ob = client.get("/api/onboarding").json()
    assert "effects" not in ob["questions"][0]["options"][0]  # scoring stays server-side

    course = client.get("/api/course").json()
    assert "answer" not in course["modules"][0]["concepts"][0]["quiz"][0]  # answers stay server-side
    assert "skillmind_run" in course["harness"]

    r = client.post("/api/learners", json={"name": "Asha", "answers": ALL_ANSWERS, "coding_seconds": 30, "coding_attempts": 1})
    assert r.status_code == 201, r.text
    learner = r.json()
    lid = learner["id"]
    assert learner["next_concept"] == "m1c1" and learner["persona"]["label"]

    # locked concept
    assert client.get(f"/api/learners/{lid}/lessons/m2c1").status_code == 403

    lesson = client.get(f"/api/learners/{lid}/lessons/m1c1").json()
    assert lesson["source"] == "offline" and "print" in lesson["markdown"]
    alt = client.get(f"/api/learners/{lid}/lessons/m1c1?variant=1").json()
    assert alt["style"]["explain"] != lesson["style"]["explain"] and alt["markdown"] != lesson["markdown"]

    # wrong quiz answer, then master the concept
    bad = client.post(f"/api/learners/{lid}/concepts/m1c1/quiz", json={"question": 0, "choice": 3}).json()
    assert bad["correct"] is False and bad["why"]
    client.post(f"/api/learners/{lid}/concepts/m1c1/exercise", json={"passed": True, "attempts": 1, "seconds": 40})
    for i in range(2):
        r = client.post(f"/api/learners/{lid}/concepts/m1c1/quiz", json={"question": i, "choice": BY_ID["m1c1"]["quiz"][i]["answer"]}).json()
        assert r["correct"]
    me = client.get(f"/api/learners/{lid}").json()
    assert me["mastery"]["m1c1"] >= mastery.MASTERED and me["next_concept"] == "m1c2"

    ev = client.post(f"/api/learners/{lid}/events", json={"type": "jumped_to_practice", "concept_id": "m1c2"}).json()
    assert ev["dims"]["approach"] >= me["dims"]["approach"]


def test_validation(client):
    assert client.post("/api/learners", json={"name": "X", "answers": {"q_speed": 0}}).status_code == 422
    assert client.post("/api/learners", json={"name": "X", "answers": ALL_ANSWERS | {"q_speed": 9}}).status_code == 422
    assert client.post("/api/learners", json={"name": "", "answers": ALL_ANSWERS}).status_code == 422
    assert client.get("/api/learners/nope").status_code == 404
    assert client.post("/api/learners/nope/events", json={"type": "hack"}).status_code == 422
