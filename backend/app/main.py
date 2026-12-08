import json
import os
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import auth, credential, db, mailer, mastery, profile, sandbox, tutor
from .grader import HARNESS

CONTENT = Path(__file__).parent / "content"
COURSE = json.loads((CONTENT / "course.json").read_text(encoding="utf-8"))
EXAM = json.loads((CONTENT / "exam.json").read_text(encoding="utf-8"))
CONCEPTS = [c for m in COURSE["modules"] for c in m["concepts"]]
BY_ID = {c["id"]: c for c in CONCEPTS}
PROBLEMS = {p["id"]: p for p in EXAM["problems"]}


@asynccontextmanager
async def lifespan(_):
    db.init()
    yield
    db.close()


app = FastAPI(title="SkillMind API", version="0.4.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("SKILLMIND_CORS", "http://localhost:3000,http://127.0.0.1:3000").split(","),
    allow_methods=["*"], allow_headers=["*"],
)
Owner = Depends(auth.require_owner)
Admin = Depends(auth.require_admin)
HOUR = 3600


# ---------- helpers ----------
def get_learner(lid: str) -> dict:
    with db.conn() as c:
        row = c.execute("SELECT * FROM learners WHERE id = ?", (lid,)).fetchone()
        if not row:
            raise HTTPException(404, "Learner not found")
        m = {r["concept_id"]: r["value"] for r in c.execute("SELECT concept_id, value FROM mastery WHERE learner_id = ?", (lid,))}
        cert = c.execute("SELECT id FROM certificates WHERE learner_id = ?", (lid,)).fetchone()
    dims = json.loads(row["dims"])
    next_c = next((c["id"] for c in CONCEPTS if m.get(c["id"], 0) < mastery.MASTERED), None)
    return {
        "id": row["id"], "name": row["name"], "email": row["email"], "dims": dims, "motivation": row["motivation"],
        "language": row["language"], "public_profile": bool(row["public_profile"]),
        "persona": profile.persona_label(dims), "style": profile.teaching_style(dims),
        "mastery": {c["id"]: m.get(c["id"], 0.0) for c in CONCEPTS},
        "next_concept": next_c, "completed": next_c is None,
        "certificate_id": cert["id"] if cert else None,
        "email_verified": bool(row["email_verified"]),
        "is_admin": (row["email"] or "").lower() in auth.admin_emails(),
    }


def client_ip(request: Request) -> str:
    # Behind a proxy, uvicorn's --proxy-headers puts the real client address here.
    return request.client.host if request.client else "unknown"


def must_verify_email() -> bool:
    """Verification is required wherever emails can actually be delivered (and always in production)."""
    return mailer.configured() or mailer.production()


def email_link(to: str, subject: str, intro: str, path: str, token: str, bg: BackgroundTasks) -> str | None:
    link = f"{mailer.site_url()}{path}?token={token}"
    bg.add_task(mailer.send, to, subject, f"{intro}\n\n{link}\n\nIf this wasn't you, you can ignore this email.\n\nSkillMind")
    return None if mailer.production() or mailer.configured() else link  # dev only: lets you test without SMTP


def send_verification(lid: str, bg: BackgroundTasks) -> str | None:
    with db.conn() as c:
        row = c.execute("SELECT name, email FROM learners WHERE id = ?", (lid,)).fetchone()
    token = auth.make_email_token(lid, "verify", 3 * 24 * HOUR)
    return email_link(row["email"], "Confirm your SkillMind email",
                      f"Hi {row['name']}, please confirm your email address by opening this link (valid for 3 days):",
                      "/verify", token, bg)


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
                     ON CONFLICT(learner_id, concept_id) DO UPDATE SET value = excluded.value, attempts = mastery.attempts + 1""",
                  (lid, cid, val))
    return val


def transcript(learner: dict) -> list[dict]:
    return [{"module": m["title"],
             "masteryPercent": round(100 * sum(learner["mastery"][c["id"]] for c in m["concepts"]) / len(m["concepts"]))}
            for m in COURSE["modules"]]


# ---------- public ----------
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


@app.get("/api/issuer")
def issuer():
    return credential.issuer_document()


@app.get("/api/certificates/{cert_id}")
def certificate(cert_id: str):
    with db.conn() as c:
        row = c.execute("SELECT credential FROM certificates WHERE id = ?", (cert_id,)).fetchone()
    if not row:
        raise HTTPException(404, "No certificate with this ID")
    cred = json.loads(row["credential"])
    ok, reason = credential.verify(cred)
    return {"credential": cred, "verified": ok, "reason": reason}


@app.post("/api/certificates/verify")
def verify_credential(cred: dict):
    """Verify a certificate JSON someone pasted or uploaded (e.g. an employer)."""
    ok, reason = credential.verify(cred)
    return {"verified": ok, "reason": reason}


@app.get("/api/talent")
def talent():
    """Certified learners who chose to be listed for employers."""
    with db.conn() as c:
        rows = c.execute("""SELECT c.id, c.credential, c.created_at FROM certificates c JOIN learners l ON l.id = c.learner_id
                            WHERE l.public_profile = 1 ORDER BY c.created_at DESC""").fetchall()
    out = []
    for r in rows:
        subj = json.loads(r["credential"])["credentialSubject"]
        out.append({"certificate_id": r["id"], "name": subj["name"], "learning_style": subj["learningStyle"],
                    "issued": r["created_at"][:10], "skills": subj["skillTranscript"]})
    return out


# ---------- accounts ----------
class CreateLearner(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    email: str = Field(min_length=3, max_length=200)
    password: str = Field(min_length=8, max_length=200)
    answers: dict[str, int]
    coding_seconds: float | None = Field(default=None, ge=0, le=3600)
    coding_attempts: int | None = Field(default=None, ge=0, le=100)


@app.post("/api/learners", status_code=201)
def create_learner(body: CreateLearner, request: Request, bg: BackgroundTasks):
    auth.limit(f"signup:{client_ip(request)}", 10, HOUR)
    email = body.email.strip().lower()
    if not auth.EMAIL_RE.match(email):
        raise HTTPException(422, "Please enter a valid email address")
    if err := profile.validate_answers(body.answers):
        raise HTTPException(422, err)
    p = profile.build_profile(body.answers, body.coding_seconds, body.coding_attempts)
    lid = uuid.uuid4().hex
    with db.conn() as c:
        if c.execute("SELECT 1 FROM learners WHERE email = ?", (email,)).fetchone():
            raise HTTPException(409, "An account with this email already exists. Please log in")
        c.execute("INSERT INTO learners (id, name, email, password_hash, dims, motivation, answers) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (lid, body.name.strip(), email, auth.hash_password(body.password), db.dumps(p["dims"]), p["motivation"], db.dumps(body.answers)))
    log_event(lid, "onboarded", data={"coding_seconds": body.coding_seconds, "coding_attempts": body.coding_attempts})
    dev_link = send_verification(lid, bg)
    return {"token": auth.new_session(lid), "learner": get_learner(lid), "dev_link": dev_link}


class Login(BaseModel):
    email: str = Field(max_length=200)
    password: str = Field(max_length=200)


@app.post("/api/auth/login")
def login(body: Login, request: Request):
    email = body.email.strip().lower()
    auth.limit(f"login-ip:{client_ip(request)}", 30, 15 * 60)
    if auth.too_many(f"login-fail:{email}", 5, 15 * 60, record=False):
        raise HTTPException(429, "Too many wrong passwords for this account. Wait 15 minutes or reset your password.")
    with db.conn() as c:
        row = c.execute("SELECT id, password_hash FROM learners WHERE email = ?", (email,)).fetchone()
    if not row or not auth.check_password(body.password, row["password_hash"] or ""):
        auth.record_hit(f"login-fail:{email}")
        raise HTTPException(401, "Wrong email or password")
    return {"token": auth.new_session(row["id"]), "learner": get_learner(row["id"])}


class TokenIn(BaseModel):
    token: str = Field(min_length=10, max_length=200)


@app.post("/api/auth/verify")
def verify_email(body: TokenIn):
    lid = auth.use_email_token(body.token, "verify")
    if not lid:
        raise HTTPException(400, "This link is invalid or has expired. Log in and ask for a new one")
    with db.conn() as c:
        c.execute("UPDATE learners SET email_verified = 1 WHERE id = ?", (lid,))
    return {"ok": True}


@app.post("/api/learners/{lid}/resend-verification")
def resend_verification(bg: BackgroundTasks, lid: str = Owner):
    auth.limit(f"resend:{lid}", 3, HOUR, "You've asked for several emails already. Please check your spam folder, or try again in an hour.")
    if get_learner(lid)["email_verified"]:
        return {"ok": True, "dev_link": None}
    return {"ok": True, "dev_link": send_verification(lid, bg)}


class ForgotIn(BaseModel):
    email: str = Field(max_length=200)


@app.post("/api/auth/forgot")
def forgot_password(body: ForgotIn, request: Request, bg: BackgroundTasks):
    email = body.email.strip().lower()
    auth.limit(f"forgot-ip:{client_ip(request)}", 10, HOUR)
    auth.limit(f"forgot:{email}", 3, HOUR)
    with db.conn() as c:
        row = c.execute("SELECT id, name FROM learners WHERE email = ?", (email,)).fetchone()
    dev_link = None
    if row:
        token = auth.make_email_token(row["id"], "reset", HOUR)
        dev_link = email_link(email, "Reset your SkillMind password",
                              f"Hi {row['name']}, open this link to choose a new password (valid for 1 hour):", "/reset", token, bg)
    return {"ok": True, "dev_link": dev_link}  # same answer whether or not the account exists


class ResetIn(BaseModel):
    token: str = Field(min_length=10, max_length=200)
    password: str = Field(min_length=8, max_length=200)


@app.post("/api/auth/reset")
def reset_password(body: ResetIn):
    lid = auth.use_email_token(body.token, "reset")
    if not lid:
        raise HTTPException(400, "This link is invalid or has expired. Please ask for a new one")
    with db.conn() as c:  # the link proved they own the email
        c.execute("UPDATE learners SET password_hash = ?, email_verified = 1 WHERE id = ?", (auth.hash_password(body.password), lid))
    auth.end_all_sessions(lid)  # log out everywhere else
    return {"token": auth.new_session(lid), "learner": get_learner(lid)}


@app.post("/api/auth/logout")
def logout(authorization: str | None = Header(default=None)):
    if authorization and authorization.startswith("Bearer "):
        auth.end_session(authorization[7:])
    return {"ok": True}


# ---------- learner (owner only) ----------
@app.get("/api/learners/{lid}")
def read_learner(lid: str = Owner):
    return get_learner(lid)


class Settings(BaseModel):
    language: Literal["en", "hinglish"] | None = None
    public_profile: bool | None = None


@app.patch("/api/learners/{lid}/settings")
def update_settings(body: Settings, lid: str = Owner):
    with db.conn() as c:
        if body.language is not None:
            c.execute("UPDATE learners SET language = ? WHERE id = ?", (body.language, lid))
        if body.public_profile is not None:
            c.execute("UPDATE learners SET public_profile = ? WHERE id = ?", (int(body.public_profile), lid))
    return get_learner(lid)


@app.get("/api/learners/{lid}/lessons/{cid}")
def lesson(cid: str, variant: int = 0, lid: str = Owner):
    learner = get_learner(lid)
    concept = require_concept(learner, cid)
    style = profile.teaching_style(learner["dims"], variant)
    lang = learner["language"]
    key = profile.style_key(style) + f"|motivation={learner['motivation']}|lang={lang}"
    with db.conn() as c:
        row = c.execute("SELECT markdown FROM lessons WHERE concept_id = ? AND style_key = ?", (cid, key)).fetchone()
    if row:
        md, source = row["markdown"], "ai"
    elif md := tutor.generate_ai_lesson(concept, style, learner["motivation"],
                                        [c["title"] for c in CONCEPTS[:CONCEPTS.index(concept)]], lang):
        source = "ai"
        with db.conn() as c:  # cache AI lessons per style so each style is generated once
            c.execute("INSERT INTO lessons (concept_id, style_key, markdown) VALUES (?, ?, ?) "
                      "ON CONFLICT(concept_id, style_key) DO UPDATE SET markdown = excluded.markdown", (cid, key, md))
    else:
        md, source = tutor.offline_lesson(concept, style), "offline"
    if variant > 0:
        nudge(lid, "explain_differently")
        log_event(lid, "explain_differently", cid, {"variant": variant})
    log_event(lid, "lesson_view", cid, {"style": style, "source": source})
    return {"concept_id": cid, "title": concept["title"], "markdown": md, "style": style, "source": source,
            "variant": variant, "language": lang if source == "ai" else "en"}


class EventIn(BaseModel):
    type: str = Field(pattern="^(jumped_to_practice|lesson_time|listened)$")
    concept_id: str | None = None
    seconds: float | None = Field(default=None, ge=0, le=86400)


@app.post("/api/learners/{lid}/events")
def event(body: EventIn, lid: str = Owner):
    if body.type == "jumped_to_practice":
        nudge(lid, "jumped_to_practice")
    log_event(lid, body.type, body.concept_id, {"seconds": body.seconds})
    return get_learner(lid)


class QuizAnswer(BaseModel):
    question: int = Field(ge=0)
    choice: int = Field(ge=0)


@app.post("/api/learners/{lid}/concepts/{cid}/quiz")
def answer_quiz(cid: str, body: QuizAnswer, lid: str = Owner):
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
def exercise_result(cid: str, body: ExerciseResult, lid: str = Owner):
    # Practice results come from the browser runner; the certificate exam below is graded on the server.
    learner = get_learner(lid)
    require_concept(learner, cid)
    val = bump_mastery(lid, cid, "exercise", body.passed)
    if body.passed and body.attempts == 1 and body.seconds < 120:
        nudge(lid, "exercise_fast_pass")
    elif body.attempts >= 3:
        nudge(lid, "exercise_struggle")
    log_event(lid, "exercise", cid, body.model_dump())
    return {"mastery": val, "learner": get_learner(lid)}


# ---------- certification exam ----------
@app.get("/api/learners/{lid}/exam")
def exam(lid: str = Owner):
    learner = get_learner(lid)
    with db.conn() as c:
        attempts = c.execute("SELECT COUNT(*) n FROM exam_attempts WHERE learner_id = ?", (lid,)).fetchone()["n"]
    return {
        "eligible": learner["completed"], "attempts": attempts, "certificate_id": learner["certificate_id"],
        "viva_pass_score": EXAM["viva_pass_score"],
        "problems": [{k: p[k] for k in ("id", "title", "prompt", "starter", "sample_tests", "viva")} for p in EXAM["problems"]],
    }


class ExamAnswer(BaseModel):
    code: str = Field(max_length=20000)
    explanation: str = Field(max_length=5000)


class ExamSubmission(BaseModel):
    answers: dict[str, ExamAnswer]


@app.post("/api/learners/{lid}/exam")
def submit_exam(body: ExamSubmission, lid: str = Owner):
    learner = get_learner(lid)
    if not learner["completed"]:
        raise HTTPException(403, "Master every concept before taking the exam")
    if must_verify_email() and not learner["email_verified"]:
        raise HTTPException(403, "Please confirm your email address first: your certificate is linked to it")
    if set(body.answers) != set(PROBLEMS):
        raise HTTPException(422, "Answer every exam problem")
    def check(pid: str) -> dict:
        p, a = PROBLEMS[pid], body.answers[pid]
        run = sandbox.grade_cases(a.code, p["hidden_cases"])
        viva = tutor.grade_viva(p["viva"], a.code, a.explanation, p["keywords"])
        ok = run["ok"] and viva["score"] >= EXAM["viva_pass_score"]
        return {"id": pid, "title": p["title"], "code_passed": run["ok"], "code_error": run["error"],
                "viva_score": viva["score"], "viva_feedback": viva["feedback"], "viva_method": viva["method"], "passed": ok}

    with ThreadPoolExecutor(max_workers=len(PROBLEMS)) as pool:  # each problem boots its own sandbox
        results = list(pool.map(check, PROBLEMS))
    passed = all(r["passed"] for r in results)
    with db.conn() as c:
        c.execute("INSERT INTO exam_attempts (learner_id, passed, result) VALUES (?, ?, ?)", (lid, int(passed), db.dumps(results)))
    log_event(lid, "exam", data={"passed": passed})
    cert_id = learner["certificate_id"]
    if passed and not cert_id:
        cert_id = uuid.uuid4().hex[:16]
        signed = credential.sign(credential.build(cert_id, learner["name"], learner["persona"]["label"], transcript(learner)))
        with db.conn() as c:
            c.execute("INSERT INTO certificates (id, learner_id, credential) VALUES (?, ?, ?)", (cert_id, lid, json.dumps(signed)))
    return {"passed": passed, "problems": results, "certificate_id": cert_id if passed else learner["certificate_id"]}


# ---------- lesson feedback ----------
class FeedbackIn(BaseModel):
    helpful: bool
    comment: str = Field(default="", max_length=1000)


@app.post("/api/learners/{lid}/concepts/{cid}/feedback")
def lesson_feedback(cid: str, body: FeedbackIn, lid: str = Owner):
    if cid not in BY_ID:
        raise HTTPException(404, "Concept not found")
    auth.limit(f"feedback:{lid}", 30, HOUR)
    with db.conn() as c:
        c.execute("INSERT INTO feedback (learner_id, concept_id, helpful, comment) VALUES (?, ?, ?, ?)",
                  (lid, cid, int(body.helpful), body.comment.strip()))
    return {"ok": True}


# ---------- admin (pilot dashboard) ----------
@app.get("/api/admin/overview")
def admin_overview(_: str = Admin):
    # shortcut: loads whole tables and aggregates in Python; fine for a pilot of hundreds, move to SQL views beyond that.
    with db.conn() as c:
        learners = c.execute("SELECT id, name, email, dims, motivation, email_verified, created_at FROM learners").fetchall()
        mastery_rows = c.execute("SELECT learner_id, concept_id, value FROM mastery").fetchall()
        events = c.execute("SELECT learner_id, type, concept_id, data, created_at FROM events").fetchall()
        certs = {r["learner_id"]: r["id"] for r in c.execute("SELECT id, learner_id FROM certificates")}
        exam_rows = c.execute("SELECT learner_id, passed FROM exam_attempts").fetchall()
        fb = c.execute("""SELECT f.concept_id, f.helpful, f.comment, f.created_at, l.name FROM feedback f
                          JOIN learners l ON l.id = f.learner_id ORDER BY f.created_at DESC""").fetchall()

    mastered: dict[str, set] = {}
    for r in mastery_rows:
        if r["value"] >= mastery.MASTERED:
            mastered.setdefault(r["learner_id"], set()).add(r["concept_id"])
    last_active: dict[str, str] = {}
    concept = {c["id"]: {"views": 0, "learners": set(), "exercise_fails": 0, "quiz_wrong": 0, "explain_differently": 0,
                         "helpful": 0, "not_helpful": 0} for c in CONCEPTS}
    for e in events:
        last_active[e["learner_id"]] = max(last_active.get(e["learner_id"], ""), e["created_at"])
        st = concept.get(e["concept_id"] or "")
        if not st:
            continue
        data = json.loads(e["data"] or "{}")
        if e["type"] == "lesson_view":
            st["views"] += 1
            st["learners"].add(e["learner_id"])
        elif e["type"] == "exercise" and not data.get("passed"):
            st["exercise_fails"] += 1
        elif e["type"] == "quiz" and not data.get("correct"):
            st["quiz_wrong"] += 1
        elif e["type"] == "explain_differently":
            st["explain_differently"] += 1
    for f in fb:
        if f["concept_id"] in concept:
            concept[f["concept_id"]]["helpful" if f["helpful"] else "not_helpful"] += 1

    people, by_persona = [], {}
    for l in learners:
        persona = profile.persona_label(json.loads(l["dims"]))["label"]
        done = len(mastered.get(l["id"], ()))
        people.append({"id": l["id"], "name": l["name"], "email": l["email"], "persona": persona, "motivation": l["motivation"],
                       "verified": bool(l["email_verified"]), "mastered": done, "total": len(CONCEPTS),
                       "exam_attempts": sum(1 for x in exam_rows if x["learner_id"] == l["id"]),
                       "certified": l["id"] in certs, "joined": l["created_at"][:10],
                       "last_active": last_active.get(l["id"], l["created_at"])[:16]})
        g = by_persona.setdefault(persona, {"persona": persona, "learners": 0, "mastered_total": 0, "certified": 0})
        g["learners"] += 1
        g["mastered_total"] += done
        g["certified"] += l["id"] in certs
    for g in by_persona.values():
        g["avg_mastered"] = round(g.pop("mastered_total") / g["learners"], 1)
    people.sort(key=lambda x: x["last_active"], reverse=True)

    return {
        "totals": {"learners": len(learners), "verified": sum(p["verified"] for p in people),
                   "finished_course": sum(p["mastered"] == len(CONCEPTS) for p in people),
                   "exam_attempts": len(exam_rows), "certified": len(certs), "feedback": len(fb)},
        "personas": sorted(by_persona.values(), key=lambda g: -g["learners"]),
        "concepts": [{"id": cid, "title": BY_ID[cid]["title"], "reached": len(st["learners"]),
                      "mastered": sum(cid in m for m in mastered.values()),
                      **{k: v for k, v in st.items() if k != "learners"}} for cid, st in concept.items()],
        "learners": people,
        "feedback": [{"concept": BY_ID[f["concept_id"]]["title"] if f["concept_id"] in BY_ID else f["concept_id"],
                      "helpful": bool(f["helpful"]), "comment": f["comment"], "name": f["name"], "when": f["created_at"][:16]}
                     for f in fb[:100]],
    }
