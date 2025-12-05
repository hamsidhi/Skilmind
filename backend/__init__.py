import json
import copy
from typing import Dict, Any, List

class Agent2Generator:
    def __init__(self):
        # Load the base curriculum once when class is created
        with open('./backend/data/ugc_curriculum.json', 'r', encoding='utf-8') as f:
            self.base_curriculum = json.load(f)

    def load_persona_pacing(self, persona: str) -> Dict[str, Any]:
        pacing_map = {
            "Ambitious Placement Seeker": {
                "duration_weeks": 8,
                "hours_per_week": 6,
                "intensity": "accelerated",
                "exercise_difficulty": "Medium",
                "exercise_count": 10,
                "tone": "Urgent, motivating, competitive"
            },
            "Time-Constrained Professional": {
                "duration_weeks": 20,
                "hours_per_week": 1.5,
                "intensity": "micro-paced",
                "exercise_difficulty": "Easy",
                "exercise_count": 4,
                "tone": "Efficient, no-nonsense, pragmatic"
            },
            "Credibility-Building Graduate": {
                "duration_weeks": 12,
                "hours_per_week": 7,
                "intensity": "standard",
                "exercise_difficulty": "Medium",
                "exercise_count": 5,
                "tone": "Encouraging, confidence-building"
            },
            "Self-Directed Freelancer": {
                "duration_weeks": 12,
                "hours_per_week": 4,
                "intensity": "flexible",
                "exercise_difficulty": "Easy-Medium",
                "exercise_count": 6,
                "tone": "Entrepreneurial, self-motivated"
            },
            "Career Transformation Seeker": {
                "duration_weeks": 16,
                "hours_per_week": 5,
                "intensity": "intensive",
                "exercise_difficulty": "Medium-Hard",
                "exercise_count": 8,
                "tone": "Hopeful, determined, immersive"
            },
            "Continuous Learning Enthusiast": {
                "duration_weeks": 16,
                "hours_per_week": 3,
                "intensity": "flexible",
                "exercise_difficulty": "Easy",
                "exercise_count": 5,
                "tone": "Curious, relaxed, passionate"
            }
        }
        pacing = pacing_map.get(persona)
        if pacing:
            print(f"[DEBUG] Loaded pacing for persona '{persona}': {pacing}")
            return pacing
        else:
            print(f"[WARN] Persona '{persona}' not found in pacing map. Returning default pacing.")
            return pacing_map["Continuous Learning Enthusiast"]

    def generate_curriculum(self, persona: str) -> Dict[str, Any]:
        pacing = self.load_persona_pacing(persona)
        # Deep copy to avoid messing with original data
        curriculum = copy.deepcopy(self.base_curriculum)

        # Filter or update modules as per pacing or persona logic (simplified example)
        # Here we just keep all modules but you can filter based on persona needs
        modules = curriculum.get("modules", [])
        print(f"[DEBUG] Total modules in base curriculum: {len(modules)}")

        # Update pacing metadata
        curriculum["persona"] = persona
        curriculum["duration_weeks"] = pacing.get("duration_weeks")
        curriculum["hours_per_week"] = pacing.get("hours_per_week")
        curriculum["intensity"] = pacing.get("intensity")
        curriculum["exercise_difficulty"] = pacing.get("exercise_difficulty")
        curriculum["exercise_count"] = pacing.get("exercise_count")
        curriculum["tone"] = pacing.get("tone")

        # Calculate total hours for curriculum
        total_hours = pacing.get("duration_weeks", 0) * pacing.get("hours_per_week", 0)
        curriculum["total_hours"] = total_hours

        print(f"[DEBUG] Persona: {persona}")
        print(f"[DEBUG] Selected modules count: {len(modules)}")
        print(f"[DEBUG] Total hours planned: {total_hours}")

        return curriculum

# Singleton instance to use everywhere
agent2 = Agent2Generator()
