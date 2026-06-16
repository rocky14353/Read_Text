# 📚 AI Reading Tutor

A free, open-source, fully local web application that helps children improve reading, pronunciation, and vocabulary in **English, Hindi (हिन्दी), Gujarati (ગુજરાતી), and Telugu (తెలుగు)**.

Everything runs on your own computer. No paid APIs, no cloud services, and most features work offline after the first model downloads.

---

## What it does

A child (or parent) provides reading content four ways: upload a picture of a book page, snap it with the webcam, type text, or paste text. The app extracts the text with OCR, detects the language, reads it aloud, explains any tapped word, and translates between all four languages. The child then reads the text into the microphone; Whisper speech recognition compares what was said to the text and highlights correct, wrong, skipped, and repeated words. Stars, XP, badges, streaks, and adaptive daily lessons keep children motivated, and parents get a dashboard with reading time, accuracy, and progress charts.

## Technology (all free and open source)

React 18 + TypeScript + Tailwind CSS frontend (Vite), Python FastAPI backend, SQLite database, Tesseract OCR, faster-whisper speech recognition, Argos Translate offline translation, browser/Piper text-to-speech, and JWT authentication with parent accounts and child profiles.

---

## Requirements (Windows)

This setup is tuned for a PC like yours: AMD Ryzen 5 1600, 8 GB RAM, Windows 11, no GPU required.

1. **Python 3.11** (3.10 and 3.12 also work; **3.13+ does NOT** — the AI libraries have no builds for it yet) — https://www.python.org/downloads/release/python-3119/ (tick **"Add Python to PATH"** during install; 3.11 coexists fine with a newer Python)
2. **Node.js LTS (18+)** — https://nodejs.org/
3. **Tesseract OCR** — https://github.com/UB-Mannheim/tesseract/wiki — during install, expand **"Additional language data"** and tick **Hindi**, **Gujarati**, and **Telugu**
4. **ffmpeg** — open a terminal and run `winget install Gyan.FFmpeg` (needed to convert microphone recordings for Whisper)
5. Optional: **eSpeak NG** (https://github.com/espeak-ng/espeak-ng/releases) enables phoneme-level pronunciation comparison; without it the app still scores reading using word matching.

Roughly 4 GB of free disk space is needed for dependencies and AI models.

## Install and run

Open the `ai-reading-tutor` folder and double-click:

1. **`setup-windows.bat`** — one time only. Creates the Python environment, installs all dependencies, generates a `.env` with a fresh secret key, and checks Tesseract/ffmpeg. Takes 5–15 minutes.
2. **`start.bat`** — every time you want to use the app. Opens the backend and frontend in two terminal windows and launches http://localhost:3000 in your browser.

On the very first run the backend downloads the Whisper `base` model (~75 MB). The first translation between a language pair downloads its Argos model (~100 MB per pair) — after that, translation works offline.

First use: create a parent account, add a child profile (name, age, language, avatar), then tap **Read** to provide text and start practicing.

## Manual start (if you prefer terminals)

```bat
:: Backend
cd backend
venv\Scripts\activate
uvicorn app.main:app --host 127.0.0.1 --port 8000

:: Frontend (second terminal)
cd frontend
npm run dev
```

API docs are at http://localhost:8000/docs while DEBUG=true.

## Running tests

```bat
:: Backend
cd backend
venv\Scripts\activate
pytest

:: Frontend
cd frontend
npm test
```

---

## Tuning for 8 GB RAM

The default configuration already uses the lightest options: SQLite instead of PostgreSQL, Whisper `base` with int8 quantization, and Tesseract instead of EasyOCR (which would pull in PyTorch). In `.env` you can adjust `WHISPER_MODEL_SIZE`: `tiny` is fastest and lightest (good for short sentences), `base` is the recommended balance, and `small` is more accurate but needs ~2 GB extra RAM — only use it if you close other programs. Keep only the backend, frontend, and one browser tab open during reading practice for the fastest Whisper results.

## Docker (optional, alternative to native setup)

A full `docker-compose.yml` is included if you later want containerized deployment, but on an 8 GB machine the native setup above is recommended because Docker Desktop itself consumes 2–3 GB of RAM.

```bash
copy .env.example .env   # then edit SECRET_KEY
docker compose up --build
```

## Troubleshooting

"Could not read the image" usually means Tesseract is missing or lacks language data — re-run its installer and tick Hindi/Gujarati/Telugu, then check `TESSERACT_CMD` in `.env` points to `tesseract.exe`. If reading practice fails after recording, ffmpeg is probably missing (`winget install Gyan.FFmpeg`, then reopen the terminal). If translation fails the first time, wait — the language model is downloading; check the backend window. If the microphone or camera is blocked, click the lock icon in the browser address bar and allow access (localhost works without HTTPS). If port 3000 or 8000 is busy, close the conflicting program or change the port in `frontend/vite.config.ts` / the uvicorn command. Read-aloud uses your browser's built-in voices on Windows; Microsoft Edge has the best free Hindi/Telugu/Gujarati voices, so use Edge if a language sounds wrong in another browser.

## Project structure

```
ai-reading-tutor/
├── setup-windows.bat        # one-time setup
├── start.bat                # start the app
├── docker-compose.yml       # optional containerized run
├── backend/                 # FastAPI app
│   ├── app/
│   │   ├── main.py          # app entry, middleware, routers
│   │   ├── config.py        # settings from .env
│   │   ├── core/            # security, rate limiting, dependencies
│   │   ├── models/          # SQLAlchemy database models
│   │   ├── routers/         # API endpoints (auth, ocr, practice, ...)
│   │   ├── schemas/         # request/response validation
│   │   ├── services/        # OCR, Whisper, TTS, translation, gamification
│   │   └── utils/           # file validation, text cleaning, logging
│   ├── data/                # word lists + stories (en/hi/gu/te)
│   ├── tests/               # pytest suites
│   ├── requirements.txt     # full deps (Docker/Linux)
│   └── requirements-windows.txt  # slim deps tuned for 8 GB RAM
└── frontend/                # React + TypeScript app
    └── src/
        ├── pages/           # login, child select, home, read, practice,
        │                    # lessons, vocabulary, rewards, dashboard
        ├── components/      # layout, word tokens, celebrations, guards
        ├── api/             # typed API client modules
        ├── hooks/           # useTTS (speech), useRecorder (microphone)
        ├── stores/          # Zustand global state
        └── i18n.ts          # UI translations for all 4 languages
```

## Privacy

All data — accounts, recordings, progress — stays in the SQLite database and folders on your computer. Nothing is sent to any external service except the one-time open-source model downloads.
