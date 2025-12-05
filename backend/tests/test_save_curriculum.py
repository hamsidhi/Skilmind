from backend.database_connection import db
from backend.agents.agent2_generator import agent2

def test_save_curriculum():
    user_id = "5f35aa72-3ad4-4b8d-aefa-970bc9005408"  # replace with actual user ID
    persona = "Ambitious Placement Seeker"  # example persona
    
    # Generate curriculum using Agent2
    curriculum = agent2.generate_curriculum(persona)
    
    # Collect necessary values for DB save
    total_hours = curriculum.get("total_hours", 0)
    modules_count = len(curriculum.get("modules", []))
    teaching_methodology = curriculum.get("teaching_methodology", {})
    difficulty_level = teaching_methodology.get("exercise_difficulty", "Medium")  # fallback if missing
    
    # Call DB save method
    result = db.store_curriculum(
        user_id=user_id,
        persona_id=user_id,  # Replace with actual persona_id if applicable
        curriculum_json=curriculum,
        teaching_methodology=teaching_methodology,
        total_hours=total_hours,
        modules_count=modules_count,
        difficulty_level=difficulty_level,
    )
    
    print("Curriculum save success:", result.get("success", False))
    if not result.get("success", False):
        print("Error:", result.get("error"))

if __name__ == "__main__":
    test_save_curriculum()


#python -m backend.tests.test_save_curriculum 

#  $env:PYTHONPATH = "E:\skilmind-complete"
#  python backend\tests\test_save_curriculum.py
