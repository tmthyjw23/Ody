# Requirements and Setup

This project is currently in **Phase 1B: Realtime STT Foundation**.

## Runtime

- Python 3.11+
- Node.js 20+
- npm 10+
- Browser with `MediaRecorder` support (Chrome/Edge recommended)

## Current Dependencies

### Backend (`backend/requirements.txt`)

- `fastapi`
- `uvicorn[standard]`
- `httpx`
- `python-dotenv`
- `faster-whisper`

### Frontend (`Frontend/package.json`)

- `next`
- `react`, `react-dom`
- `tailwindcss`
- `framer-motion`

## Environment Variables

Copy `.env.example` to `.env` and update values as needed.

Important keys:

- `JARVIS_LLM_PROVIDER`: `mock`, `groq`, or `openrouter`
- `GROQ_API_KEY`: required when provider is `groq`
- `OPENROUTER_API_KEY`: required when provider is `openrouter`
- `NEXT_PUBLIC_WS_URL`: websocket endpoint (frontend has localhost fallback)

## Install

### Backend

```powershell
cd d:\Ody\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Frontend

```powershell
cd d:\Ody\Frontend
npm install
```

## Run

### Start backend

```powershell
cd d:\Ody
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Verify env is loaded:

```powershell
cd d:\Ody
python -c "from backend.config import settings; print(settings.llm_provider, len(settings.groq_api_key), len(settings.openrouter_api_key))"
```

### Start frontend

```powershell
cd d:\Ody\Frontend
npm run dev
```

Open `http://localhost:3000`.

## Current Realtime Features

- WebSocket connection to backend (`/ws/realtime`)
- Text utterance loop with LLM streaming (`user_utterance`)
- Microphone audio transport using `MediaRecorder` (`audio/webm`)
- Realtime audio chunk upload (`audio_chunk`)
- Backend in-memory audio buffering foundation
- Partial speech-to-text updates while microphone is active
- Final speech-to-text when microphone stops
- Auto-send final transcript to LLM after mic stop
- Realtime audio transport stats (`audio_chunk_received`, `audio_stream_stopped`)

## Current Limitations

- Wakeword runtime loop is not implemented yet.
- TTS playback from microphone pipeline is not implemented yet.
- STT quality depends on microphone quality, environment noise, and chosen model size.

## STT Configuration (Phase 1B)

Add or verify these in `d:\Ody\.env`:

```env
JARVIS_STT_ENABLED=true
JARVIS_STT_MODEL_SIZE=tiny
JARVIS_STT_LANGUAGE=id
JARVIS_STT_DEVICE=cpu
JARVIS_STT_COMPUTE_TYPE=int8
JARVIS_STT_PARTIAL_EVERY_CHUNKS=6
JARVIS_STT_MIN_CHUNKS_FOR_PARTIAL=4
```

Recommended beginner defaults:

- `JARVIS_STT_MODEL_SIZE=tiny` (fastest startup)
- `JARVIS_STT_LANGUAGE=id` for Bahasa Indonesia
- `JARVIS_STT_DEVICE=cpu`
- `JARVIS_STT_COMPUTE_TYPE=int8`

## Laptop Requirements for STT

- CPU: modern 4-core or better recommended
- RAM: minimum 8 GB, recommended 16 GB
- Disk: at least 3 GB free (dependencies + model cache)
- Internet: required first time to download Whisper model
- Browser: Chrome/Edge with microphone permission enabled

Model files are cached after first run, so next startups are faster.

## Notes for Next Iterations

- Add VAD speech segmentation.
- Add wakeword runtime loop and activation flow.
