import json
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import db, mastery, profile, tutor
from .grader import HARNESS

COURSE = json.loads((Path(__file__).parent / "content" / "course.json").read_text(encoding="utf-8"))
CONCEPTS = [c for m in COURSE["modules"] for c in m["concepts"]]
BY_ID = {c["id"]: c for c in CONCEPTS}


@asynccontextmanager
async def lifespan(_):
    db.init()
    yield


app = FastAPI(title="SkillMind API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("SKILLMIND_CORS", "http://localhost:3000,http://127.0.0.1:3000").split(","),
    allow_methods=["*"], allow_headers=["*"],
)


# ---------- helpers ----------
def get_learner(lid: str) -> dict:
    with db.conn() as c:
        row = c.execute("SELECT * FROM learners WHERE id = ?", (lid,)).fetchone()
        if not row:
            raise HTTPException(404, "Learner not found")
        m = {r["concept_id"]: r["value"] for r in c.execute("SELECT concept_id, value FROM mastery WHERE learner_id = ?", (lid,))}
    dims = json.loads(row["dims"])
    next_c = next((c["id"] for c in CONCEPTS if m.get(c["id"], 0) < mastery.MASTERED), None)
    return {
        "id": row["id"], "name": row["name"], "dims": dims, "motivation": row["motivation"],
        "persona": profile.persona_label(dims), "style": profile.teaching_style(dims),
        "mastery": {c["id"]: m.get(c["id"], 0.0) for c in CONCEPTS},
        "next_concept": next_c, "completed": next_c is None,
    }


def unlocked(learner: dict, cid: str) -> bool:
    order = [c["id"] for c in CONCEPTS]
    nxt = learner["next_concept"]
    return nxt is None or order.index(cid) <= order.index(nxt)


def require_concept(learner: dict, cid: str) -> dict:
    if cid not in BY_ID:
        raise HTTPException(404, "Concept not found")
    if not unlocked(learner, cid):
        raise HTTPException(403, "Finish the earlier concepts first")
    return BY_ID[cid]


def log_event(lid: str, etype: str, cid: str | None = None, data: dict | None = None):
    with db.conn() as c:
        c.execute("INSERT INTO events (learner_id, type, concept_id, data) VALUES (?, ?, ?, ?)",
                  (lid, etype, cid, db.dumps(data or {})))


def nudge(lid: str, event: str):
    with db.conn() as c:
        dims = json.loads(c.execute("SELECT dims FROM learners WHERE id = ?", (lid,)).fetchone()["dims"])
        c.execute("UPDATE learners SET dims = ? WHERE id = ?", (db.dumps(profile.apply_event(dims, event)), lid))


def bump_mastery(lid: str, cid: str, kind: str, correct: bool) -> float:
    with db.conn() as c:
        row = c.execute("SELECT value FROM mastery WHERE learner_id = ? AND concept_id = ?", (lid, cid)).fetchone()
        val = mastery.update(row["value"] if row else 0.0, kind, correct)
        c.execute("""INSERT INTO mastery (learner_id, concept_id, value, attempts) VALUES (?, ?, ?, 1)
                     ON CONFLICT(learner_id, concept_id) DO UPDATE SET value = excluded.value, attempts = attempts + 1""",
                  (lid, cid, val))
    return val


# ---------- routes ----------
@app.get("/api/health")
def health():
    return {"ok": True, "ai": tutor.ai_available()}


@app.get("/api/onboarding")
def onboarding():
    strip = lambda item: {**item, "options": [{"label": o["label"]} for o in item["options"]]}
    return {
        "questions": [strip(q) for q in profile.QUESTIONS],
        "explanation_pick": strip(profile.EXPLANATION_PICK),
        "order_pick": strip(profile.ORDER_PICK),
        "coding_task": {"prompt": "Make this program print exactly: Hello, Python!", "starter": "print()\n",
                        "tests": "assert __out == \"Hello, Python!\\n\", \"It should print exactly: Hello, Python!\""},
    }


@app.get("/api/course")
def course():
    """Course outline for the UI. Quiz answers stay on the server."""
    return {
        "id": COURSE["id"], "title": COURSE["title"], "harness": HARNESS,
        "modules": [{
            "id": m["id"], "title": m["title"],
            "concepts": [{
                "id": c["id"], "title": c["title"], "objectives": c["objectives"], "exercise": c["exercise"],
                "quiz": [{"q": q["q"], "options": q["options"]} for q in c["quiz"]],
            } for c in m["concepts"]],
        } for m in COURSE["modules"]],
    }


class CreateLearner(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    answers: dict[str, int]
    coding_seconds: float | None = Field(default=None, ge=0, le=3600)
    coding_attempts: int | None = Field(default=None, ge=0, le=100)


@app.post("/api/learners", status_code=201)
def create_learner(body: CreateLearner):
    if err := profile.validate_answers(body.answers):
        raise HTTPException(422, err)
    p = profile.build_profile(body.answers, body.coding_seconds, body.coding_attempts)
    lid = uuid.uuid4().hex
    with db.conn() as c:
        c.execute("INSERT INTO learners (id, name, dims, motivation, answers) VALUES (?, ?, ?, ?, ?)",
                  (lid, body.name.strip(), db.dumps(p["dims"]), p["motivation"], db.dumps(body.answers)))
    log_event(lid, "onboarded", data={"coding_seconds": body.coding_seconds, "coding_attempts": body.coding_attempts})
    return get_learner(lid)


@app.get("/api/learners/{lid}")
def read_learner(lid: str):
    return get_learner(lid)


@app.get("/api/learners/{lid}/lessons/{cid}")
def lesson(lid: str, cid: str, variant: int = 0):
    learner = get_learner(lid)
    concept = require_concept(learner, cid)
    style = profile.teaching_style(learner["dims"], variant)
    key = profile.style_key(style) + f"|motivation={learner['motivation']}"
    with db.conn() as c:
        row = c.execute("SELECT markdown FROM lessons WHERE concept_id = ? AND style_key = ?", (cid, key)).fetchone()
    if row:
        md, source = row["markdown"], "ai"
    elif md := tutor.generate_ai_lesson(concept, style, learner["motivation"]):
        source = "ai"
        with db.conn() as c:  # cache AI lessons per style so each style is generated once
            c.execute("INSERT OR REPLACE INTO lessons (concept_id, style_key, markdown) VALUES (?, ?, ?)", (cid, key, md))
    else:
        md, source = tutor.offline_lesson(concept, style), "offline"
    if variant > 0:
        nudge(lid, "explain_differently")
        log_event(lid, "explain_differently", cid, {"variant": variant})
    log_event(lid, "lesson_view", cid, {"style": style, "source": source})
    return {"concept_id": cid, "title": concept["title"], "markdown": md, "style": style, "source": source, "variant": variant}


class EventIn(BaseModel):
    type: str = Field(pattern="^(jumped_to_practice|lesson_time)$")
    concept_id: str | None = None
    seconds: float | None = Field(default=None, ge=0, le=86400)


@app.post("/api/learners/{lid}/events")
def event(lid: str, body: EventIn):
    get_learner(lid)
    if body.type == "jumped_to_practice":
        nudge(lid, "jumped_to_practice")
    log_event(lid, body.type, body.concept_id, {"seconds": body.seconds})
    return get_learner(lid)


class QuizAnswer(BaseModel):
    question: int = Field(ge=0)
    choice: int = Field(ge=0)


@app.post("/api/learners/{lid}/concepts/{cid}/quiz")
def answer_quiz(lid: str, cid: str, body: QuizAnswer):
    learner = get_learner(lid)
    concept = require_concept(learner, cid)
    if body.question >= len(concept["quiz"]):
        raise HTTPException(422, "No such question")
    q = concept["quiz"][body.question]
    correct = body.choice == q["answer"]
    val = bump_mastery(lid, cid, "quiz", correct)
    if not correct:
        nudge(lid, "quiz_wrong")
    log_event(lid, "quiz", cid, {"question": body.question, "choice": body.choice, "correct": correct})
    return {"correct": correct, "answer": q["answer"], "why": q["why"], "mastery": val, "learner": get_learner(lid)}


class ExerciseResult(BaseModel):
    passed: bool
    attempts: int = Field(ge=1, le=1000)
    seconds: float = Field(ge=0, le=86400)


@app.post("/api/learners/{lid}/concepts/{cid}/exercise")
def exercise_result(lid: str, cid: str, body: ExerciseResult):
    # shortcut: the pass/fail is reported by the browser runner; Phase 2 certification re-grades server-side.
    learner = get_learner(lid)
    require_concept(learner, cid)
    val = bump_mastery(lid, cid, "exercise", body.passed)
    if body.passed and body.attempts == 1 and body.seconds < 120:
        nudge(lid, "exercise_fast_pass")
    elif body.attempts >= 3:
        nudge(lid, "exercise_struggle")
    log_event(lid, "exercise", cid, body.model_dump())
    return {"mastery": val, "learner": get_learner(lid)}
