import os
import time
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for

from config import AUDIO_INPUT_DIR, TRANSCRIPTS_DIR, RESULTS_DIR
from stt.transcriber import WhisperTranscriber
from nlp.corruption_detector import CorruptionDetector
from nlp.keywords import SUSPICIOUS_KEYWORDS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024  # 200 MB max upload

# Lazy-loaded singletons
_transcriber = None
_detector = None

def get_transcriber():
    global _transcriber
    if _transcriber is None:
        _transcriber = WhisperTranscriber()
    return _transcriber

def get_detector():
    global _detector
    if _detector is None:
        _detector = CorruptionDetector(SUSPICIOUS_KEYWORDS)
    return _detector

# Ensure directories
AUDIO_INPUT_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if "audio" not in request.files:
        return redirect(url_for("index"))

    file = request.files["audio"]
    if file.filename == "":
        return redirect(url_for("index"))

    # Save uploaded file
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    safe_name = file.filename.replace(" ", "_")
    audio_path = AUDIO_INPUT_DIR / f"{timestamp}_{safe_name}"
    file.save(audio_path)

    # Process
    transcriber = get_transcriber()
    detector = get_detector()

    transcript_result = transcriber.transcribe_file(str(audio_path))
    transcript_text = transcript_result["text"]
    language = transcript_result.get("language", "unknown")

    # Save transcript
    transcript_file = TRANSCRIPTS_DIR / f"{audio_path.stem}_transcript.txt"
    transcript_file.write_text(transcript_text, encoding="utf-8")

    analysis = detector.analyze_transcript(transcript_text)

    # Simple highlighting of matched keywords
    highlighted_text = transcript_text
    for kw in analysis["matched_keywords"]:
        if not kw.strip():
            continue
        # naive case-insensitive highlighting
        highlighted_text = highlighted_text.replace(
            kw, f"[[{kw.upper()}]]"
        ).replace(
            kw.capitalize(), f"[[{kw.capitalize()}]]"
        )

    return render_template(
        "result.html",
        audio_file=str(audio_path.name),
        language=language,
        transcript=transcript_text,
        highlighted_transcript=highlighted_text,
        verdict=analysis["verdict"],
        score=f"{analysis['score']:.2f}",
        matched_keywords=analysis["matched_keywords"],
        explanation=analysis["explanation"],
    )

if __name__ == "__main__":
    # For development use only. In production, use a proper WSGI server.
    app.run(debug=True)
