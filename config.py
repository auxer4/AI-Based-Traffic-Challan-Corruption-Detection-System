import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).resolve().parent

AUDIO_INPUT_DIR = BASE_DIR / "audio_inputs"
TRANSCRIPTS_DIR = BASE_DIR / "transcripts"
RESULTS_DIR = BASE_DIR / "results"

# Whisper model size: tiny, base, small, medium, large
WHISPER_MODEL_SIZE = "small"

# Minimum probability threshold to mark conversation as suspicious
SUSPICION_THRESHOLD = 0.4  # 0 to 1 (currently used for scoring heuristic)
