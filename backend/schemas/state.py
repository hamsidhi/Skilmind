from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class OnboardingState(BaseModel):
    q1_learning_journey: Optional[str] = None
    q2_time_lifestyle: Optional[str] = None
    q3_feelings_vision: Optional[str] = None


class PersonaState(BaseModel):
    primary_persona: Optional[str] = None
    confidence_score: Optional[float] = None
    persona_id: Optional[str] = None
    signals: Dict[str, Any] = Field(default_factory=dict)
    raw_classification_result: Dict[str, Any] = Field(default_factory=dict)


class CurriculumState(BaseModel):
    curriculum_id: Optional[str] = None
    persona_name: Optional[str] = None
    total_hours: int = 0
    modules_count: int = 0
    difficulty_level: str = "Medium"
    curriculum_json: Dict[str, Any] = Field(default_factory=dict)


class PipelineState(BaseModel):
    """
    Global state for the SkillMind pipeline.
    Pass this object between agents/steps instead of loose dictionaries.
    """
    user_id: str
    step: str = "INIT"  # e.g., INIT, ONBOARDING, PERSONA, CURRICULUM, COMPLETE, ERROR
    error: Optional[str] = None

    onboarding: OnboardingState = Field(default_factory=OnboardingState)
    persona: PersonaState = Field(default_factory=PersonaState)
    curriculum: CurriculumState = Field(default_factory=CurriculumState)
