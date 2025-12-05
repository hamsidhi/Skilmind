# app.py
# Main FastAPI application for SKILMIND AI

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import routers (we'll create these next)
from backend.routers import users, personas, curricula, tts, health
from backend.routers import debug  
from backend.routers import tts

app = FastAPI(
    title="SKILMIND AI Backend",
    description="API for SKILMIND learner persona classification and curriculum generation",
    version="1.0.0"
)

# Allow CORS (Cross-Origin Resource Sharing) for frontend apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this for security - allow your frontend domains only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register individual routers under /api/v1 prefix
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(personas.router, prefix="/api/v1/personas", tags=["Personas"])
app.include_router(curricula.router, prefix="/api/v1/curricula", tags=["Curricula"])
app.include_router(tts.router, prefix="/api/v1/tts", tags=["Text To Speech"])
app.include_router(health.router, tags=["Health"])
app.include_router(debug.router, prefix="/api/v1/debug", tags=["Debug"])
app.include_router(tts.router, prefix="/api/v1/tts", tags=["Text To Speech"])

# Root endpoint for quick status check
@app.get("/")
async def root():
    return {"message": "Welcome to SKILMIND AI API. Use /docs for API documentation."}
