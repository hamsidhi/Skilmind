from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any
import json

from backend.database_connection import db

router = APIRouter()


class CurriculumResponse(BaseModel):
    curriculum_id: str
    user_id: str
    persona: str
    total_hours: int
    modules: int
    pdf_url: Optional[str] = None
    audio_script_url: Optional[str] = None


@router.post("/generate/{user_id}")
async def generate_curriculum(user_id: str):
    """
    Generate curriculum summary for a user.

    The full curriculum JSON has already been generated and stored.
    Here we:
      - fetch the latest curriculum row from DB
      - derive persona, total_hours, and modules from curriculum_json
    """

    # 1) Fetch latest curriculum row for this user
    result = db.get_user_curriculum(user_id)

    if not result or not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curriculum not found",
        )

    curriculum_data: Dict[str, Any] = result.get("data") or {}

    # 2) Extract curriculum_json from the row
    curriculum_json = curriculum_data.get("curriculum_json")

    # If it's stored as TEXT, parse it
    if isinstance(curriculum_json, str):
        try:
            curriculum_json = json.loads(curriculum_json)
        except json.JSONDecodeError:
            curriculum_json = {}

    if not isinstance(curriculum_json, dict):
        curriculum_json = {}

    # 3) Persona name: prefer JSON persona, fall back to DB fields
    persona_name = (
        curriculum_json.get("persona")
        or curriculum_data.get("persona")
        or curriculum_data.get("persona_id")
        or "Unknown"
    )

    # 4) Total hours: prefer DB column if non-zero, else JSON
    total_hours = curriculum_data.get("total_hours")
    if not total_hours:
        total_hours = curriculum_json.get("total_hours", 0)

    # 5) Modules count: prefer DB column if non-zero, else len(JSON["modules"])
    modules_count = curriculum_data.get("modules_count")
    if not modules_count:
        modules_list = curriculum_json.get("modules", []) or []
        modules_count = len(modules_list)

    # 6) Build response – IDs may be missing, so fall back safely
    curriculum_id = str(curriculum_data.get("id", ""))
    user_id_out = str(curriculum_data.get("user_id", user_id))

    return CurriculumResponse(
        curriculum_id=curriculum_id,
        user_id=user_id_out,
        persona=str(persona_name),
        total_hours=int(total_hours or 0),
        modules=int(modules_count or 0),
        pdf_url=curriculum_data.get("pdf_url"),
        audio_script_url=curriculum_data.get("audio_script_url"),
    )


@router.get("/{curriculum_id}", summary="Get full curriculum details")
async def get_curriculum(curriculum_id: str):
    """
    Retrieve full curriculum JSON by curriculum ID.

    Returns the actual curriculum_json merged with basic metadata so the client
    (and tests) see persona, duration_weeks, hours_per_week, intensity, etc.
    """
    curriculum_result = db.get_curriculum(curriculum_id)

    if not curriculum_result.get("success") or not curriculum_result.get("data"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curriculum not found",
        )

    row = curriculum_result["data"]

    curriculum_json = row.get("curriculum_json")

    # If stored as TEXT, parse it
    if isinstance(curriculum_json, str):
        try:
            import json as _json
            curriculum_json = _json.loads(curriculum_json)
        except Exception:
            curriculum_json = {}

    if not isinstance(curriculum_json, dict):
        curriculum_json = {}

    # Merge metadata + JSON content into one response object
    full_curriculum = {
        "id": row.get("id"),
        "curriculum_id": row.get("id"),
        "user_id": row.get("user_id"),
        "persona": curriculum_json.get("persona"),
        "duration_weeks": curriculum_json.get("duration_weeks"),
        "hours_per_week": curriculum_json.get("hours_per_week"),
        "intensity": curriculum_json.get("intensity"),
        "total_hours": curriculum_json.get("total_hours"),
        "modules": curriculum_json.get("modules", []),
        "curriculum_json": curriculum_json,  # keep full structure if you need it
    }

    return full_curriculum
