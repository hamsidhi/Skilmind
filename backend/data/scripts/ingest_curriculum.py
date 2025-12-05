import sys
import os
sys.path.insert(0, ".")

import json
from backend.rag.chroma_manager import chroma_manager

def ingest_curriculum():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.abspath(os.path.join(base_dir, "..", "..", "data", "ugc_curriculum.json"))

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    modules = data.get("modules", [])
    print(f"Loading {len(modules)} curriculum modules into ChromaDB...")

    for module in modules:
        duration_hours = module.get("duration_hours")
        if duration_hours is None:
            duration_hours = 0  # avoid None in metadata

        objectives = " ".join(module.get("learning_objectives", []))
        subsections_text = " ".join([
            f"{sub['title']}: {', '.join(sub.get('key_concepts', []))}"
            for sub in module.get("subsections", [])
        ])

        text = f"""
Module {module['module_number']}: {module['title']}
Duration: {duration_hours} hours
Learning Objectives: {objectives}
Content: {subsections_text}
"""

        metadata = {
            "module_number": module["module_number"],
            "module_title": module["title"],
            "duration_hours": duration_hours
        }

        chroma_manager.add_document_to_collection(
            collection_name="curriculum",
            document_id=f"module_{module['module_number']}",
            text=text,
            metadata=metadata
        )

    print(f"✅ Successfully ingested {len(modules)} curriculum modules!")

if __name__ == "__main__":
    ingest_curriculum()
