from pathlib import Path
from typing import Union

from pydub import AudioSegment

def ensure_wav_16k_mono(input_path: Union[str, Path], output_path: Union[str, Path]) -> Path:
    """Convert audio to 16kHz mono WAV for best ASR performance.

    Whisper can usually handle many formats directly, but normalizing can help
    if you face issues with some recordings.
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    audio = AudioSegment.from_file(input_path)
    audio = audio.set_frame_rate(16000).set_channels(1)
    audio.export(output_path, format="wav")

    return output_path
