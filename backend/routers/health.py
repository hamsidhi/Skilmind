# routers/health.py
# Simple health check endpoint for API status

from fastapi import APIRouter

router = APIRouter()

@router.get("/health", summary="Health check endpoint")
async def health_check():
    """
    Returns a simple status message to confirm that the API server is alive.
    """
    return {"status": "OK", "version": "1.0.0"}
