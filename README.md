# AI Bodycam – Corruption Detection Pipeline (Software Prototype)

This project is a **software-first prototype** of your AI-powered body camera for Indian traffic police.

It implements the full pipeline:

1. Take an **audio file** (from a bodycam / mic recording)
2. Convert **speech → text** using Whisper (multilingual: Hindi + English + Hinglish)
3. Run a simple **corruption detection engine** on the transcript
4. Produce:
   - A verdict: `NORMAL` / `SUSPICIOUS`
   - Highlight which words/phrases triggered the suspicion
5. (Optional) Use a **Flask web app** to upload audio and see results in the browser.

> Hardware (ESP32-CAM / Raspberry Pi etc.) is not included here — you can plug it in later to
> generate audio files and drop them into the `audio_inputs/` folder.

---

## 1. Folder Structure

```txt
ai_bodycam_project/
├── README.md
├── requirements.txt
├── config.py
├── main.py                 # CLI pipeline: audio → transcript → corruption verdict
├── stt/
│   ├── __init__.py
│   └── transcriber.py      # Whisper-based speech-to-text
├── nlp/
│   ├── __init__.py
│   ├── keywords.py         # Hindi + English suspicious phrases
│   └── corruption_detector.py
├── utils/
│   ├── __init__.py
│   └── audio_utils.py      # Audio conversion helpers (mp3 → wav, mono, 16kHz)
├── webapp/
│   ├── app.py              # Flask web app
│   └── templates/
│       ├── index.html
│       └── result.html
├── audio_inputs/           # Put your .wav/.mp3 recordings here
├── transcripts/            # Auto-generated text transcripts
└── results/                # AI verdict JSON + logs
```

---

## 2. Installation

1. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv venv
   source venv/bin/activate        # Linux/Mac
   venv\Scripts\activate         # Windows
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Install **FFmpeg** (required by Whisper):

   - **Windows**: Use `choco install ffmpeg` (Chocolatey) or download from ffmpeg.org
   - **Mac**: `brew install ffmpeg`
   - **Linux**: `sudo apt install ffmpeg`

---

## 3. Running the CLI Pipeline

1. Place your audio file (e.g. `conversation1.wav`) into `audio_inputs/`.

2. Run:

   ```bash
   python main.py --file audio_inputs/conversation1.wav
   ```

   or to process **all files** inside `audio_inputs/`:

   ```bash
   python main.py --batch
   ```

3. Output:
   - Transcript saved in `transcripts/`
   - Result JSON saved in `results/`
   - Verdict + key info printed in terminal.

---

## 4. Running the Web App

1. From inside `ai_bodycam_project/`, run:

   ```bash
   python webapp/app.py
   ```

2. Open the URL shown in the terminal (usually `http://127.0.0.1:5000`).

3. Upload an audio file and see:
   - Transcript
   - Suspicious phrases highlighted
   - Verdict: NORMAL / SUSPICIOUS

---

## 5. Speaker Separation (Person1 / Person2)

**True speaker diarization** (automatically splitting: `Officer:` vs `Driver:`) normally needs
advanced models (e.g. pyannote). To keep the project manageable for a 2nd-year semester:

- This prototype assumes a **single combined transcript**.
- If you want labels like:

  ```txt
  Officer: ...
  Driver: ...
  ```

  you can either:
  - Manually tag some conversations for your demo, or
  - Use a diarization API later and feed the labelled text into `corruption_detector.py`.

The detection logic in `corruption_detector.py` already supports **per-line analysis**, so if
each line starts with `Officer:` or `Driver:`, it will still work.

---

## 6. Next Steps / Future Scope

- Replace keyword-based detection with a **trained classifier** (Logistic Regression / BERT).
- Add real-time streaming (chunked audio → live transcription).
- Integrate with hardware: ESP32-CAM / Raspberry Pi to push recordings automatically.
- Add secure backend + dashboard for Police HQ / RTI audits.

---
