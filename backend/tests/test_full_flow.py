import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def test_full_flow():
    print("\n" + "="*60)
    print("SKILMIND FULL END-TO-END TEST")
    print("="*60)
    
    # STEP 1: Register User
    print("\n[STEP 1] Registering user...")
    user_data = {
        "name": "Test Student",
        "email": f"test_{int(time.time())}@example.com"
    }
    response = requests.post(f"{BASE_URL}/api/v1/users/register", json=user_data)
    print(f"Status: {response.status_code}")
    user_response = response.json()
    print(f"Response: {json.dumps(user_response, indent=2)}")

    if not user_response.get("success"):
        print("❌ User registration failed!")
        return

    user_id = user_response["user_id"]
    print(f"✅ User registered with ID: {user_id}")

    # STEP 2: Submit Onboarding Responses
    print("\n[STEP 2] Submitting onboarding responses...")
    onboarding_data = {
        "q1_learning_journey": (
            "I'm a final year engineering student. Placements are starting next month. "
            "I need to learn Python to ace the coding interviews at top companies like Amazon and Google. "
            "I'm anxious but excited about this opportunity."
        ),
        "q2_time_lifestyle": (
            "I can dedicate 5-6 hours every week. I study during evenings after college classes. "
            "I prefer hands-on learning with real coding examples."
        ),
        "q3_feelings_vision": (
            "I feel anxious about placement competition but excited about learning. "
            "My success vision is to get a placement offer from a top tech company with a good package within 2-3 months."
        ),
    }
    response = requests.post(f"{BASE_URL}/api/v1/users/{user_id}/onboarding", json=onboarding_data)
    print(f"Status: {response.status_code}")
    onboarding_response = response.json()
    print(f"Response: {json.dumps(onboarding_response, indent=2)}")
    
    if not onboarding_response.get("success"):
        print("❌ Onboarding submission failed!")
        return
    
    print("✅ Onboarding responses submitted")
    
    # STEP 3: Classify Persona
    print("\n[STEP 3] Classifying persona...")
    response = requests.post(f"{BASE_URL}/api/v1/personas/classify/{user_id}")
    print(f"Status: {response.status_code}")
    persona_response = response.json()
    print(f"Response: {json.dumps(persona_response, indent=2)}")

    if not persona_response.get("curriculum_id"):
        print("❌ Persona classification failed!")
        return
    
    persona = persona_response.get("persona_name") or persona_response.get("primary_persona")
    confidence = persona_response.get("confidence_score")
    print(f"✅ Persona classified: {persona} (confidence: {confidence}%)")
    
    # STEP 4: Generate Curriculum
    print("\n[STEP 4] Generating curriculum...")
    response = requests.post(f"{BASE_URL}/api/v1/curricula/generate/{user_id}")
    print(f"Status: {response.status_code}")
    curriculum_response = response.json()
    print(f"Response keys: {list(curriculum_response.keys())}")
    
    if curriculum_response.get("total_hours") == 0 or curriculum_response.get("modules") == 0:
        print("❌ Curriculum has zero/null values!")
        print(json.dumps(curriculum_response, indent=2))
        return
    
    curriculum_id = curriculum_response.get("curriculum_id")
    total_hours = curriculum_response.get("total_hours")
    modules_count = curriculum_response.get("modules")
    print(f"✅ Curriculum generated:")
    print(f"   - Curriculum ID: {curriculum_id}")
    print(f"   - Total Hours: {total_hours}")
    print(f"   - Modules: {modules_count}")
    
    # STEP 5: Retrieve Curriculum
    print("\n[STEP 5] Retrieving curriculum details...")
    if curriculum_id:
        response = requests.get(f"{BASE_URL}/api/v1/curricula/{curriculum_id}")
        print(f"Status: {response.status_code}")
        if response.status_code != 200:
            print("❌ Failed to retrieve curriculum details!")
            print(response.text)
            return

        retrieved = response.json()

        # 🔥 Look into curriculum_json if top-level keys are missing
        curriculum_json = retrieved.get("curriculum_json") or {}

        persona = retrieved.get("persona") or curriculum_json.get("persona")
        duration_weeks = retrieved.get("duration_weeks") or curriculum_json.get("duration_weeks")
        hours_per_week = retrieved.get("hours_per_week") or curriculum_json.get("hours_per_week")
        intensity = retrieved.get("intensity") or curriculum_json.get("intensity")

        print(f"✅ Curriculum retrieved successfully")
        print(f"   - Persona: {persona}")
        print(f"   - Duration: {duration_weeks} weeks")
        print(f"   - Hours/Week: {hours_per_week}")
        print(f"   - Intensity: {intensity}")
    
    print("\n" + "="*60)
    print("✅ FULL FLOW TEST COMPLETED SUCCESSFULLY!")
    print("="*60)


if __name__ == "__main__":
    test_full_flow()
