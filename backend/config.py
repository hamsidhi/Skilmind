# ============================================================================
# CONFIG.PY - Configuration & Environment Variables
# ============================================================================
# This file manages all configuration settings for the SKILMIND application.
# It reads from .env file and provides centralized access to all config values.
# ============================================================================

import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables from .env file
load_dotenv()

class Settings:
    """
    SETTINGS CLASS - Centralized configuration management
    
    This class holds all configuration variables needed for the application.
    All sensitive data (API keys, database URLs) should be in .env file.
    """
    
    # ========================================================================
    # APPLICATION CONFIGURATION
    # ========================================================================
    
    # Application name and version
    APP_NAME: str = "SKILMIND AI"
    APP_VERSION: str = "1.0.0"
    
    # Environment (development, production, testing)
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # API Configuration
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    # ========================================================================
    # DATABASE CONFIGURATION (SUPABASE)
    # ========================================================================
    
    # Supabase connection details
    # Get these from your Supabase project settings
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    
    # PostgreSQL connection string (if using direct connection)
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/skilmind"
    )
    
    # ========================================================================
    # VECTOR DATABASE CONFIGURATION (CHROMADB)
    # ========================================================================
    
    # ChromaDB storage path (where vector embeddings are saved)
    CHROMA_DB_PATH: str = os.getenv("CHROMA_DB_PATH", "./chroma_db")
    
    # ChromaDB collection names
    PERSONAS_COLLECTION: str = "personas"
    CURRICULUM_COLLECTION: str = "curriculum"
    BOOKS_COLLECTION: str = "books"
    
    # ========================================================================
    # LLM CONFIGURATION (OLLAMA)
    # ========================================================================
    
    # Ollama server configuration
    # Make sure Ollama is running on localhost:11434
    OLLAMA_HOST: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    
    # Model name to use for LLM operations
    # Must be available in Ollama (run: ollama pull llama3.1:8b)
    LLM_MODEL: str = os.getenv("LLM_MODEL", "llama3.1:8b")
    
    # LLM generation parameters
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    LLM_TOP_P: float = float(os.getenv("LLM_TOP_P", "0.9"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "2000"))
    
    # ========================================================================
    # EMBEDDINGS CONFIGURATION
    # ========================================================================
    
    # Model used to convert text to embeddings
    # SentenceTransformer model name
    EMBEDDING_MODEL: str = os.getenv(
        "EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    )
    
    # Embedding dimension size (depends on model)
    # all-MiniLM-L6-v2 produces 384-dimensional embeddings
    EMBEDDING_DIMENSION: int = 384
    
    # ========================================================================
    # TTS CONFIGURATION (TEXT-TO-SPEECH)
    # ========================================================================
    
    # TTS provider: "gtts" (Google TTS) or "pyttsx3" (Offline)
    TTS_PROVIDER: str = os.getenv("TTS_PROVIDER", "gtts")
    
    # Audio output settings
    AUDIO_OUTPUT_DIR: str = os.getenv("AUDIO_OUTPUT_DIR", "./output/audio_scripts")
    AUDIO_SAMPLE_RATE: int = 22050
    AUDIO_LANGUAGE: str = "en"
    
    # ========================================================================
    # FILE & STORAGE CONFIGURATION
    # ========================================================================
    
    # Data directories
    DATA_DIR: str = os.getenv("DATA_DIR", "./data")
    BOOKS_DIR: str = os.path.join(DATA_DIR, "books")
    PERSONAS_FILE: str = os.path.join(DATA_DIR, "personas.json")
    UGC_CURRICULUM_FILE: str = os.path.join(DATA_DIR, "ugc_curriculum.json")
    
    # Output directories
    OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "./output")
    CURRICULA_DIR: str = os.path.join(OUTPUT_DIR, "curricula")
    LOGS_DIR: str = os.path.join(OUTPUT_DIR, "logs")
    
    # ========================================================================
    # SECURITY CONFIGURATION
    # ========================================================================
    
    # API Key for securing endpoints
    API_KEY: str = os.getenv("API_KEY", "your-secret-api-key-here")
    
    # JWT Configuration (if implementing JWT authentication)
    JWT_SECRET: str = os.getenv("JWT_SECRET", "your-jwt-secret-here")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    
    # CORS Configuration (for frontend requests)
    CORS_ORIGINS: list = [
        "http://localhost:3000",  # Local React frontend
        "http://localhost:8080",  # Local Vue frontend
        "https://yourdomain.com", # Production frontend
    ]
    
    # ========================================================================
    # LOGGING CONFIGURATION
    # ========================================================================
    
    # Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Log format
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # ========================================================================
    # PAGINATION & LIMITS
    # ========================================================================
    
    # Maximum number of results per API request
    MAX_RESULTS_PER_PAGE: int = 100
    
    # Default page size
    DEFAULT_PAGE_SIZE: int = 20
    
    # Maximum file upload size (in MB)
    MAX_UPLOAD_SIZE_MB: int = 100
    
    # ========================================================================
    # CURRICULUM GENERATION CONFIGURATION
    # ========================================================================
    
    # Number of book chunks to retrieve for curriculum enrichment
    TOP_K_BOOK_CHUNKS: int = 5
    
    # Similarity threshold for retrieving relevant content
    SIMILARITY_THRESHOLD: float = 0.7
    
    # Maximum curriculum length in characters
    MAX_CURRICULUM_LENGTH: int = 100000
    
    # ========================================================================
    # RAG CONFIGURATION
    # ========================================================================
    
    # Number of similar personas to retrieve
    TOP_K_PERSONAS: int = 3
    
    # Number of similar curriculum modules to retrieve
    TOP_K_CURRICULUM_MODULES: int = 5
    
    # Number of similar book chunks to retrieve
    TOP_K_BOOK_CHUNKS: int = 5


# ============================================================================
# CREATE SETTINGS INSTANCE
# ============================================================================

# Create a global settings instance that can be imported throughout the app
settings = Settings()


# ============================================================================
# EXAMPLE .ENV FILE CONTENT (for reference)
# ============================================================================

"""
# Create a .env file in your project root with these values:

# Application
ENVIRONMENT=development
DEBUG=True

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-api-key

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/skilmind

# Ollama
OLLAMA_HOST=http://localhost:11434
LLM_MODEL=llama3.1:8b
LLM_TEMPERATURE=0.7

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# TTS
TTS_PROVIDER=gtts
AUDIO_OUTPUT_DIR=./output/audio_scripts

# Logging
LOG_LEVEL=INFO

# Directories
DATA_DIR=./data
OUTPUT_DIR=./output

# Security
API_KEY=your-secret-api-key
JWT_SECRET=your-jwt-secret
"""