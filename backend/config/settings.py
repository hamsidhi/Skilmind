import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_KEY")

    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1:8b")
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    DEBUG = os.getenv("DEBUG", "False") == "True"
    DATA_DIR = os.getenv("DATA_DIR", "./data")
    UGC_CURRICULUM_FILE = os.getenv("UGC_CURRICULUM_FILE", "./data/ugc_curriculum.json")
    OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./output")
    CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")

settings = Settings()
