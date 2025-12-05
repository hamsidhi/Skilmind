from backend.database_connection import db

user_id = "786cab43-dc4c-40af-8b8b-4f20f92f7ab6"  # Replace with your User ID

result = db.save_onboarding_responses(
    user_id,
    "I am a final year engineering student eager to secure a top placement.",
    "I can dedicate 5-6 hours per week.",
    "Excited but anxious about interview prep."
)

print(result)
