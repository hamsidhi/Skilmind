# backend/database_connection.py

from supabase import create_client
from backend.config import settings
import logging
from typing import Dict, Any, List, Optional, cast

logger = logging.getLogger(__name__)

# Basic safety checks
assert settings.SUPABASE_URL is not None, "SUPABASE_URL must be set in .env"
assert settings.SUPABASE_KEY is not None, "SUPABASE_KEY must be set in .env"

supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)


class SupabaseConnector:
    def create_user(self, name: str, email: str) -> Dict[str, Any]:
        try:
            response = supabase.table("user_profiles").insert({"name": name, "email": email}).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "No data returned"}
        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            return {"success": False, "error": str(e)}

    def get_user(self, user_id: str) -> Dict[str, Any]:
        try:
            response = supabase.table("user_profiles").select("*").eq("id", user_id).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "User not found"}
        except Exception as e:
            logger.error(f"Failed to get user {user_id}: {e}")
            return {"success": False, "error": str(e)}

    def save_onboarding_responses(self, user_id: str, q1: str, q2: str, q3: str) -> Dict[str, Any]:
        try:
            response = supabase.table("user_responses").insert({
                "user_id": user_id, "q1_learning_journey": q1,
                "q2_time_lifestyle": q2, "q3_feelings_vision": q3,
            }).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Failed to save response"}
        except Exception as e:
            logger.error(f"Failed to save onboarding responses: {e}")
            return {"success": False, "error": str(e)}

    def get_user_responses(self, user_id: str) -> Dict[str, Any]:
        try:
            response = supabase.table("user_responses").select("*").eq("user_id", user_id).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_user_persona(self, user_id: str) -> Dict[str, Any]:
        try:
            response = supabase.table("learner_personas").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(1).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def store_persona_assignment(self, user_id: str, primary_persona: str, confidence_score: float, signals: dict) -> Dict[str, Any]:
        try:
            response = supabase.table("learner_personas").insert({
                "user_id": user_id, "primary_persona": primary_persona,
                "confidence_score": confidence_score, "signals": signals,
            }).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Failed to insert"}
        except Exception as e:
            logger.error(f"Failed to save persona: {e}")
            return {"success": False, "error": str(e)}

    def get_user_curriculum(self, user_id: str) -> Dict[str, Any]:
        try:
            response = supabase.table("learner_curricula").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(1).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_curriculum(self, curriculum_id: str) -> Dict[str, Any]:
        try:
            response = supabase.table("learner_curricula").select("*").eq("id", curriculum_id).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def store_curriculum(self, user_id: str, persona_id: str, curriculum_json: dict, teaching_methodology: dict, total_hours: int, modules_count: int, difficulty_level: str) -> Dict[str, Any]:
        try:
            print(f"\n[DB_SAVE] total_hours={total_hours}, modules={modules_count}")
            response = supabase.table("learner_curricula").insert({
                "user_id": user_id, "persona_id": persona_id,
                "curriculum_json": curriculum_json, "teaching_methodology": teaching_methodology,
                "total_hours": int(total_hours), "modules_count": int(modules_count),
                "difficulty_level": difficulty_level,
            }).execute()
            
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                # This line caused errors before because Pylance didn't know 'data' was a list of dicts
                print(f"[DB_SAVE] Saved ID: {data[0].get('id')}\n")
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "No data returned"}
        except Exception as e:
            logger.error(f"Failed to save curriculum: {e}")
            return {"success": False, "error": str(e)}

    def store_audio_script(self, curriculum_id: str, module_number: int, content: str, audio_file_path: str, duration_seconds: int = 0) -> Dict[str, Any]:
        try:
            response = supabase.table("audio_scripts").insert({
                "curriculum_id": curriculum_id, "module_number": module_number,
                "content": content, "audio_file_path": audio_file_path,
                "duration_seconds": duration_seconds
            }).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Failed to insert audio"}
        except Exception as e:
            logger.error(f"Audio script store failed: {e}")
            return {"success": False, "error": str(e)}

    def get_audio_script(self, curriculum_id: str, module_number: int) -> Dict[str, Any]:
        try:
            response = supabase.table("audio_scripts").select("*").eq("curriculum_id", curriculum_id).eq("module_number", module_number).limit(1).execute()
            data = cast(List[Dict[str, Any]], response.data)
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}


db = SupabaseConnector()
