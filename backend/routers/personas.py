# routers/personas.py
# FastAPI router to run persona classification (Agent 1) and retrieve assigned persona

from fastapi import APIRouter, HTTPException, status
from backend.database_connection import db
from backend.services.pipeline_orchestrator import pipeline_orchestrator

router = APIRouter()

@router.post("/classify/{user_id}", summary="Classify persona for a user")
async def classify_persona(user_id: str):
    """
    Runs Agent 1 to classify the user's persona based on stored onboarding responses.
    """
    # Get user responses
    responses = db.get_user_responses(user_id)
    if not responses["success"]:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User responses not found")

    q1 = responses["data"]["q1_learning_journey"]
    q2 = responses["data"]["q2_time_lifestyle"]
    q3 = responses["data"]["q3_feelings_vision"]

    # Run classification
    result = pipeline_orchestrator.run_full_pipeline(user_id, q1, q2, q3)
    if not result.get("success", False):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error", "Classification failed"))

    return {
        "user_id": user_id,
        "primary_persona": result["persona"]["name"],
        "confidence_score": result["persona"]["confidence"],
        "curriculum_id": result["curriculum_id"]
    }
