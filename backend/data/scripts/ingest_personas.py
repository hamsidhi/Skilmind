import sys
sys.path.insert(0, ".")

import json
from backend.rag.chroma_manager import chroma_manager

def ingest_personas():
    import os
    base_dir = os.path.dirname(os.path.abspath(__file__))  # gets backend/data/scripts path
    json_path = os.path.join(base_dir, "..", "..", "data", "personas.json")
    json_path = os.path.abspath(json_path)

    with open(json_path, "r", encoding="utf-8") as f:

        data = json.load(f)

    personas_list = data["personas"]
    print(f"Loading {len(personas_list)} personas into ChromaDB...")

    for persona in personas_list:
        text = f"""
Persona: {persona['name']}
Description: {persona['description']}
Characteristics: {persona['characteristics']}
Learning Pace: {persona['learning_pace']}
Hours Per Week: {persona['hours_per_week']}
Intensity: {persona['intensity']}
Teaching Tone: {persona['teaching_tone']}
"""
        metadata = {
            "persona_id": persona["id"],
            "persona_name": persona["name"],
            "intensity": persona["intensity"],
            "hours_per_week": persona["hours_per_week"]
        }

        chroma_manager.add_document_to_collection(
            collection_name="personas",
            document_id=persona["id"],
            text=text,
            metadata=metadata
        )

    print(f"✅ Successfully ingested {len(personas_list)} personas!")

if __name__ == "__main__":
    ingest_personas()
