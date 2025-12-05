from fastapi import APIRouter, HTTPException
from backend.services.pipeline_orchestrator import pipeline_orchestrator

router = APIRouter()

@router.get("/state/{user_id}", summary="Get pipeline state for a user")
async def get_pipeline_state(user_id: str):
    state = pipeline_orchestrator.get_user_state(user_id)
    if not state:
        raise HTTPException(status_code=404, detail="State not found (maybe server restarted?)")
    return state
