# SkillMind: Python Foundations (Phases 1–4)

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

**Exam sandbox (first time).** This installs Deno and Pyodide. Without it, local exam grading falls back to a weaker jail.
```powershell
cd "E:\SkillMind AI\skillmind\backend\sandbox"; npm install
```

**Frontend.** Run `npm install` the first time, then:
```powershell
cd "E:\SkillMind AI\skillmind\frontend"; npm run dev
```

Then open http://localhost:3000.

### Settings (environment variables)

| Variable | Default | What it does |
|---|---|---|
| `DATABASE_URL` | not set (SQLite) | Postgres connection string. Use the **Session pooler** URI from Supabase |
| `SKILLMIND_ENV` | not set | `production` refuses unsafe fallbacks: no SQLite, no disk key, no weak sandbox |
| `SKILLMIND_ISSUER_KEY_PEM` | not set (uses `backend/keys`) | Certificate signing key, as a secret. Get it with `python -m app.credential --export-key` |
| `LLM_API_KEY` | not set | **Free AI**: key from build.nvidia.com (NVIDIA NIM). Optional `LLM_BASE_URL` / `LLM_MODEL` switch to Groq, Gemini or any OpenAI-compatible API |
| `ANTHROPIC_API_KEY` (or `ant auth login` + `SKILLMIND_USE_PROFILE=1`) | not set | AI lessons, Hinglish, AI viva grading |
| `SKILLMIND_MODEL` | `claude-opus-5-5` | `claude-haiku-5-5` is much cheaper |
| `SKILLMIND_SITE_URL` | `http://localhost:3000` | Public site address, used in certificates and email links |
| `SKILLMIND_CORS` | `http://localhost:3000,...` | Site address(es) allowed to call the API |
| `SKILLMIND_ADMIN_EMAILS` | not set | Comma-separated emails that can open `/admin` |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | not set | Sends verification and reset emails, for example through Resend (`smtp.resend.com`, user `resend`, password = your Resend API key). Without SMTP, the links are shown on screen for local testing. |
| `SKILLMIND_SANDBOX_CONCURRENCY` | `2` | How many exam sandboxes can run at once (each uses ~150 MB) |

Without AI credentials, everything still works: you get hand-written lessons that still adapt, English only, and a keyword-scored viva.

## Go live (pilot)
1. **Database.** The Supabase project `skillmind` (Mumbai) already has the tables (`supabase_schema.sql`) with RLS on.
   1. In Supabase, go to **Connect -> Session pooler** and copy the URI.
   2. Reset the database password under **Settings -> Database** if you don't know it.
2. **Code on GitHub.** Push this folder to a **private** GitHub repo.
3. **API on Render.**
   1. Choose **New -> Blueprint** and pick the repo. It reads `render.yaml`, which builds `backend/Dockerfile`.
   2. Fill in the secrets: `DATABASE_URL`, `SKILLMIND_ISSUER_KEY_PEM`, `ANTHROPIC_API_KEY`, `SKILLMIND_SITE_URL`, `SKILLMIND_CORS`, `SKILLMIND_ADMIN_EMAILS` and the SMTP settings.
   3. Get `SKILLMIND_ISSUER_KEY_PEM` by running `cd backend; .venv\Scripts\python -m app.credential --export-key`. **Keep a copy somewhere safe.**
4. **Website on Vercel.**
   1. Import the repo and set **Root Directory** to `frontend`.
   2. Set `NEXT_PUBLIC_API_URL` to the Render URL, then deploy.
   3. Put the Vercel URL into `SKILLMIND_SITE_URL` and `SKILLMIND_CORS` on Render.
5. **Check it.** Sign up with your admin email, confirm the email, then open `/admin`.

The free Render plan sleeps after 15 minutes idle, so the first request then takes about a minute. Use the $7 plan for the pilot if that bothers learners.

## Tests
```powershell
cd "E:\SkillMind AI\skillmind\backend"; .venv\Scripts\python -m pytest -q
```

There are 115 tests. They cover:
- every exercise solution passes and every starter fails
- every worked-example output is correct
- every exam problem passes its hidden cases and every exam starter fails them
- the Deno sandbox grants no file, network, environment or process access, and stops infinite loops
- exam results can't be forged: a fake "passed" message, `__eq__` tricks or hard-coded answers all fail
- auth: 401 without a token, 403 with someone else's token
- email verification, password reset (which ends all sessions), login throttling, session expiry
- certificates: issue and verify, and tampering is detected
- talent visibility, the admin dashboard is admin-only, and feedback shows up in it
- the full learner journey

To run the same tests on Postgres, set `DATABASE_URL` first.

For the frontend, run `npm run lint` and `npm run build`.

## Layout
```
backend/app/content/course.json   course content (edit here)
backend/app/content/exam.json     exam problems, hidden cases (expected values never enter the sandbox), viva
backend/app/profile.py            onboarding, profile scoring, nudges, personas, teaching style
backend/app/tutor.py              AI lessons (EN/Hinglish), offline lessons, viva grading
backend/app/grader.py             test harness (same code in browser and server)
backend/app/sandbox.py            exam grading in Deno + Pyodide (no permissions); answers compared outside
backend/sandbox/runner.mjs        the code that runs inside the sandbox
backend/app/mailer.py             SMTP email (verification, password reset)
backend/Dockerfile, render.yaml   hosting
backend/app/credential.py         Open Badges 3.0 credential signing and verification
backend/app/auth.py               passwords (scrypt), sessions (30 days), rate limits, email tokens, admin check
backend/app/main.py               FastAPI routes
frontend/app/                     onboarding, login/reset/verify, learn, exam, certificate, talent, admin pages
frontend/public/pyworker.js       Pyodide Web Worker
```

## Known limits
- **Rate limits are kept in memory.** That's fine for one API server. Use Redis if you run several.
- **Exam memory.** Each sandbox is capped by time, not memory, so keep `SKILLMIND_SANDBOX_CONCURRENCY` low on small servers.
- **The admin dashboard loads whole tables.** That's fine for hundreds of learners. Move it to SQL views beyond that.
- **Hinglish and AI viva need an API key.**
- **Not built yet:**
  - an AI video avatar
  - a second subject
  - payments
  - a mobile app
