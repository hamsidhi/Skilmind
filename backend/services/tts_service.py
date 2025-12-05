import os
from gtts import gTTS
import uuid
import logging

logger = logging.getLogger(__name__)

# Update to your specific folder
AUDIO_OUTPUT_DIR = "backend/output/audio_scripts"
os.makedirs(AUDIO_OUTPUT_DIR, exist_ok=True)

class TTSService:
    def generate_audio(self, text: str, filename_prefix: str = "module") -> str:
        """
        Generates MP3 audio from text.
        Returns the absolute file path (or relative if preferred).
        """
        try:
            if not text:
                return ""

            # Unique filename: module_1_uuid.mp3
            unique_id = str(uuid.uuid4())[:8]
            filename = f"{filename_prefix}_{unique_id}.mp3"
            file_path = os.path.join(AUDIO_OUTPUT_DIR, filename)

            logger.info(f"Generating TTS audio at: {file_path}")

            # Generate
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(file_path)

            return filename  # Return just filename to store in DB

        except Exception as e:
            logger.error(f"TTS Generation Error: {e}")
            return ""

tts_service = TTSService()
