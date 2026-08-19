from typing import Dict, Any
import whisper

from config import WHISPER_MODEL_SIZE

class WhisperTranscriber:
    """Wrapper around OpenAI Whisper for speech-to-text.

    - Supports Hindi, English, Hinglish and other Indian language accents.
    - Returns transcript text and detected language.
    """

    def __init__(self, model_size: str = None):
        size = model_size or WHISPER_MODEL_SIZE
        print(f"[Whisper] Loading model: {size} (this may take some time the first run)...")
        self.model = whisper.load_model(size)
        print("[Whisper] Model loaded.")

    def transcribe_file(self, audio_path: str) -> Dict[str, Any]:
        """Transcribe a single audio file.

        Args:
            audio_path: Path to audio file (.wav, .mp3, .m4a, etc.)

        Returns:
            dict: { 'text': str, 'language': str, 'segments': [...] }
        """
        print(f"[Whisper] Transcribing: {audio_path}")
        result = self.model.transcribe(audio_path)
        return result
