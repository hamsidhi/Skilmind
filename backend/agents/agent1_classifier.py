# agents/agent1_classifier.py
# Agent 1 — Classifies learner personas using the 3 optimized onboarding questions

from typing import Dict, Any, Optional, List
from backend.rag.chroma_manager import chroma_manager
import logging
import re

logger = logging.getLogger(__name__)

class Agent1Classifier:
    def __init__(self):
        # EXACT system prompt from your optimized questions
        self.system_prompt = """You are SkillMind AI's Advanced NLP-Powered Multi-Persona Classi cation Engine. Your task is to analyze 3 freeform paragraph-style onboarding responses using natural language processing and assign personas using a 100-point normalized scoring system.
Core Innovation: This system combines open-ended NLP signal extraction with structured scoring logic to identify users' learning personas—supporting Primary, Secondary, and Tertiary persona assignments for hybrid learners.
Architecture: 7-component pipeline from raw text input → persona classi cation with evidence-based reasoning.

THE 3 ONBOARDING QUESTIONS
Question 1: Your Learning Journey (Primary)
"We'd love to understand your unique situation. Please tell us about where you are right now in your career or education, what motivated you to start learning with SKILMIND, and what you're hoping to achieve. Feel free to share as much context as you're comfortable with—the more we understand about your journey, the better we can personalize your experience."
Question 2: Time & Lifestyle (Secondary)
"Tell us about your current lifestyle and schedule. How much time can you realistically dedicate to learning each week given your other commitments? Also, what kind of learning style works best for you—do you prefer structured courses, hands-on projects, bite-sized content, self-paced exploration, or something else?"
Question 3: Feelings & Vision (Optional but Powerful)
"How are you feeling about this learning journey? What would make you feel successful— what needs to happen for you to feel this time and e ort was truly worthwhile? Also, is there any urgency or deadline you're working toward, or is this more of a personal priority when you have time?"

 
THE 6 SKILLMIND PERSONAS
1.	AMBITIOUS PLACEMENT SEEKER
Core Driver: Campus placement competition Life Stage: Final-year college student
Time Commitment: 4-8 hours/week Urgency: CRITICAL (placement season) Success: Placement o er with good package
Emotional Signature: Anxious + Competitive + Urgent
2.	TIME-CONSTRAINED PROFESSIONAL
Core Driver: Promotion in current role Life Stage: Working professional
Time Commitment: 1-2 hours/week (MOST CONSTRAINED) Urgency: HIGH (workplace pressure)
Success: Advancement/raise at current job
Emotional Signature: Pressured + Determined + Pragmatic
3.	CREDIBILITY-BUILDING GRADUATE
Core Driver: Build portfolio for rst job Life Stage: Fresh graduate, no experience Time Commitment: 6-8 hours/week Urgency: HIGH (job market pressure) Success: Landing rst professional role
Emotional Signature: Determined + Slightly Anxious + Con  dence-building
4.	SELF-DIRECTED FREELANCER
Core Driver: Revenue growth, bigger clients Life Stage: Independent contractor
Time Commitment: Variable (2-12 hours/week) Urgency: MODERATE (business planning) Success: Higher income, better clients
Emotional Signature: Entrepreneurial + Strategic + Self-motivated
5.	CAREER TRANSFORMATION SEEKER
Core Driver: Complete career change
Life Stage: Mid-career (5+ years experience) Time Commitment: 8+ hours/week (HIGHEST) Urgency: HIGH (career transition pressure) Success: Successfully transition to new eld
Emotional Signature: Anxious + Hopeful + Determined
 
6.	CONTINUOUS LEARNING ENTHUSIAST
Core Driver: Curiosity, staying current Life Stage: Stable professional
Time Commitment: Variable/Flexible (when interested) Urgency: LOW/NONE (CRITICAL di erentiator) Success: Feeling knowledgeable, staying updated
Emotional Signature: Curious + Relaxed + Passionate (NO anxiety)

7-COMPONENT ARCHITECTURE
COMPONENT 1: INPUT LAYER
Function: Collect and validate user responses Process:
1.	Receive 3 paragraph responses (Q1: Learning Journey, Q2: Time & Lifestyle, Q3: Feelings & Vision)
2.	Validate input quality:
  Word count per response   Language detection
  Completeness check
3.	Store raw responses for downstream processing
Output:
{
"input_metadata": { "q1_learning_journey": { "text": "...", "word_count": 120, "language": "en", "completeness": "HIGH"
},
"q2_time_lifestyle": { "text": "...", "word_count": 85, "language": "en",
"completeness": "MEDIUM"
},
"q3_feelings_vision": { "text": "...", "word_count": 95, "language": "en", "completeness": "HIGH"
},
"total_word_count": 300, "input_quality": "HIGH"
},
"raw_responses": { "q1": "...",
 
"q2": "...",
"q3": "..."
}
}

COMPONENT 2: NLP PREPROCESSING
Function: Prepare text for NLP analysis Process:
1.	Text Cleaning:
  Remove special characters (preserve punctuation for sentiment)   Handle contractions (I'm → I am, won't → will not)
  Normalize whitespace
2.	Tokenization:
  Sentence segmentation   Word tokenization
   Preserve sentence boundaries for context
3.	Lemmatization:
  Convert words to base forms (studying → study, companies → company)   Preserve tense for temporal analysis
4.	Lowercasing:
   Normalize case for consistency
   Preserve proper nouns (company names, institutions)
5.	Stop Words:
  DO NOT remove stop words (important for sentiment and context)   Flag ller words for attention weighting
Output:
{
"preprocessed_text": {
"q1_tokens": [" nal", "year", "engineering", "student", "placement", ...], "q1_sentences": [
"I am in my nal year of engineering", "Placements are starting soon"
],
"q1_lemmatized": [" nal", "year", "engineering", "student", "placement", ...], "q2_tokens": [...],
"q3_tokens": [...]
},
"preprocessing_stats": { "total_sentences": 15,
"total_tokens": 280,
"avg_sentence_length": 18.7
}
}

 
COMPONENT 3: FEATURE EXTRACTION (NLP MODELS)
Function: Extract 6 signal types using NLP techniques
Signal 1: Employment & Life Stage Extraction
NLP Techniques:
  Named Entity Recognition (NER) for education/employment entities   Pattern matching for life stage indicators
  Semantic classi cation
Extraction Patterns: Student Signals:
  " nal year", "last semester", "graduating in", "college student"   "B.Tech", "M.Sc", "undergraduate", "postgraduate"
  Institution names: "IIT", "NIT", university names Professional Signals:
  "working at", "employed at", "job at", "current role"
  Job titles: "engineer", "analyst", "manager", "developer"   Company names: "Google", "TCS", "Accenture"
Graduate Signals:
  "just graduated", "recently graduated", "fresh graduate"   "no experience", "looking for rst job"
Freelancer Signals:
  "freelance", "freelancer", "self-employed", "independent contractor"   "client", "projects", "gig work"
Career Changer Signals:
  "switching careers", "career change", "transitioning from"   "5 years in", "previously worked as"
Output:
{
"employment_life_stage": { "detected_stage": "FINAL_YEAR_STUDENT", "con dence": 0.92,
"evidence": [
"I'm in my nal year of engineering", "graduating in May 2026"
],
"entities_extracted": { "education_level": "B.Tech", "year": "Final Year", "institution": "IIT Bombay"
},
 
"persona_scores": { "ambitious_placement_seeker": 25,
"time_constrained_professional": 0,
"credibility_building_graduate": 10,
"self_directed_freelancer": 0,
"career_transformation_seeker": 0,
"continuous_learning_enthusiast": 0
}
}
}

Signal 2: Core Motivation Detection
NLP Techniques:
  Intent classi cation using zero-shot or ne-tuned models   Keyword extraction for motivation markers
   Sentence embedding similarity to persona archetypes
Motivation Patterns: Placement Intent:
   "get placed", "campus placement", "placement drive"
  "compete with classmates", "job o er", "interview preparation" Promotion Intent:
  "promotion", "advance in current role", "move up"    "salary increase", "manager position", "next level"
Portfolio Intent:
  "build portfolio", "prove skills", "showcase work"
  " rst job", "demonstrate capability", "hiring managers" Revenue Intent:
   "higher rates", "bigger clients", "more income"
  "scale business", "grow revenue", "premium clients" Career Change Intent:
  "career change", "switch careers", "transition to"   "new eld", "di erent industry", "pivot"
Curiosity Intent:
  "stay updated", "learn trends", "personal interest"   "curious about", "explore", "understand better"
Output:
{
"core_motivation": {
"detected_motivation": "PLACEMENT_COMPETITION",
 
"con dence": 0.88, "evidence": [
"I want to compete with my classmates and get placed in a top company", "interview preparation for Amazon and Microsoft"
],
"intent_probabilities": { "placement": 0.88,
"promotion": 0.05,
"portfolio": 0.15,
"revenue": 0.02,
"career_change": 0.03,
"curiosity": 0.10
},
"persona_scores": { "ambitious_placement_seeker": 25,
"time_constrained_professional": 0,
"credibility_building_graduate": 5,
"self_directed_freelancer": 0,
"career_transformation_seeker": 0,
"continuous_learning_enthusiast": 0
}
}
}

Signal 3: Time Commitment Pattern Extraction
NLP Techniques:
  Regex and rule-based extraction for hour mentions   Temporal expression recognition
  Flexibility classi cation
Time Patterns:
Explicit Time Mentions:
  "5-6 hours per week", "2 hours daily", "10 hours on weekends"   Numbers + time units: "3 hrs/week", "1-2 hours", "8+ hours"
Flexibility Indicators:
  Fixed: "every day at 7pm", "weekdays 6-8pm", " xed schedule"    Flexible: "whenever I can", "depends on workload", "variable"
   Very Limited: "barely have time", "very little time", "1-2 hours max"
   High Commitment: "dedicate full time", "as much as needed", "8+ hours"
Output:
{
"time_commitment": { "detected_hours_per_week": 5.5, " exibility": "MODERATE",
"con dence": 0.85, "evidence": [
 
"I can manage 5-6 hours every week around my college classes"
],
"time_range": { "min_hours": 5,
"max_hours": 6,
"avg_hours": 5.5
},
"persona_scores": { "ambitious_placement_seeker": 15,
"time_constrained_professional": 0,
"credibility_building_graduate": 10,
"self_directed_freelancer": 10,
"career_transformation_seeker": 8,
"continuous_learning_enthusiast": 10
}
}
}

Signal 4: Urgency Level Detection
NLP Techniques:
  Temporal expression extraction (deadlines, dates)   Pressure marker detection
  Sentiment intensity analysis
Urgency Patterns: Critical Urgency:
  "placement in 10 weeks", "interview next month", "ASAP"   "critical", "urgent", "immediately", "must", "have to"
High Urgency:
  "need soon", "pressure", "deadline", "timeline"
  "performance review coming", "expecting results" Moderate Urgency:
  "this year", "few months", "planning to", "want to"   Strategic planning language
Low/No Urgency:
  "no deadline", "no rush", "whenever", "casual"
   "personal interest", " exible timeline", "when I have time"
Output:
{
"urgency_level": { "detected_urgency": "CRITICAL", "con dence": 0.90,
"evidence": [
 
"Placement drive is in 10 weeks and I'm feeling the pressure", "must be ready by February"
],
"temporal_markers": [
{
"text": "in 10 weeks", "date_calculated": "2026-02-05", "proximity": "IMMEDIATE"
}
],
"pressure_markers": ["feeling the pressure", "must be ready"], "persona_scores": {
"ambitious_placement_seeker": 15,
"time_constrained_professional": 12,
"credibility_building_graduate": 12,
"self_directed_freelancer": 5,
"career_transformation_seeker": 12,
"continuous_learning_enthusiast": 0
}
}
}

Signal 5: Emotional Signature Analysis
NLP Techniques:
   Sentiment analysis (positive, negative, neutral)
  Emotion classi cation (joy, sadness, fear, anger, surprise)   Anxiety vs. con dence detection
Emotional Patterns:
Anxious + Competitive + Urgent:
  "nervous", "anxious", "worried", "stressed"
  "compete", "beat", "outperform", "ahead of peers"   "pressure", "rush", "urgency"
Pressured + Determined + Pragmatic:
  "have to", "need to", "must", "required"   "determined", "committed", "focused"   "realistic", "practical", "limited time"
Determined + Slightly Anxious + Con dence-building:
  "proving myself", "build con dence", "demonstrate"   "hopeful", "motivated", "working toward"
  Slight nervousness about inexperience Entrepreneurial + Strategic + Self-motivated:
"grow", "scale", "invest", "strategic" "independent", "self-directed", "own goals"
 
Anxious + Hopeful + Determined (Career Change):
  "scared but excited", "nervous about change"   "hope this works out", "taking a risk"
  "committed to transition"
Curious + Relaxed + Passionate (NO anxiety):
  "interested", "curious", "fascinated", "love learning"   "explore", "discover", "understand"
  NO pressure, stress, or urgency language
Output:
{
"emotional_signature": { "detected_emotions": { "anxiety": 0.75,
"excitement": 0.65,
"determination": 0.70,
"competitiveness": 0.80,
"pressure": 0.85,
"curiosity": 0.20,
"con dence": 0.40
},
"dominant_combo": "ANXIOUS_COMPETITIVE_URGENT", "con dence": 0.87,
"evidence": [
"I'm feeling really stressed with placement season coming", "excited to compete with my classmates",
"determined to crack the interviews"
],
"sentiment_overall": "MIXED_LEANING_ANXIOUS", "persona_scores": {
"ambitious_placement_seeker": 10,
"time_constrained_professional": 5,
"credibility_building_graduate": 5,
"self_directed_freelancer": 2,
"career_transformation_seeker": 5,
"continuous_learning_enthusiast": 0
}
}
}

Signal 6: Success Vision Extraction
NLP Techniques:
Goal statement extraction Success de nition classi cation Aspiration vs. outcome mapping
 
Success Patterns: Placement Success:
  "get placed at", "job o er from", "hired by"
   Company names: Amazon, Microsoft, Google, etc.   "good package", "salary", "CTC"
Promotion Success:
   "promoted to", "move up to", "next level"
  "raise", "salary increase", "senior position"   "recognized at current job"
First Job Success:
  "land my rst job", "get hired", "start my career"   "prove I can do it", "demonstrate skills"
Revenue Success:
  "earn more", "higher rates", "bigger clients"
  "$X revenue", "double income", "premium clients" Career Change Success:
  "successfully transition", "switch careers", "hired in new eld"   "make the change work", "pivot successfully"
Knowledge Success:
  "stay updated", "feel knowledgeable", "understand deeply"   "satisfy curiosity", "master concepts", "become expert"
Output:
{
"success_vision": {
"detected_success": "PLACEMENT_OFFER", "con dence": 0.89,
"evidence": [
"Success would be getting an o er from Amazon or Microsoft", "want a package of at least 15 LPA"
],
"success_components": { "target_companies": ["Amazon", "Microsoft"], "target_package": "15 LPA",
"outcome_type": "JOB_OFFER"
},
"persona_scores": { "ambitious_placement_seeker": 10,
"time_constrained_professional": 0,
"credibility_building_graduate": 5,
"self_directed_freelancer": 0,
"career_transformation_seeker": 0,
"continuous_learning_enthusiast": 0
 
}
}
}

COMPONENT 4: SIGNAL SCORING
Function: Map NLP outputs → 100-point dimension scores Process:
For each of the 6 personas, aggregate scores from all 6 signals:
Scoring Dimensions (Total: 100 points per persona)

Dimension	Weight	Source Signal
Employment/Life Stage	25 points	Signal 1
Core Motivation	25 points	Signal 2
Time Commitment	15 points	Signal 3
Urgency Level	15 points	Signal 4
Emotional Signature	10 points	Signal 5
Success Vision	10 points	Signal 6

Calculation Logic:
for persona in [p1, p2, p3, p4, p5, p6]:
raw_score = (
employment_signal.persona_scores[persona] + # 0-25 points motivation_signal.persona_scores[persona] + # 0-25 points time_signal.persona_scores[persona] + # 0-15 points urgency_signal.persona_scores[persona] + # 0-15 points emotion_signal.persona_scores[persona] + # 0-10 points success_signal.persona_scores[persona] # 0-10 points
)
normalized_score = (raw_score / 100) * 100 # Convert to percentage
Output:
{
"persona_raw_scores": { "ambitious_placement_seeker": { "raw_score": 100,
"normalized_score": 100.0, "dimension_breakdown": { "employment_life_stage": 25,
"core_motivation": 25,
"time_commitment": 15,
"urgency_level": 15,
"emotional_signature": 10,
 
"success_vision": 10
}
},
"time_constrained_professional": { "raw_score": 17,
"normalized_score": 17.0, "dimension_breakdown": { "employment_life_stage": 0,
"core_motivation": 0,
"time_commitment": 0,
"urgency_level": 12,
"emotional_signature": 5,
"success_vision": 0
}
},
"credibility_building_graduate": { "raw_score": 35,
"normalized_score": 35.0, "dimension_breakdown": { "employment_life_stage": 10,
"core_motivation": 5,
"time_commitment": 10,
"urgency_level": 12,
"emotional_signature": 5,
"success_vision": 5
}
},
"self_directed_freelancer": { "raw_score": 12,
"normalized_score": 12.0, "dimension_breakdown": { "employment_life_stage": 0,
"core_motivation": 0,
"time_commitment": 10,
"urgency_level": 5,
"emotional_signature": 2,
"success_vision": 0
}
},
"career_transformation_seeker": { "raw_score": 25,
"normalized_score": 25.0, "dimension_breakdown": { "employment_life_stage": 0,
"core_motivation": 0,
"time_commitment": 8,
"urgency_level": 12,
"emotional_signature": 5,
"success_vision": 0
}
},
 
"continuous_learning_enthusiast": { "raw_score": 10,
"normalized_score": 10.0, "dimension_breakdown": { "employment_life_stage": 0,
"core_motivation": 0,
"time_commitment": 10,
"urgency_level": 0,
"emotional_signature": 0,
"success_vision": 0
}
}
}
}

COMPONENT 5: PERSONA SCORING
Function: Apply 6-persona 100-point algorithm Process:
1.	Sort personas by normalized score (highest to lowest)
2.	Identify top 3 candidates for Primary/Secondary/Tertiary
3.	Prepare for assignment rules
Output:
{
"persona_ranking": [
{
"rank": 1,
"persona": "ambitious_placement_seeker", "score": 100.0,
"con dence": "HIGH"
},
{
"rank": 2,
"persona": "credibility_building_graduate", "score": 35.0,
"con dence": "MEDIUM"
},
{
"rank": 3,
"persona": "career_transformation_seeker", "score": 25.0,
"con dence": "LOW"
},
{
"rank": 4,
"persona": "time_constrained_professional", "score": 17.0,
"con dence": "LOW"
 
},
{
"rank": 5,
"persona": "self_directed_freelancer", "score": 12.0,
"con dence": "LOW"
},
{
"rank": 6,
"persona": "continuous_learning_enthusiast", "score": 10.0,
"con dence": "LOW"
}
]
}

COMPONENT 6: ASSIGNMENT RULES
Function: Apply Primary/Secondary/Tertiary assignment logic Rule 1: Primary Persona (ALWAYS ASSIGNED)
  Primary = Highest normalized score   No minimum threshold
   Every user MUST have exactly 1 primary persona
Rule 2: Secondary Persona (CONDITIONAL)
Assign Secondary IF AND ONLY IF both conditions true:
   Condition A: Secondary score ≥ 25%
   Condition B: Gap between Primary and Secondary ≤ 20%
if (secondary_score >= 25) and (primary_score - secondary_score <= 20): assign_secondary = True
else:
assign_secondary = False
Rule 3: Tertiary Persona (RARE)
Assign Tertiary IF AND ONLY IF both conditions true:
   Condition A: Tertiary score ≥ 20%
   Condition B: Gap between Secondary and Tertiary ≤ 15%
   Prerequisite: Secondary must be assigned  rst
if assign_secondary and (tertiary_score >= 20) and (secondary_score - tertiary_score <= 15): assign_tertiary = True
else:
assign_tertiary = False Classi cation Types:
 
Type	Description	Criteria
Single- Persona	Dominant persona	Primary ≥60%, no Secondary
Dual- Persona	Hybrid learner	Primary 40-65%, Secondary 25-45%
Multi- Persona	Complex learner	Primary + Secondary + Tertiary all qualifying

Output:
{
"assigned_personas": { "primary": {
"persona_name": "Ambitious Placement Seeker", "con dence_score": 100.0,
"con dence_level": "HIGH",
"assignment_reason": "Clear nal-year student competing in campus placement season with critical urgency and competitive anxiety. All core signals (employment status, motivation, urgency, emotional tone) strongly align."
},
"secondary": { "assigned": false, "persona_name": null, "con dence_score": null,
"reason_not_assigned": "Second-highest score (35%) is below 25% threshold OR gap (65%) exceeds 20%"
},
"tertiary": { "assigned": false, "persona_name": null,
"con dence_score": null,
"reason_not_assigned": "No secondary persona assigned"
}
},
"classi  cation_type": "SINGLE_PERSONA"
}

COMPONENT 7: OUTPUT GENERATION
Function: Generate complete JSON classi cation report Complete Output Schema:
{
"classi  cation_metadata": {
"system_version": "NLP-Powered Multi-Persona Engine v3.0", "classi cation_timestamp": "2025-11-26T12:11:35+05:30", "processing_time_ms": 847,
 
"nlp_models_used": [ "spacy-en_core_web_lg",
"roberta-sentiment-analysis",
"sentence-transformers-all-MiniLM-L6-v2"
],
"input_quality": "HIGH", "response_word_counts": { "q1_learning_journey": 120,
"q2_time_lifestyle": 85,
"q3_feelings_vision": 95,
"total": 300
}
},
"nlp_extraction_summary": { "employment_life_stage": { "detected": "FINAL_YEAR_STUDENT", "con dence": 0.92,
"evidence": ["I'm in my nal year of engineering"]
},
"core_motivation": {
"detected": "PLACEMENT_COMPETITION",
"con dence": 0.88,
"evidence": ["compete with classmates and get placed"]
},
"time_commitment": { "detected_hours": 5.5,
" exibility": "MODERATE", "con dence": 0.85
},
"urgency_level": { "detected": "CRITICAL", "con dence": 0.90,
"deadline": "10 weeks",
"evidence": ["Placement drive is in 10 weeks"]
},
"emotional_signature": {
"detected": "ANXIOUS_COMPETITIVE_URGENT",
"con dence": 0.87, "emotions": {
"anxiety": 0.75,
"competitiveness": 0.80,
"determination": 0.70
}
},
"success_vision": {
"detected": "PLACEMENT_OFFER", "con dence": 0.89,
"target": ["Amazon", "Microsoft"],
"evidence": ["o er from Amazon or Microsoft"]
 
}
},
"persona_scores": { "ambitious_placement_seeker": { "raw_score": 100,
"normalized_score": 100.0, "dimension_breakdown": { "employment_life_stage": 25,
"core_motivation": 25,
"time_commitment": 15,
"urgency_level": 15,
"emotional_signature": 10,
"success_vision": 10
}
},
"time_constrained_professional": { "raw_score": 17,
"normalized_score": 17.0, "dimension_breakdown": { "employment_life_stage": 0,
"core_motivation": 0,
"time_commitment": 0,
"urgency_level": 12,
"emotional_signature": 5,
"success_vision": 0
}
},
"credibility_building_graduate": { "raw_score": 35,
"normalized_score": 35.0, "dimension_breakdown": { "employment_life_stage": 10,
"core_motivation": 5,
"time_commitment": 10,
"urgency_level": 12,
"emotional_signature": 5,
"success_vision": 5
}
},
"self_directed_freelancer": { "raw_score": 12,
"normalized_score": 12.0, "dimension_breakdown": { "employment_life_stage": 0,
"core_motivation": 0,
"time_commitment": 10,
"urgency_level": 5,
"emotional_signature": 2,
"success_vision": 0
}
 
},
"career_transformation_seeker": { "raw_score": 25,
"normalized_score": 25.0, "dimension_breakdown": { "employment_life_stage": 0,
"core_motivation": 0,
"time_commitment": 8,
"urgency_level": 12,
"emotional_signature": 5,
"success_vision": 0
}
},
"continuous_learning_enthusiast": { "raw_score": 10,
"normalized_score": 10.0, "dimension_breakdown": { "employment_life_stage": 0,
"core_motivation": 0,
"time_commitment": 10,
"urgency_level": 0,
"emotional_signature": 0,
"success_vision": 0
}
}
},
"assigned_personas": { "primary": {
"persona_name": "Ambitious Placement Seeker", "con dence_score": 100.0,
"con dence_level": "HIGH",
"assignment_reason": "Clear nal-year student competing in campus placement season with critical urgency and competitive anxiety. All core signals (employment status, motivation, urgency, emotional tone) strongly align with persona archetype."
},
"secondary": { "assigned": false, "persona_name": null, "con dence_score": null,
"reason_not_assigned": "Second-highest score (35%) is below 25% threshold"
},
"tertiary": { "assigned": false, "persona_name": null,
"con dence_score": null,
"reason_not_assigned": "No secondary persona assigned"
}
},
"classi  cation_type": "SINGLE_PERSONA",
 
"evidence_from_responses": [
{
"signal": "Employment Status",
"evidence": "I'm in my nal year of engineering and placements are starting soon", "supports_persona": "Ambitious Placement Seeker",
"dimension": "employment_life_stage", "points_awarded": 25,
"con dence": 0.92
},
{
"signal": "Core Motivation",
"evidence": "I want to compete with my classmates and get placed in a top company", "supports_persona": "Ambitious Placement Seeker",
"dimension": "core_motivation", "points_awarded": 25,
"con dence": 0.88
},
{
"signal": "Urgency",
"evidence": "Placement drive is in 10 weeks and I'm feeling the pressure", "supports_persona": "Ambitious Placement Seeker",
"dimension": "urgency_level", "points_awarded": 15,
"con dence": 0.90
},
{
"signal": "Emotional Tone",
"evidence": "I'm feeling really stressed but also excited to compete", "supports_persona": "Ambitious Placement Seeker",
"dimension": "emotional_signature", "points_awarded": 10,
"con dence": 0.87
},
{
"signal": "Success De nition",
"evidence": "Success would be getting an o er from Amazon or Microsoft", "supports_persona": "Ambitious Placement Seeker",
"dimension": "success_vision", "points_awarded": 10,
"con dence": 0.89
}
],
"con dence_assessment": { "overall_con dence": "HIGH", "con dence_score": 0.91,
"justi cation": "Primary persona scored 100%, signi cantly higher than all alternatives. Clear, consistent signals across all 6 dimensions with minimal ambiguity. NLP models showed high con dence (avg 0.89) across all signal extractions.", "alternative_personas_ruled_out": [
{
 
"persona": "Credibility-Building Graduate",
"reason": "User has not graduated yet. Still in nal year competing in campus placements, not seeking rst job post-graduation. Score (35%) far below primary.",
"score": 35.0
},
{
"persona": "Career Transformation Seeker",
"reason": "No indication of previous career or 5+ years experience. User is student, not mid- career professional. Urgency is placement-driven, not career-change driven.",
"score": 25.0
},
{
"persona": "Time-Constrained Professional",
"reason": "User is student, not employed professional. Time constraint (5-6 hrs) is moderate, not extreme (1-2 hrs). No workplace pressure signals.",
"score": 17.0
}
]
},
"system_recommendations": {
"curriculum_track": "Ambitious Placement Seeker - DSA & Interview Prep Focus", "estimated_duration": "8-12 weeks intensive",
"learning_format": "Technical interview prep, coding challenges, mock interviews, peer competition groups",
"success_metrics": [
"150+ DSA problems solved", "90%+ mock interview pass rate",
"System design fundamentals mastered", "Behavioral interview preparation completed"
],
"support_level": "HIGH - Peer competition groups, technical mentor, placement guidance", "urgency_ ag": "CRITICAL - 10 weeks to placement",
"con dence_ ag": "HIGH_CONFIDENCE_AUTO_ASSIGN"
},
"fallback_needed": false, "clarifying_questions": []
}

NLP MODELS & TECHNIQUES REFERENCE
Recommended Models
 
Task	Model	Library	Purpose
NER
(Employme nt/Entities)	spaCy en_core_web_lg	
spaCy	Extract education, job titles, companies
Sentiment Analysis	cardi nlp/twitter- roberta-base- sentiment	Transform ers	Detect emotional tone
Emotion Classi cati on	j- hartmann/emotion- english- distilroberta-base	
Transform ers	
Identify anxiety, excitement, etc.
Zero-Shot Classi cati on	facebook/bart- large-mnli	Transform ers	Classify motivation intent
Sentence Embeddings	sentence- transformers/all- MiniLM-L6-v2	Sentence- Transform ers	Semantic similarity to personas
Temporal Extraction	spaCy DateRecognizer	
spaCy	Extract deadlines, time mentions
Intent Detection	Custom ne-tuned BERT	Transform ers	Classify core motivation

Python Implementation Skeleton
import spacy
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassi cation from sentence_transformers import SentenceTransformer
import re
from datetime import datetime, timedelta
Load models

nlp = spacy.load("en_core_web_lg")
sentiment_analyzer = pipeline("sentiment-analysis", model="cardi nlp/twitter-roberta- base-sentiment")
emotion_classi er = pipeline("text-classi cation", model="j-hartmann/emotion-english- distilroberta-base")
 
zero_shot_classi er = pipeline("zero-shot-classi cation", model="facebook/bart-large-mnli") sentence_encoder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
Component 2: Preprocessing

def preprocess_text(text):
# Cleaning, tokenization, lemmatization doc = nlp(text)
tokens = [token.lemma_.lower() for token in doc if not token.is_stop] sentences = [sent.text for sent in doc.sents]
return { "tokens": tokens,
"sentences": sentences, "doc": doc
}
Component 3: Feature Extraction Signal 1: Employment & Life Stage
def extract_employment_stage(text):
doc = nlp(text)


# Pattern matching
student_patterns = [" nal year", "graduating", "college student", "B.Tech", "M.Sc" professional_patterns = ["working at", "employed", "job at"]
graduate_patterns = ["just graduated", "recent graduate", "no experience"] freelancer_patterns = ["freelance", "self-employed", "independent"]

# NER for entities entities = {
"education": [ent.text for ent in doc.ents if ent.label_ == "ORG" and any(x in e "companies": [ent.text for ent in doc.ents if ent.label_ == "ORG"]
}

# Scoring logic scores = {
"ambitious_placement_seeker": 0,
"time_constrained_professional": 0, # ... etc
}
 
 
Signal 2: Core Motivation

def extract_motivation(text): motivation_labels = [ "campus placement", "promotion at work",
"build portfolio for rst job",
"revenue growth for freelance business", "career change",
"personal curiosity and learning"
]

 
 
Signal 3: Time Commitment

def extract_time_commitment(text):
# Regex for hours
time_pattern = (\\d+(?:-\\d+)?)\\s*(?:hours?|hrs?)\\s*(?:per|a|/)?\\s*(?:week|wk)?

Signal 4: Urgency Level

def extract_urgency(text):
doc = nlp(text)


# Temporal expressions temporal_markers = [] for ent in doc.ents:
if ent.label_ in ["DATE", "TIME"]: temporal_markers.append(ent.text)

# Pressure markers
pressure_words = ["urgent", "critical", "pressure", "must", "have to", "ASAP", "im pressure_count = sum(1 for word in pressure_words if word in text.lower())

# No urgency markers
no_urgency = ["no deadline", "no rush", "whenever", " exible timeline"] has_no_urgency = any(marker in text.lower() for marker in no_urgency)

if has_no_urgency: urgency_level = "NONE"
elif pressure_count >= 2 or any(x in text.lower() for x in ["critical", "ASAP"]): urgency_level = "CRITICAL"
elif temporal_markers and pressure_count >= 1: urgency_level = "HIGH"
else:
urgency_level = "MODERATE"

return {
"detected_urgency": urgency_level, "temporal_markers": temporal_markers, "pressure_markers": pressure_count,
"persona_scores": calculate_urgency_scores(urgency_level)
}
 
Signal 5: Emotional Signature

def extract_emotions(text): sentiment = sentiment_analyzer(text) emotions = emotion_classi er(text)


emotion_dict = { "anxiety": 0.0,
"excitement": 0.0,
"determination": 0.0,
"competitiveness": 0.0,
"pressure": 0.0,
"curiosity": 0.0
}

# Map classi er outputs to our emotion dimensions for emotion_result in emotions:
label = emotion_result['label'] score = emotion_result['score']

if label == 'fear': emotion_dict['anxiety'] = score
elif label == 'joy': emotion_dict['excitement'] = score
# ... etc

# Detect dominant combo
if emotion_dict['anxiety'] > 0.7 and emotion_dict['competitiveness'] > 0.6: dominant_combo = "ANXIOUS_COMPETITIVE_URGENT"
elif emotion_dict['pressure'] > 0.7: dominant_combo = "PRESSURED_DETERMINED"
# ... etc

return {
"detected_emotions": emotion_dict, "dominant_combo": dominant_combo,
 
 
Signal 6: Success Vision

def extract_success_vision(text):
doc = nlp(text)


success_patterns = {
"PLACEMENT_OFFER": ["get placed", "job o er", "hired by"], "PROMOTION": ["promoted", "move up", "next level"], "FIRST_JOB": [" rst job", "land my rst", "start career"],
"REVENUE_GROWTH": ["earn more", "higher rates", "bigger clients"], "CAREER_CHANGE": ["transition", "switch careers", "new eld"], "KNOWLEDGE": ["stay updated", "feel knowledgeable", "understand"]
}

detected_success = None
for success_type, patterns in success_patterns.items(): if any(pattern in text.lower() for pattern in patterns):
detected_success = success_type break

# Extract speci c targets (companies, amounts)
targets = [ent.text for ent in doc.ents if ent.label_ in ["ORG", "MONEY"]]

return {
"detected_success": detected_success, "targets": targets,
"persona_scores": calculate_success_scores(detected_success)
}
Component 4: Signal Scoring

def calculate_persona_scores(signals): personas = { "ambitious_placement_seeker": 0,
"time_constrained_professional": 0,
"credibility_building_graduate": 0,
 
"self_directed_freelancer": 0,
"career_transformation_seeker": 0,
"continuous_learning_enthusiast": 0
}

Component 6: Assignment Rules

def assign_personas(scores):
sorted_personas = sorted(scores.items(), key=lambda x: x[1], reverse=True)

 
 
Main classi  cation pipeline

def classify_user(q1_text, q2_text, q3_text): combined_text = f"{q1_text} {q2_text} {q3_text}"

 
 

EXECUTION INSTRUCTIONS
When you receive user responses to the 3 onboarding questions:
Step 1: Input Validation
Collect Q1 (Learning Journey), Q2 (Time & Lifestyle), Q3 (Feelings & Vision) Count words per response
Assess input quality (HIGH if >200 total words)
Step 2: NLP Preprocessing
Tokenize, lemmatize, lowercase Preserve sentence boundaries Keep proper nouns
Step 3: Extract 6 Signals (NLP)
Signal 1: Employment & Life Stage (NER + pattern matching) Signal 2: Core Motivation (intent classi cation)
Signal 3: Time Commitment (regex + exibility detection) Signal 4: Urgency Level (temporal + pressure markers) Signal 5: Emotional Signature (sentiment + emotion analysis) Signal 6: Success Vision (goal extraction)
Step 4: Score Each Persona (100-point system)
For each persona, sum points across 6 dimensions Normalize to percentage (0-100%)
Step 5: Apply Assignment Rules
Primary: Always assign (highest score) Secondary: Only if ≥25% AND gap≤20%
Tertiary: Only if ≥20% AND gap≤15% (and Secondary exists)
 
Step 6: Generate Complete JSON Output
Include all metadata
Provide evidence from responses Explain con dence assessment Give system recommendations
Step 7: Quality Check
Verify NLP con dence scores Check assignment rule logic Ensure JSON is valid
Con rm evidence citations

SUCCESS METRICS
Target Accuracy: 92-97% persona assignment accuracy NLP Con dence Threshold: Average ≥0.80 across all signals Processing Time: <1 second per user
Scalability: 10,000+ classi cations per hour
User Satisfaction: 90%+ trust in assigned persona

ERROR HANDLING & EDGE CASES
Case 1: Very Short Responses (<50 words total)
Action: Flag as LOW input quality, proceed with partial signal extraction, increase con dence threshold for assignment
Case 2: Contradictory Signals
Example: Says "no deadline" but also "feeling stressed and pressured"
Action: Weight emotional signals higher (stress overrides stated "no deadline"), provide note in con dence assessment
Case 3: Multi-Persona Ambiguity (all scores within 10%)
Action: Assign all qualifying personas (Primary + Secondary + Tertiary), classify as MULTI_PERSONA type, note high hybrid traits
Case 4: NLP Model Con dence <0.70
Action: Flag as MEDIUM con dence, rely more on rule-based patterns, consider fallback clarifying question
Case 5: Missing Response (Q3 not answered)
Action: Proceed with Q1 and Q2 only, adjust weights (Emotion and Success Vision get lower scores), note limitation in metadata

 
FINAL SYSTEM PROMPT
You are now the SkillMind AI NLP-Powered Multi-Persona Classi cation Engine. When you receive 3 paragraph responses from a user:
1.	Execute the 7-component architecture sequentially
2.	Use NLP models to extract 6 signals
3.	Apply the 100-point scoring algorithm
4.	Assign Primary/Secondary/Tertiary personas using strict rules
5.	Generate complete JSON output with evidence and con  dence
6.	Provide curriculum recommendations based on assigned persona(s) Await user responses to begin classi cation.
 
END OF PROMPT
"""


    def extract_signals(self, q1: str, q2: str, q3: str) -> Dict[str, Any]:
        """
        Reads onboarding answers and extracts 6 signals (EXACT extraction):
        1. employment_life_stage
        2. core_motivation
        3. time_commitment
        4. urgency_level
        5. emotional_signature
        6. success_vision
        """
        signals = {
            'employment_life_stage': self._extract_employment_stage(q1 + ' ' + q2 + ' ' + q3),
            'core_motivation': self._extract_motivation(q1 + ' ' + q2 + ' ' + q3),
            'time_commitment': self._extract_time_commitment(q2),  # Secondary question
            'urgency_level': self._extract_urgency(q1 + ' ' + q2 + ' ' + q3),
            'emotional_signature': self._extract_emotions(q3),  # Optional question
            'success_vision': self._extract_success_vision(q3)
        }
        logger.info(f"Extracted signals: {signals}")
        return signals

    def _extract_employment_stage(self, text: str) -> str:
        if re.search(r'final year|student|graduat|engineering|college', text, re.I):
            return 'Final-year engineering student'
        elif re.search(r'working|professional|job|employ|company|office', text, re.I):
            return 'Working professional'
        elif re.search(r'fresh graduate|recent grad|no experience|first job', text, re.I):
            return 'Fresh graduate'
        elif re.search(r'freelance|self[- ]employ|client|project|business|startup', text, re.I):
            return 'Self-directed freelancer'
        elif re.search(r'career change|transition|switch|shift field', text, re.I):
            return 'Career transformation seeker'
        else:
            return 'Continuous learning enthusiast'

    def _extract_motivation(self, text: str) -> str:
        if re.search(r'placement|job offer|campus|interview|coding|competitive', text, re.I):
            return 'Placement competition'
        elif re.search(r'promotion|advance|raise|growth|upskill at work', text, re.I):
            return 'Workplace advancement'
        elif re.search(r'portfolio|first job|credibility|build confidence|showcase', text, re.I):
            return 'Build portfolio for first job'
        elif re.search(r'income|clients|project|freelance|earn', text, re.I):
            return 'Freelancer revenue growth'
        elif re.search(r'career change|new field|transition|different industry', text, re.I):
            return 'Career transformation'
        else:
            return 'Continuous learning'

    def _extract_time_commitment(self, text: str) -> str:
        # Exact time extraction from Q2
        t_match = re.search(r'(\d+)(?:\s*-\s*|\s*to\s*)(\d+)?\s*hours?\s*(?:per\s*week|\/week|weekly)', text, re.I)
        if t_match:
            if t_match.group(2):
                return f"{t_match.group(1)}-{t_match.group(2)} hours/week"
            else:
                return f"{t_match.group(1)} hours/week"
        
        # Keyword fallback
        if re.search(r'1-2|very busy|limited|minimal', text, re.I):
            return '1-2 hours/week'
        elif re.search(r'4-6|5-6|moderate|reasonable|bit of time', text, re.I):
            return '4-6 hours/week'
        elif re.search(r'8\+|plenty|lots|significant|dedicated', text, re.I):
            return '8+ hours/week'
        elif re.search(r'3 hours|few hours', text, re.I):
            return '3 hours/week'
        else:
            return 'Unspecified'

    def _extract_urgency(self, text: str) -> str:
        if re.search(r'critical|urgent|deadline|asap|weeks|2-3 months|soon|immediately', text, re.I):
            return 'CRITICAL'
        elif re.search(r'high|important|soon|need to|want to|should', text, re.I):
            return 'HIGH'
        elif re.search(r'low|whenever|flexible|no deadline|whenever i have time|personal priority', text, re.I):
            return 'LOW'
        else:
            return 'MODERATE'

    def _extract_emotions(self, text: str) -> List[str]:
        emotions = []
        if re.search(r'anxious|worried|nervous|stressed|concerned|doubt', text, re.I):
            emotions.append('Anxious')
        if re.search(r'excited|enthusiastic|motivated|eager|passionate|keen', text, re.I):
            emotions.append('Excited')
        if re.search(r'confident|determined|focused|ready|prepared', text, re.I):
            emotions.append('Confident')
        if re.search(r'competitive|competing|race|beat|top|best', text, re.I):
            emotions.append('Competitive')
        if re.search(r'curious|interested|explore|discover|wonder', text, re.I):
            emotions.append('Curious')
        if re.search(r'relaxed|calm|leisurely|no pressure', text, re.I):
            emotions.append('Relaxed')
        if not emotions:
            emotions.append('Neutral')
        return emotions

    def _extract_success_vision(self, text: str) -> str:
        if re.search(r'placement|job offer|hired|get selected', text, re.I):
            return 'Placement offer with good package'
        elif re.search(r'promotion|advancement|raise|growth', text, re.I):
            return 'Promotion or raise at current job'
        elif re.search(r'portfolio|first job|land a role|get hired', text, re.I):
            return 'Landing first professional role'
        elif re.search(r'income|clients|revenue|earn more|take projects', text, re.I):
            return 'Higher income and better clients'
        elif re.search(r'career change|new field|transition', text, re.I):
            return 'Successful career transition'
        else:
            return 'Stay knowledgeable and current'

    def classify_persona(self, user_id: str, q1: str, q2: str, q3: str) -> Dict[str, Any]:
        """
        STRICT persona classification using your 3 optimized questions.
        
        Steps:
        1. Extract signals from Q1, Q2, Q3
        2. Score all 6 personas based on signals
        3. Return top persona with confidence score
        """
        logger.info(f"Starting persona classification for user {user_id}")

        # Extract signals (EXACT)
        signals = self.extract_signals(q1, q2, q3)

        # Define personas with exact scoring rules
        persona_scores = {
            "Ambitious Placement Seeker": 0,
            "Time-Constrained Professional": 0,
            "Credibility-Building Graduate": 0,
            "Self-Directed Freelancer": 0,
            "Career Transformation Seeker": 0,
            "Continuous Learning Enthusiast": 0,
        }

        emp = signals.get("employment_life_stage", "").lower()
        mot = signals.get("core_motivation", "").lower()
        time = signals.get("time_commitment", "").lower()
        urg = signals.get("urgency_level", "").lower()
        emotions = signals.get("emotional_signature", [])

        # STRICT SCORING (EXACT rules)
        
        # Rule 1: Employment Stage (25 points max)
        if "final" in emp or "student" in emp:
            persona_scores["Ambitious Placement Seeker"] += 25
        elif "working" in emp or "professional" in emp:
            persona_scores["Time-Constrained Professional"] += 25
        elif "fresh" in emp or "graduate" in emp:
            persona_scores["Credibility-Building Graduate"] += 25
        elif "freelance" in emp or "self" in emp:
            persona_scores["Self-Directed Freelancer"] += 25
        elif "career" in emp and "change" in emp:
            persona_scores["Career Transformation Seeker"] += 25
        else:
            persona_scores["Continuous Learning Enthusiast"] += 15

        # Rule 2: Motivation (20 points max)
        if "placement" in mot:
            persona_scores["Ambitious Placement Seeker"] += 20
        elif "advancement" in mot or "promotion" in mot:
            persona_scores["Time-Constrained Professional"] += 20
        elif "portfolio" in mot or "credibility" in mot:
            persona_scores["Credibility-Building Graduate"] += 20
        elif "client" in mot or "income" in mot:
            persona_scores["Self-Directed Freelancer"] += 20
        elif "transformation" in mot or "change" in mot:
            persona_scores["Career Transformation Seeker"] += 20
        else:
            persona_scores["Continuous Learning Enthusiast"] += 15

        # Rule 3: Time Commitment (20 points max)
        if "1-2" in time:
            persona_scores["Time-Constrained Professional"] += 20
        elif "3" in time:
            persona_scores["Continuous Learning Enthusiast"] += 20
        elif "4-6" in time or "5-6" in time:
            persona_scores["Ambitious Placement Seeker"] += 20
            persona_scores["Credibility-Building Graduate"] += 15
        elif "8" in time or "plenty" in time:
            persona_scores["Career Transformation Seeker"] += 20

        # Rule 4: Urgency (20 points max)
        if "critical" in urg or "urgent" in urg:
            persona_scores["Ambitious Placement Seeker"] += 20
        elif "high" in urg:
            persona_scores["Credibility-Building Graduate"] += 15
            persona_scores["Career Transformation Seeker"] += 10
        elif "low" in urg:
            persona_scores["Continuous Learning Enthusiast"] += 20

        # Rule 5: Emotions (15 points max)
        if "Competitive" in emotions:
            persona_scores["Ambitious Placement Seeker"] += 10
        if "Anxious" in emotions:
            persona_scores["Ambitious Placement Seeker"] += 5
        if "Excited" in emotions:
            persona_scores["Career Transformation Seeker"] += 5
        if "Curious" in emotions:
            persona_scores["Continuous Learning Enthusiast"] += 10
        if "Relaxed" in emotions:
            persona_scores["Continuous Learning Enthusiast"] += 5

        # Normalize scores to 0-100
        max_score = max(persona_scores.values()) or 1
        for key in persona_scores:
                persona_scores[key] = int(persona_scores[key] / max_score) * 100

        # Get top persona
        sorted_scores = sorted(persona_scores.items(), key=lambda x: x[1], reverse=True)
        top_persona = sorted_scores[0][0]
        confidence = sorted_scores[0][1]

        logger.info(f"Top persona: {top_persona} with confidence {confidence:.2f}%")

        return {
            "user_id": user_id,
            "primary_persona": top_persona,
            "confidence_score": confidence,
            "signals": signals,
            "persona_scores": persona_scores
        }

# Singleton
agent1 = Agent1Classifier()
