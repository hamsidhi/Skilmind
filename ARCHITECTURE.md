# SKILMIND AI - Architecture Document

## 📐 System Architecture Overview

SKILMIND AI is built as a **multi-agent pipeline** that transforms learner onboarding responses into personalized curricula with audio narration.

---

## 🔄 3-Step Pipeline Flow

### **Step 1: Onboarding & Data Collection**

User answers **3 optimized questions**:

```
Q1: "Describe your learning journey. What programming topics have you explored?"
Q2: "How much time per week can you dedicate? How do you prefer to learn?"
Q3: "What are your feelings about programming and your vision for mastery?"
```

**Output:** Paragraph-style responses stored in `user_responses` table

---

### **Step 2: Agent1 - NLP Persona Classification**

**Location:** `backend/agents/agent1_classifier.py`

**Process:**
1. Takes 3 user responses
2. Scores against 7 persona profiles
3. Assigns primary persona + confidence score
4. Returns signal analysis

**The 7 Personas:**

| Persona | Traits | Pacing | Tone |
|---------|--------|--------|------|
| **Ambitious Placement Seeker** | Career-focused, competitive, deadline-driven | Accelerated | Professional, industry-ready |
| **Passionate Hobbyist** | Intrinsically motivated, deep learner, exploratory | Standard | Engaging, discovery-focused |
| **Pragmatic Problem Solver** | Project-based, hands-on, results-oriented | Accelerated | Practical, code-first |
| **Curious Explorer** | Foundation-focused, question-asking, broad learner | Standard | Exploratory, conceptual |
| **Time-Constrained Learner** | Efficient learner, bite-sized content, practical | Relaxed | Concise, modular |
| **Collaborative Team Player** | Group projects, peer learning, communication-focused | Standard | Interactive, group-oriented |
| **Continuous Learning Enthusiast** | Structured progression, comprehensive, long-term | Standard | Thorough, methodical |

**Example Output:**
```json
{
  "user_id": "uuid-123",
  "primary_persona": "Ambitious Placement Seeker",
  "confidence_score": 92.5,
  "signals": {
    "career_focus": 0.95,
    "time_availability": 0.88,
    "learning_style": "accelerated"
  }
}
```

---

### **Step 3: Agent2 - Curriculum Generation**

**Location:** `backend/agents/agent2_generator.py`

**Process:**
1. Receives persona from Agent1
2. Queries UGC curriculum library
3. Personalizes based on:
   - Pacing (accelerated, standard, relaxed)
   - Tone (professional, engaging, practical)
   - Difficulty level
   - Exercise complexity
4. Returns structured JSON curriculum

**Curriculum Structure:**
```json
{
  "persona": "Ambitious Placement Seeker",
  "duration_weeks": 8,
  "total_hours": 48,
  "pacing": {
    "intensity": "accelerated",
    "hours_per_week": 6
  },
  "teaching_methodology": {
    "approach": ["project-based", "hands-on"],
    "assessment": "checkpoint-based"
  },
  "modules": [
    {
      "module_number": 1,
      "title": "Python Foundations & Setup",
      "duration_hours": 8,
      "topics": ["installation", "IDE setup", "syntax basics"],
      "exercises": ["hello world", "variable assignments"],
      "capstone": "Setup dev environment"
    },
    // ... more modules
  ]
}
```

---

### **Step 4: TTS - Audio Synthesis**

**Location:** `backend/services/tts_service.py`

**Process:**
1. Receives module text
2. Generates MP3 using gTTS
3. Saves to `backend/output/audio_scripts/`
4. Stores metadata in `audio_scripts` table

**Audio Metadata:**
```json
{
  "curriculum_id": "uuid-456",
  "module_number": 1,
  "content": "Welcome to Module 1...",
  "audio_file_path": "mod_1_abc123.mp3",
  "duration_seconds": 145
}
```

---

## 🗄️ Database Schema

### `user_profiles`
```sql
CREATE TABLE user_profiles (
  id UUID PRIMARY KEY,
  name VARCHAR(255),
  email VARCHAR(255) UNIQUE,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
```

### `user_responses`
```sql
CREATE TABLE user_responses (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES user_profiles(id),
  q1_learning_journey TEXT,
  q2_time_lifestyle TEXT,
  q3_feelings_vision TEXT,
  created_at TIMESTAMP
);
```

### `learner_personas`
```sql
CREATE TABLE learner_personas (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES user_profiles(id),
  primary_persona VARCHAR(255),
  confidence_score FLOAT,
  signals JSONB,
  created_at TIMESTAMP
);
```

### `learner_curricula`
```sql
CREATE TABLE learner_curricula (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES user_profiles(id),
  persona_id UUID REFERENCES learner_personas(id),
  curriculum_json JSONB,
  teaching_methodology JSONB,
  total_hours INT,
  modules_count INT,
  difficulty_level VARCHAR(50),
  created_at TIMESTAMP
);
```

### `audio_scripts`
```sql
CREATE TABLE audio_scripts (
  id UUID PRIMARY KEY,
  curriculum_id UUID REFERENCES learner_curricula(id),
  module_number INT,
  content TEXT,
  audio_file_path TEXT,
  duration_seconds INT,
  created_at TIMESTAMP
);
```

---

## 🏗️ Component Architecture

### **Agents**

**Agent1 (Classifier):** NLP engine that scores user responses against persona profiles
- Input: 3 text responses
- Output: Persona + confidence + signals
- Technology: Python NLP (string matching, weighted scoring)

**Agent2 (Generator):** Curriculum personalization engine
- Input: Persona type
- Output: Personalized curriculum JSON
- Technology: Template-based generation with persona-aware customization

### **Services**

**PipelineOrchestrator:** Manages state and flow
- Maintains `PipelineState` object
- Coordinates Agent1 → Agent2 → TTS
- Handles errors gracefully
- Caches state for debugging

**TTSService:** Text-to-speech generation
- Uses Google Text-to-Speech (gTTS)
- Generates MP3 files
- Stores metadata

**DatabaseConnector:** Supabase integration
- CRUD operations for all tables
- Query building
- Error handling

### **Routers (FastAPI)**

**users.py** → `POST /api/v1/users/register`
**personas.py** → `POST /api/v1/personas/classify`
**curricula.py** → `GET /api/v1/curricula/{id}`
**tts.py** → `POST /api/v1/tts/generate`
**health.py** → `GET /health`
**debug.py** → `GET /api/v1/debug/state/{user_id}`

---

## 📊 Data Flow Diagram

```
User (Frontend)
      |
      ▼
┌─────────────────────────────────────┐
│   API Gateway (FastAPI)             │
└─────────────────────────────────────┘
      |
      ├─▶ /users/register ─────────────┐
      |                                 |
      ├─▶ /onboarding/submit ──────────┤
      |                                 ▼
      |                        ┌──────────────────┐
      |                        │  Supabase DB     │
      |                        │  (PostgreSQL)    │
      |                        └──────────────────┘
      |                                 ▲
      ├─▶ /personas/classify ─┐        |
      |                        │        |
      |                 ┌──────▼────┐  |
      |                 │ Agent1    │  |
      |                 │(Classifier)──┘
      |                 └──────┬────┘
      |                        |
      ├─▶ /curricula/generate ─┤
      |                        │
      |                 ┌──────▼────────┐
      |                 │ Agent2        │
      |                 │(Curriculum)───┘
      |                 └──────┬────────┘
      |                        |
      ├─▶ /tts/generate ──┐    |
      |                   │    |
      |            ┌──────▼──┐ |
      |            │TTS      │ |
      |            │Service  │ |
      |            └──────┬──┘ |
      |                   |    |
      |                   ▼    ▼
      |            ┌────────────────┐
      |            │ Audio Files    │
      |            │ + Metadata     │
      |            └────────────────┘
      |
      └─▶ /debug/state/{user_id} ─── Returns full pipeline state

```

---

## 🔐 State Management

**PipelineState** is the central object managing data through the pipeline:

```python
class PipelineState(BaseModel):
    user_id: str
    
    onboarding: OnboardingState  # Q1, Q2, Q3 responses
    persona: PersonaState         # Persona + confidence
    curriculum: CurriculumState  # Full curriculum JSON
    tts: TTSModuleState          # Audio metadata
    
    step: str  # Tracks pipeline progress
    error: Optional[str]  # Captures any failures
```

**Benefits:**
- Single source of truth
- Type safety with Pydantic
- Easy debugging with `.model_dump()`
- Simplifies testing
- Foundation for future caching/persistence

---

## 🚀 Deployment Architecture

### Local Development
```
User ─────▶ FastAPI (8000) ──▶ Supabase Cloud
            ↓
          gTTS (Audio)
            ↓
    backend/output/audio_scripts/
```

### Cloud Deployment (Render/Railway/AWS)
```
User ─────▶ FastAPI (Cloud) ──▶ Supabase Cloud
            ↓
          gTTS (Audio)
            ↓
        S3/Cloud Storage
```

---

## 🔄 Error Handling Strategy

**Pipeline-Level:**
- Each step wrapped in try-catch
- State cached even on error
- Graceful degradation (TTS failure ≠ pipeline failure)

**Database-Level:**
- Retry logic for transient errors
- Connection pooling
- Fallback queries

**Agent-Level:**
- Validation of inputs
- Scoring bounds checking
- Fallback persona if classification fails

---

## 📈 Scalability Considerations

### Current Bottlenecks
- TTS generation (single-threaded)
- NLP classification (CPU-bound)

### Future Improvements
1. **Async TTS** - Queue audio generation jobs
2. **Caching** - Redis for persona scoring
3. **Batch Processing** - Bulk curriculum generation
4. **Load Balancing** - Multiple FastAPI instances
5. **Vector DB** - ChromaDB for RAG-based curriculum

---

## 🧪 Testing Strategy

**Unit Tests:**
- Agent1 scoring logic
- Agent2 template rendering
- Database CRUD operations

**Integration Tests:**
- Agent1 → Agent2 pipeline
- Full end-to-end flow
- Error recovery

**Performance Tests:**
- TTS generation time
- Database query latency
- Pipeline throughput

---

## 📚 References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Supabase PostgreSQL](https://supabase.com/docs/guides/database)
- [Pydantic Validation](https://docs.pydantic.dev/)
- [gTTS Library](https://github.com/pndurette/gTTS)
