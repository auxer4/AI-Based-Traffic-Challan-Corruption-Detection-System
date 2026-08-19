import argparse
import json
import time
from pathlib import Path

from config import AUDIO_INPUT_DIR, TRANSCRIPTS_DIR, RESULTS_DIR
from stt.transcriber import WhisperTranscriber
from nlp.corruption_detector import CorruptionDetector
from nlp.keywords import SUSPICIOUS_KEYWORDS

def ensure_dirs():
    AUDIO_INPUT_DIR.mkdir(parents=True, exist_ok=True)
    TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

def process_file(audio_path: Path, transcriber: WhisperTranscriber, detector: CorruptionDetector):
    print(f"\n=== Processing: {audio_path.name} ===")
    start_time = time.time()

    # 1) Transcribe
    transcript_result = transcriber.transcribe_file(str(audio_path))
    transcript_text = transcript_result["text"]
    language = transcript_result.get("language", "unknown")

    # Save transcript
    transcript_file = TRANSCRIPTS_DIR / f"{audio_path.stem}_transcript.txt"
    transcript_file.write_text(transcript_text, encoding="utf-8")

    # 2) Run corruption detection
    analysis = detector.analyze_transcript(transcript_text)

    # 3) Save result JSON
    result_payload = {
        "audio_file": str(audio_path),
        "language": language,
        "transcript_file": str(transcript_file),
        "verdict": analysis["verdict"],
        "score": analysis["score"],
        "matched_keywords": analysis["matched_keywords"],
        "explanation": analysis["explanation"],
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    result_file = RESULTS_DIR / f"{audio_path.stem}_result.json"
    result_file.write_text(json.dumps(result_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    elapsed = time.time() - start_time

    # 4) Print concise summary
    print(f"Detected language: {language}")
    print(f"Transcript saved to: {transcript_file}")
    print(f"Verdict: {analysis['verdict']} (score={analysis['score']:.2f})")
    if analysis["matched_keywords"]:
        print(f"Suspicious phrases: {', '.join(analysis['matched_keywords'])}")
    print(f"Details saved to: {result_file}")
    print(f"Time taken: {elapsed:.1f} seconds")

def main():
    parser = argparse.ArgumentParser(description="AI Bodycam – Audio → Transcript → Corruption Detection")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", type=str, help="Path to a single audio file to process")
    group.add_argument("--batch", action="store_true", help="Process all audio files in audio_inputs/")

    args = parser.parse_args()
    ensure_dirs()

    # Init components
    transcriber = WhisperTranscriber()
    detector = CorruptionDetector(SUSPICIOUS_KEYWORDS)

    if args.file:
        audio_path = Path(args.file)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        process_file(audio_path, transcriber, detector)
    elif args.batch:
        audio_files = []
        for ext in ("*.wav", "*.mp3", "*.m4a", "*.flac", "*.ogg"):
            audio_files.extend(AUDIO_INPUT_DIR.glob(ext))

        if not audio_files:
            print(f"No audio files found in {AUDIO_INPUT_DIR}. Add some recordings first.")
            return

        for audio_path in audio_files:
            process_file(audio_path, transcriber, detector)

if __name__ == "__main__":
    main()
