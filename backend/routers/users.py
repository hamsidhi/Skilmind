# routers/users.py
# FastAPI router to manage user-related actions

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Optional
from backend.database_connection import db
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Request body schema for user registration
class UserRegisterRequest(BaseModel):
    name: str
    email: EmailStr

# Request body schema for onboarding responses
class UserOnboardingRequest(BaseModel):
    q1_learning_journey: str
    q2_time_lifestyle: str
    q3_feelings_vision: str

@router.post("/register", summary="Register a new user")
async def register_user(user: UserRegisterRequest):
    """
    Registers a new user with name and email.
    """
    result = db.create_user(user.name, user.email)
    if not result["success"]:
        logger.error(f"User registration failed: {result['error']}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["error"])
    return {"success": True, "user_id": result["data"]["id"], "message": "User registered successfully."}

@router.post("/{user_id}/onboarding", summary="Submit onboarding responses")
async def submit_onboarding(user_id: str, responses: UserOnboardingRequest):
    """
    Stores the user's onboarding answers for persona classification.
    """
    # Check if user exists
    user = db.get_user(user_id)
    if not user["success"]:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    
    # Save responses
    result = db.save_onboarding_responses(
        user_id,
        responses.q1_learning_journey,
        responses.q2_time_lifestyle,
        responses.q3_feelings_vision
    )
    
    if not result["success"]:
        logger.error(f"Failed to save onboarding responses: {result['error']}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to save responses.")
    
    return {"success": True, "message": "Onboarding responses saved successfully.", "user_id": user_id}

# Optionally, add an endpoint to get user progress etc. if desired
