# SKILMIND AI - Personalized Python Learning Platform

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-3ECF8E?logo=supabase)](https://supabase.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 Overview

**SKILMIND AI** is an intelligent learning platform that generates personalized Python curricula based on learner personas. The system uses **NLP-powered classification** to identify learner profiles from just **3 onboarding questions**, then generates a tailored curriculum and synthesizes audio narration for each module.

### Key Features

✨ **AI-Powered Persona Classification**
- Classifies users into 7 distinct learner personas using NLP
- Uses optimized 3-question onboarding for rapid profiling
- Confidence scoring with signal analysis

📚 **Intelligent Curriculum Generation**
- Generates personalized Python learning paths based on persona
- Adapts pacing (accelerated, standard, relaxed), tone, and difficulty
- Includes exercises, projects, and capstone assignments
- Pulls content from UGC (User-Generated Content) library

🎙️ **Text-to-Speech Integration**
- Auto-generates audio narration for modules
- Stores audio metadata in database for quick retrieval
- Supports multiple audio formats

🗄️ **Production-Ready Architecture**
- TypeScript-validated schemas with Pydantic
- State management with PipelineState pattern
- Comprehensive error handling and logging
- FastAPI with full API documentation

---

## 🏗️ Architecture

### 3-Step Pipeline

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐    ┌─────────┐
│  Onboarding     │───▶│  Persona         │───▶│  Curriculum      │───▶│   TTS   │
│  (3 Questions)  │    │  Classification  │    │  Generation      │    │ Synthesis
└─────────────────┘    └──────────────────┘    └──────────────────┘    └─────────┘
    ↓                        ↓                        ↓                      ↓
  User Answers        Agent1 Classifier        Agent2 Generator       Audio Files
  Saved to DB         (NLP Engine)             (Persona-Aware)         in Storage
```

### Component Breakdown

| Component | Purpose |
|-----------|---------|
| **Agent1** | NLP-based persona classifier (7 personas) |
| **Agent2** | Curriculum generator (persona-aware) |
| **TTS Service** | Text-to-Speech audio generation |
| **Pipeline Orchestrator** | Manages state & flow between agents |
| **Database Connector** | Supabase PostgreSQL integration |
| **FastAPI Routers** | REST API endpoints |

---

## 📋 The 7 Learner Personas

1. **Ambitious Placement Seeker** - Fast-track, career-focused
2. **Passionate Hobbyist** - Deep learning, exploration-driven
3. **Pragmatic Problem Solver** - Project-based, practical
4. **Curious Explorer** - Broad foundations, discovery-oriented
5. **Time-Constrained Learner** - Efficient, bite-sized lessons
6. **Collaborative Team Player** - Group projects, peer learning
7. **Continuous Learning Enthusiast** - Structured progression, comprehensive

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Supabase account (free tier available)
- Git

### 1. Clone Repository

```bash
git clone https://github.com/hamsidhi/skilmind-ai-backend.git
cd skilmind-ai-backend
```

### 2. Set Up Virtual Environment

```bash
# Windows
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Create `.env` file in project root:

```bash
cp .env.example .env
```

Edit `.env` and add your Supabase credentials:

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
```

### 5. Run Server

```bash
python -m uvicorn backend.app:app --port 8000 --reload
```

### 6. Test Full Flow

```bash
python backend/tests/test_full_flow.py
```

### 7. View API Documentation

Open in browser: **http://127.0.0.1:8000/docs** (Swagger UI)

---

## 📡 API Endpoints

### User Registration

```bash
POST /api/v1/users/register
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com"
}
```

### Submit Onboarding

```bash
POST /api/v1/onboarding/submit
Content-Type: application/json

{
  "user_id": "uuid-here",
  "q1_learning_journey": "I want to build web applications...",
  "q2_time_lifestyle": "I have 5-10 hours per week...",
  "q3_feelings_vision": "I feel curious but overwhelmed..."
}
```

### Classify Persona

```bash
POST /api/v1/personas/classify
Content-Type: application/json

{
  "user_id": "uuid-here"
}
```

**Response:**
```json
{
  "primary_persona": "Ambitious Placement Seeker",
  "confidence_score": 92.5,
  "curriculum_id": "uuid-here"
}
```

### Generate Curriculum

```bash
GET /api/v1/curricula/{curriculum_id}
```

### Generate Audio

```bash
POST /api/v1/tts/generate
Content-Type: application/json

{
  "text": "Welcome to Module 1...",
  "module_id": "mod_1"
}
```

**Response:**
```json
{
  "audio_url": "/api/v1/tts/files/mod_1_abc123.mp3"
}
```

---

## 📁 Project Structure

```
skilmind-ai-backend/
├── backend/
│   ├── agents/
│   │   ├── agent1_classifier.py      # NLP Persona Classifier
│   │   └── agent2_generator.py       # Curriculum Generator
│   ├── routers/
│   │   ├── users.py                  # User endpoints
│   │   ├── personas.py               # Persona endpoints
│   │   ├── curricula.py              # Curriculum endpoints
│   │   ├── tts.py                    # TTS endpoints
│   │   ├── health.py                 # Health check
│   │   └── debug.py                  # Debug state
│   ├── services/
│   │   ├── pipeline_orchestrator.py  # Pipeline management
│   │   └── tts_service.py            # TTS service
│   ├── schemas/
│   │   ├── user.py
│   │   ├── persona.py
│   │   ├── curriculum.py
│   │   └── state.py                  # Pipeline state
│   ├── data/
│   │   ├── personas.json
│   │   ├── ugc_curriculum.json
│   │   └── books/
│   ├── database_connection.py        # Supabase integration
│   ├── config/
│   │   └── settings.py
│   └── app.py                        # FastAPI app
├── tests/
│   └── test_full_flow.py            # End-to-end test
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── SETUP.md
├── .env.example
├── README.md
├── requirements.txt
├── CONTRIBUTING.md
├── LICENSE
└── .gitignore
```

---

## 🔧 Configuration

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `SUPABASE_URL` | Supabase project URL | `https://xxx.supabase.co` |
| `SUPABASE_KEY` | Supabase anon key | `eyJ...` |
| `LOG_LEVEL` | Logging level | `INFO` |

---

## 🧪 Testing

### Run Full End-to-End Test

```bash
python backend/tests/test_full_flow.py
```

### Expected Output

```
============================================================
SKILMIND FULL END-TO-END TEST
============================================================

[STEP 1] Registering user...
✅ User registered with ID: abc-123-def

[STEP 2] Submitting onboarding responses...
✅ Onboarding responses submitted

[STEP 3] Classifying persona...
✅ Persona classified: Ambitious Placement Seeker (confidence: 100.0%)

[STEP 4] Generating curriculum...
✅ Curriculum generated: 48 hours, 6 modules

[STEP 5] Retrieving curriculum details...
✅ Curriculum retrieved successfully

============================================================
✅ FULL FLOW TEST COMPLETED SUCCESSFULLY!
============================================================
```

---

## 🗄️ Database Schema

### Key Tables

**`user_profiles`** - User information
**`user_responses`** - Onboarding answers
**`learner_personas`** - Persona assignments
**`learner_curricula`** - Generated curricula
**`audio_scripts`** - Audio metadata

For full schema, see `docs/ARCHITECTURE.md`

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on:
- Code style (Black, Pylint)
- PR process
- Branch naming
- Commit conventions

---

## 📝 License

This project is licensed under the **MIT License** - see [LICENSE](LICENSE) file for details.

---

## 🚦 Roadmap

- [ ] Frontend UI (React)
- [ ] Mobile app (React Native)
- [ ] Advanced RAG with document parsing
- [ ] Multi-language support
- [ ] Real-time progress tracking
- [ ] Peer learning features
- [ ] Gamification (badges, streaks)

---

## 📞 Support

For issues, questions, or contributions:
- Open a [GitHub Issue](https://github.com/hamsidhi/skilmind-ai-backend/issues)
- Check [API Documentation](http://127.0.0.1:8000/docs)
- Read [Architecture Guide](docs/ARCHITECTURE.md)

---

## 👨‍💻 Author

**Hamsidhi** - AI/ML Engineer  
GitHub: [@hamsidhi](https://github.com/hamsidhi)

---

**Made with ❤️ for personalized learning**
