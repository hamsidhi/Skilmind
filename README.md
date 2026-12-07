# SkillMind: Python Foundations (Phases 1–3)

Every learner gets the same syllabus, the same exam and the same certificate. The only thing that changes is how each lesson is taught, which follows the way that learner learns best.

The course is **Python Foundations: 9 modules, 23 concepts.**

| Module | Topics |
|---|---|
| 1 | print, comments and errors |
| 2 | variables and types |
| 3 | operators |
| 4 | if/elif, for, while |
| 5 | lists, dicts, tuples and sets |
| 6 | functions and classes |
| 7 | files |
| 8 | exceptions |
| 9 | standard library |

## What it does

1. **Onboarding (about 5 minutes).** It has these parts:
   - 5 questions, including "why are you learning?"
   - 2 "which one clicked?" picks
   - a tiny coding task
   - an account (email and password)

   Together they build a **learner profile** on 4 scales: theory↔practice, slow↔fast, analogy↔formal and micro↔long. The learner also gets a persona: Builder, Tinkerer, Sprinter or Thinker.
2. **Adaptive lessons.** The facts are fixed and the teaching style adapts. "Explain it differently" flips the style. **Listen** reads the lesson aloud in an Indian English voice.
3. **Hinglish teaching.** Learners can switch it on in Settings on the dashboard. It needs the AI tutor to be on. Without it, lessons stay in English and a note says why.
4. **In-browser practice.** Pyodide runs in a Web Worker. An infinite loop is stopped after 5 seconds and the tab never freezes.
5. **Mastery gating.** A concept unlocks only after the exercise is passed and the quiz is answered correctly. The profile keeps adjusting from behaviour: skips, re-explains, fast passes and struggles.
6. **Certification exam.** It has 3 problems, the same for everyone.
   - Code is re-graded **on the server** against hidden tests.
   - The learner explains each solution in a viva, typed or by voice (mic), in English or Hinglish.
   - The AI grades the viva. Without AI, a keyword rubric is used.
   - Retries are allowed.
7. **Verifiable certificate.** It is an Open Badges 3.0 / W3C Verifiable Credential, signed with Ed25519 (`eddsa-jcs-2022`). The certificate page:
   - shows ✓ Verified or ✗ Not valid
   - has a transcript and a QR code
   - can be downloaded as JSON and printed

   Anyone can check a credential with `POST /api/certificates/verify`.
8. **Employer talent page** (`/talent`). It lists certified learners who opted in from the dashboard, and each entry links to the verifiable certificate.

## Run it (Windows, PowerShell)

**Backend (first time):**
```powershell
cd "E:\SkillMind AI\skillmind\backend"; python -m venv .venv; .venv\Scripts\pip install -r requirements.txt -r requirements-dev.txt
```

**Backend (every time).** It uses port 8010 because 8000 is used by another app on this PC.
```powershell
cd "E:\SkillMind AI\skillmind\backend"; .venv\Scripts\python -m uvicorn app.main:app --port 8010
```

**Frontend.** Run `npm install` the first time, then:
```powershell
cd "E:\SkillMind AI\skillmind\frontend"; npm run dev
```

Then open http://localhost:3000.

### Settings (environment variables)

| Variable | Default | What it does |
|---|---|---|
| `ANTHROPIC_API_KEY` (or `ant auth login` + `SKILLMIND_USE_PROFILE=1`) | not set | Turns on AI lessons, Hinglish and AI viva grading |
| `SKILLMIND_MODEL` | `claude-opus-5-5` | Model choice; `claude-haiku-5-5` is cheaper |
| `SKILLMIND_DB` | `backend/skillmind.db` | SQLite file |
| `SKILLMIND_KEY_DIR` | `backend/keys` | Certificate signing key. It is created on first use. **Back it up**: losing it means new certificates get a new issuer key. |
| `SKILLMIND_SITE_URL` | `http://localhost:3000` | Base URL written into certificates |

Without AI credentials, everything still works: you get hand-written lessons that still adapt, English only, and a keyword-scored viva. AI lessons are cached per style, so cost grows with the number of styles, not the number of learners.

## Tests
```powershell
cd "E:\SkillMind AI\skillmind\backend"; .venv\Scripts\python -m pytest -q
```

There are 109 tests. They cover:
- every exercise solution passes and every starter fails
- every worked-example output is correct
- every exam problem passes its hidden tests and every exam starter fails them
- the sandbox blocks file, process and network escapes, and stops infinite loops
- auth: 401 without a token, 403 with someone else's token
- certificates: issue and verify, and tampering is detected
- talent visibility
- the full learner journey

For the frontend, run `npm run lint` and `npm run build`.

## Layout
```
backend/app/content/course.json   course content (edit here)
backend/app/content/exam.json     exam problems, hidden tests, viva questions
backend/app/profile.py            onboarding, profile scoring, nudges, personas, teaching style
backend/app/tutor.py              AI lessons (EN/Hinglish), offline lessons, viva grading
backend/app/grader.py             test harness (same code in browser and server)
backend/app/sandbox.py            server-side exam grading in a separate process
backend/app/credential.py         Open Badges 3.0 credential signing and verification
backend/app/auth.py               passwords (scrypt) and session tokens
backend/app/main.py               FastAPI routes
frontend/app/                     onboarding, login, learn, exam, certificate, talent pages
frontend/public/pyworker.js       Pyodide Web Worker
```

## Known limits (fix before public launch)
- **Exam sandbox.** It is a separate Python process with an audit-hook jail and a 5-second limit. That is good against accidents, but it is **not a hard security boundary**. Run grading in a container (for example Docker, gVisor or a cloud sandbox) before strangers can submit code.
- **No rate limiting on login.** There is also no email verification and no password reset.
- **SQLite.** It is fine for a pilot of 20–30 learners. Move to Supabase Postgres to scale.
- **Hinglish and AI viva need an API key.** Without one, lessons are English-only and the viva is scored by keywords.
- **Not built yet:**
  - an AI video avatar (needs a paid avatar API)
  - a second subject (a large content effort)
  - hosted deployment
