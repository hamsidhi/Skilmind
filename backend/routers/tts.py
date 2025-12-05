from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.tts_service import tts_service
from fastapi.responses import FileResponse
import os

router = APIRouter()

# THIS IS THE REQUEST MODEL
class TTSRequest(BaseModel):
    text: str
    module_id: str

@router.post("/generate", summary="Generate audio for text")
async def generate_tts(request: TTSRequest):
    """
    Generates audio for the provided text.
    Returns a URL to play the audio.
    """
    if not request.text:
        raise HTTPException(status_code=400, detail="Text is required")
        
    # Generate the file using our service
    filename = tts_service.generate_audio(request.text, filename_prefix=request.module_id)
    
    if not filename:
        raise HTTPException(status_code=500, detail="Failed to generate audio")
        
    # Return the full URL to access the file
    return {"audio_url": f"/api/v1/tts/files/{filename}"}

@router.get("/files/{filename}", summary="Stream audio file")
async def get_audio_file(filename: str):
    """
    Serves the actual MP3 file from the disk.
    """
    # Construct full path to the file
    # Must match AUDIO_OUTPUT_DIR in tts_service.py
    file_path = os.path.join("backend/output/audio_scripts", filename)
    
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/mpeg")
    
    raise HTTPException(status_code=404, detail="Audio file not found")
