# SkillMind: Phase 1 MVP

Every learner gets the same syllabus and the same mastery bar, but each lesson is taught the way that learner learns best.

Phase 1 covers **Python Foundations, modules 1–3** (11 concepts: print, comments and errors, input and f-strings, variables, numbers, strings, booleans, and arithmetic, comparison, logical and assignment operators).

## What it does

1. **Onboarding (about 5 minutes).** It has three parts:
   - 5 questions
   - 2 behavioural "which one clicked?" picks
   - a tiny timed coding task

   Together they build a **learner profile** on 4 scales from 0 to 1: theory↔practice, slow↔fast, analogy↔formal, and micro↔long sessions. The learner also gets a persona label: Builder, Tinkerer, Sprinter or Thinker.
2. **Adaptive lessons.** Each concept is fixed content: facts, objectives, an example, a pitfall and an exercise. The tutor re-teaches it in the learner's style:
   - problem-first or idea-first
   - concise or step-by-step
   - analogy or formal
   - micro or full length

   **"Explain it differently"** gives the other style.
3. **In-browser practice.** Learners write real Python, which runs and is auto-graded in the browser through Pyodide. There's nothing to install and no server cost.
4. **Mastery.** A concept counts as mastered only after the exercise is passed and the quiz is answered correctly. Mastering it unlocks the next concept.
5. **The profile keeps learning.** "Explain differently" clicks, skipping to practice, quiz mistakes, fast passes and repeated failures all nudge the profile.

## Run it (Windows, PowerShell)

Backend (first time):
```powershell
cd "E:\SkillMind AI\skillmind\backend"; python -m venv .venv; .venv\Scripts\pip install -r requirements.txt -r requirements-dev.txt
```
Backend (every time; port 8010, since 8000 is used by another app on this PC):
```powershell
cd "E:\SkillMind AI\skillmind\backend"; .venv\Scripts\python -m uvicorn app.main:app --port 8010
```
Frontend (first time: `npm install`), then:
```powershell
cd "E:\SkillMind AI\skillmind\frontend"; npm run dev
```
Then open http://localhost:3000.

### Turn on the AI tutor (optional)
Without credentials, lessons are built from the hand-written content. They still adapt, and the app always works.

To get AI-written lessons, set a key before starting the backend:
```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```
Or run `ant auth login` once and set `$env:SKILLMIND_USE_PROFILE = "1"`.

- **Model:** the default is `claude-opus-5-5` at low effort. Override it with `$env:SKILLMIND_MODEL` (e.g. `claude-sonnet-5-5` or `claude-haiku-5-5`, which are cheaper).
- **Caching:** each lesson style is generated once and stored in the database, so cost grows with *number of styles*, not learners.
- **Fallback:** if the API fails, the learner gets the offline lesson instead.

## Tests
```powershell
cd "E:\SkillMind AI\skillmind\backend"; .venv\Scripts\python -m pytest -q
```
There are 53 tests:
- every exercise is checked against a reference solution
- every starter code is confirmed to fail
- every worked example's printed output is verified
- profile and mastery maths
- the whole learner journey through the API, plus input validation

Frontend: `npm run lint` and `npm run build`.

## Layout
```
backend/app/content/course.json   the course: concepts, facts, examples, exercises, quizzes (edit content here)
backend/app/profile.py            onboarding questions, profile scoring, behaviour nudges, persona labels, teaching style
backend/app/tutor.py              AI lesson generation + offline lesson builder
backend/app/grader.py             Python test harness (same code runs in browser and in tests)
backend/app/mastery.py            mastery update rule
backend/app/main.py               FastAPI routes
frontend/app/onboarding           check-in flow
frontend/app/learn                dashboard + concept pages
frontend/lib/python.ts            Pyodide runner
```

## Known limits (deliberate for the pilot)
- **SQLite storage** (`backend/skillmind.db`) is fine for a 20–30 learner pilot. Move to Supabase Postgres before public launch.
- **Exercise pass/fail is reported by the browser.** That's fine for learning, but the Phase 2 certification exam must re-grade on the server.
- **Code runs on the browser's main thread.** Move it to a Web Worker before teaching loops (module 4), so an infinite loop can't freeze the tab.
- **No login yet.** A learner is identified by an id saved in the browser.

## Next (Phase 2)
- Modules 4–10
- Server-side graded final project, plus an AI viva
- A Verifiable Credential certificate
- A voice tutor
- Supabase and authentication
