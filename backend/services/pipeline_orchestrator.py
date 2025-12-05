import logging
from typing import Dict, Any

from backend.agents.agent1_classifier import agent1
from backend.agents.agent2_generator import agent2
from backend.database_connection import db
from backend.schemas.state import PipelineState, OnboardingState, PersonaState, CurriculumState
from backend.services.tts_service import tts_service

logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    def __init__(self) -> None:
        self.state_store: Dict[str, Dict[str, Any]] = {}

    def get_user_state(self, user_id: str) -> Dict[str, Any]:
        return self.state_store.get(user_id, {})

    def run_full_pipeline(self, user_id: str, q1: str, q2: str, q3: str) -> Dict[str, Any]:
        state = PipelineState(
            user_id=user_id, step="INIT",
            onboarding=OnboardingState(q1_learning_journey=q1, q2_time_lifestyle=q2, q3_feelings_vision=q3)
        )
        logger.info(f"[{state.step}] Pipeline started for user {state.user_id}")

        # 1. PERSONA
        state.step = "PERSONA"
        try:
            persona_result = agent1.classify_persona(
                state.user_id, 
                state.onboarding.q1_learning_journey or "", 
                state.onboarding.q2_time_lifestyle or "", 
                state.onboarding.q3_feelings_vision or ""
            )
            if "error" in persona_result:
                state.error = persona_result["error"]
                self.state_store[user_id] = state.model_dump()
                return {"success": False, "error": state.error}

            state.persona = PersonaState(
                primary_persona=persona_result.get("primary_persona"),
                confidence_score=persona_result.get("confidence_score"),
                signals=persona_result.get("signals", {}),
                raw_classification_result=persona_result
            )
            
            save_persona = db.store_persona_assignment(
                user_id=state.user_id,
                primary_persona=state.persona.primary_persona or "Unknown",
                confidence_score=state.persona.confidence_score or 0.0,
                signals=state.persona.signals,
            )
            if not save_persona["success"]:
                state.error = "Failed to save persona"
                self.state_store[user_id] = state.model_dump()
                return {"success": False, "error": state.error}

            state.persona.persona_id = save_persona["data"]["id"]
            logger.info(f"[{state.step}] Classified: {state.persona.primary_persona}")

        except Exception as e:
            state.error = str(e)
            self.state_store[user_id] = state.model_dump()
            return {"success": False, "error": state.error}

        # 2. CURRICULUM
        state.step = "CURRICULUM"
        try:
            target_persona = state.persona.primary_persona or "Continuous Learning Enthusiast"
            logger.info(f"[{state.step}] Generating for {target_persona}")
            
            curriculum_json = agent2.generate_curriculum(target_persona)
            curriculum_json["pacing"] = curriculum_json.get("pacing", {})
            modules = curriculum_json.get("modules", [])
            
            raw_total_hours = curriculum_json.get("total_hours")
            if not raw_total_hours:
                raw_total_hours = sum((m.get("duration_hours") or 0) for m in modules)
            
            state.curriculum = CurriculumState(
                persona_name=target_persona,
                total_hours=int(raw_total_hours),
                modules_count=len(modules),
                difficulty_level=curriculum_json.get("pacing", {}).get("intensity", "Medium"),
                curriculum_json=curriculum_json
            )

            save_curriculum = db.store_curriculum(
                user_id=state.user_id,
                persona_id=state.persona.persona_id or "",
                curriculum_json=state.curriculum.curriculum_json,
                teaching_methodology=state.curriculum.curriculum_json.get("teaching_methodology", {}),
                total_hours=state.curriculum.total_hours,
                modules_count=state.curriculum.modules_count,
                difficulty_level=state.curriculum.difficulty_level,
            )

            if not save_curriculum["success"]:
                state.error = "Failed to save curriculum"
                self.state_store[user_id] = state.model_dump()
                return {"success": False, "error": state.error}

            state.curriculum.curriculum_id = save_curriculum["data"]["id"]
            
            # 3. TTS
            state.step = "TTS_GENERATION"
            try:
                first_module = next((m for m in modules if m.get("module_number") == 1), None)
                if first_module:
                    script_text = (
                        f"Welcome to your personalized course. "
                        f"Module 1 is titled {first_module.get('title', 'Introduction')}. "
                        f"Let's get started."
                    )
                    logger.info(f"[{state.step}] Generating audio for Module 1...")
                    audio_filename = tts_service.generate_audio(
                        text=script_text, 
                        filename_prefix=f"curr_{state.curriculum.curriculum_id}_mod_1"
                    )
                    
                    if audio_filename:
                        # FIX: Added 'or ""' to ensure string is passed
                        db.store_audio_script(
                            curriculum_id=state.curriculum.curriculum_id or "",
                            module_number=1,
                            content=script_text,
                            audio_file_path=audio_filename
                        )
                        logger.info(f"[{state.step}] Audio saved: {audio_filename}")
                    else:
                        logger.warning(f"[{state.step}] TTS failed (empty file).")
            except Exception as e:
                logger.error(f"[{state.step}] TTS Generation failed: {e}")

            state.step = "COMPLETE"
            logger.info(f"[{state.step}] Pipeline finished successfully.")
            self.state_store[user_id] = state.model_dump()

        except Exception as e:
            state.error = str(e)
            self.state_store[user_id] = state.model_dump()
            return {"success": False, "error": state.error}

        return {
            "success": True,
            "user_id": state.user_id,
            "persona": {"name": state.persona.primary_persona, "confidence": state.persona.confidence_score},
            "curriculum_id": state.curriculum.curriculum_id,
            "curriculum": state.curriculum.curriculum_json,
        }

pipeline_orchestrator = PipelineOrchestrator()
