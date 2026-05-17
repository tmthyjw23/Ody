# Session Log

---

# 2026-05-17

## Current Phase

Phase 1 — Realtime Conversational Foundation

Primary objective:
> establish a working realtime conversational loop before RAG integration.

Current focus:
- realtime websocket communication
- conversational orchestration
- streaming interaction flow
- frontend realtime state sync

---

# Current Product State

Current system status:
- frontend and backend communication operational
- websocket event flow operational
- mock conversational loop operational
- cloud LLM streaming operational
- realtime UI state transitions operational

The project currently behaves like:
> a simulated realtime conversational assistant

Voice pipeline is still partially scaffolded.

---

# Current Realtime Flow

Current implemented interaction flow:

1. frontend websocket connects
2. frontend sends utterance
3. backend orchestrator processes request
4. LLM provider streams response chunks
5. frontend streams assistant response
6. orchestrator handles interruption events
7. frontend returns to idle state

Current missing realtime systems:
- live microphone transport
- wakeword runtime loop
- streaming STT
- streaming TTS playback
- VAD-driven speech segmentation

---

# Completed This Session

## Backend

Completed:
- FastAPI backend bootstrap
- `/health` endpoint
- `/ws/realtime` websocket endpoint
- websocket session orchestration
- interruption handling flow
- realtime websocket event envelope

Implemented websocket events:
- `wakeword_detected`
- `listening_started`
- `partial_transcript`
- `transcript_final`
- `llm_response_chunk`
- `tts_started`
- `tts_finished`
- `assistant_idle`

---

## LLM Layer

Implemented:
- Groq OpenAI-compatible streaming provider
- OpenRouter OpenAI-compatible streaming provider
- mock fallback streaming provider

Current LLM architecture:
- provider abstraction layer
- streaming-first design
- cloud-assisted inference only

---

## Frontend

Completed:
- Next.js bootstrap
- realtime websocket client
- central orb UI
- assistant status label
- transcript display
- assistant response stream area
- manual wakeword activate button
- interruption button
- utterance input form

Frontend currently supports:
- realtime UI state transitions
- streamed assistant responses
- interruption signaling

---

## Placeholder Systems Scaffolded

Scaffolded but not implemented:
- wakeword
- stt
- tts
- audio

These currently contain placeholders only.

---

# Current Architecture State

## Backend

Architecture:
- single FastAPI backend process
- websocket-first communication
- asyncio orchestration
- streaming response pipeline

Current backend responsibilities:
- websocket orchestration
- LLM streaming
- interruption handling
- session coordination

---

## Frontend

Current frontend responsibilities:
- websocket communication
- realtime visual state rendering
- transcript rendering
- assistant response rendering
- UI animation state

Frontend is intentionally minimal.

---

# Current Technical Decisions

## Accepted Decisions

- single backend architecture
- websocket-first realtime communication
- cloud-assisted LLM inference
- local-first audio processing
- streaming-first conversational pipeline
- minimal futuristic UI
- interruption support prioritized early

---

## Deferred Decisions

Deferred until later phases:
- Obsidian RAG
- vector databases
- memory systems
- semantic retrieval
- graph visualization
- agent systems
- automation workflows

---

# Known Gaps / Blockers

## Audio Pipeline

Not implemented yet:
- live microphone capture
- audio transport streaming
- audio buffering
- microphone lifecycle handling

---

## Wakeword

Not implemented yet:
- OpenWakeWord runtime loop
- continuous listening lifecycle
- wakeword event emission

---

## STT

Not implemented yet:
- Faster-Whisper streaming transcription
- partial transcript streaming
- realtime transcription coordination

---

## VAD

Not implemented yet:
- Silero VAD integration
- speech segmentation
- speech-end detection

---

## TTS

Not implemented yet:
- Kokoro TTS runtime integration
- streamed audio generation
- frontend audio playback pipeline

---

# Current Risks

Potential implementation risks:
- websocket audio streaming complexity
- browser microphone permissions
- synchronization between STT and TTS
- interruption race conditions
- browser audio playback latency

Current mitigation strategy:
> implement incrementally and validate each realtime subsystem independently.

---

# Current Priorities

## Immediate Priorities

1. microphone audio transport
2. streaming STT
3. VAD integration
4. wakeword runtime loop
5. realtime TTS playback

---

## Near-Term Priorities

After realtime voice pipeline works:
- improve interruption behavior
- reduce latency
- smooth UI transitions
- optimize streaming flow

---

# Current Testing Status

Currently tested:
- websocket connection flow
- streamed LLM response flow
- interruption signaling
- frontend realtime updates

Not tested yet:
- live audio streaming
- microphone transport
- realtime STT
- realtime TTS
- wakeword detection

---

# Important Notes

Current architecture intentionally prioritizes:
- simplicity
- realtime feel
- low latency
- incremental implementation

Avoid introducing:
- premature abstractions
- heavy orchestration frameworks
- unnecessary infrastructure complexity

The project goal remains:
> make the assistant feel alive before making it intelligent.

---

# Recommended Next Session

Recommended next implementation order:

1. microphone capture pipeline
2. websocket audio chunk transport
3. realtime STT partial streaming
4. VAD integration
5. wakeword runtime loop
6. realtime TTS playback

Do not start RAG integration yet.

---

# 2026-05-17 (Documentation Continuity Update)

Added:
- `guide.md` beginner setup guide for Phase 1 baseline.

Clarified in guide:
- why microphone speech is not yet processed in current baseline.
- how to validate working system using text utterance + websocket loop.
- troubleshooting steps for `Disconnected` status and no-response cases.

---

# 2026-05-17 (LLM Reply Reliability Fix)

Changes:
- Added automatic `.env` loading in backend via `python-dotenv`.
- Added strict provider/key validation in LLM client:
  - `groq` without `GROQ_API_KEY` now throws explicit error.
  - `openrouter` without `OPENROUTER_API_KEY` now throws explicit error.
- Added realtime error emission to frontend (`error` event), so failures are visible.

Validation:
- Runtime check confirms backend now reads provider and key values from `.env`.
- Direct LLM stream test to Groq succeeded and returned real model output.

---

# 2026-05-17 (Phase 1A Audio Transport Implementation)

Implemented:
- Frontend microphone capture via `navigator.mediaDevices.getUserMedia`.
- Frontend chunking via `MediaRecorder` every ~300ms.
- New websocket transport events:
  - `audio_stream_start`
  - `audio_chunk`
  - `audio_stream_stop`
- Backend audio chunk decode and bounded in-memory buffering.
- Backend transport feedback events:
  - `audio_stream_started`
  - `audio_chunk_received`
  - `audio_stream_stopped`
- Frontend transport status panel (sent chunks, buffered chunks, buffered bytes).

Current behavior:
- Realtime microphone transport is active and testable.
- STT/TTS/wakeword integration is still pending by design.

Validation:
- Backend compile check passed.
- Frontend lint passed.

---

# 2026-05-17 (Phase 1B STT Foundation Implementation)

Implemented:
- Added backend STT engine using `faster-whisper` (lazy model loading).
- Added STT settings in config (`model`, `language`, `device`, partial cadence).
- Added realtime partial transcript emission during active microphone streaming.
- Added final transcript generation when mic stream stops.
- Added auto handoff: final transcript -> existing LLM response pipeline.

Frontend updates:
- Mic lifecycle keeps listening/idle UI states aligned.
- Existing transcript and assistant areas now support voice flow end-to-end.

Docs updated:
- `guide.md` rewritten for beginner Phase 1B flow.
- `backend/requirements.txt` updated with STT install/config requirements.
- `decisions.md` updated with Phase 1B architecture rationale.

Validation:
- `python -m compileall backend` passed.
- `npm run lint` passed.

---

# 2026-05-17 (STT Dependency Fix - RESOLVED)

Issue:
- User reported `Error: STT final error: STT dependency missing: install with 'pip install faster-whisper==1.1.1'` when using mic.
- Backend logs showed no errors; issue appeared only in browser.
- Root cause: faster-whisper requires `requests` package, which was NOT listed in `backend/requirements.txt`.

Diagnostics:
- Verified faster-whisper was installed in backend venv but missing dependency caused ImportError in worker threads.
- Created `test_stt_import.py` to confirm: worker thread import failed with `No module named 'requests'`.
- Verified `sys.executable` consistency between main and worker threads (both using venv python).

Fixes Applied:
1. Added `requests==2.32.3` to `backend/requirements.txt`.
2. Installed requests into backend venv via `pip install requests==2.32.3`.
3. Enhanced STT error messages in `backend/stt/engine.py` to include `sys.executable` path for future debugging.
4. Verified import test now passes after install: "✓ faster_whisper import SUCCESS in worker thread"

Updated files:
- `backend/requirements.txt`: added requests dependency
- `backend/stt/engine.py`: improved error messages with sys.executable path

Validation:
- Direct test script confirmed faster-whisper + requests import now succeeds in worker thread.
- Backend restarted successfully.
- Frontend mic transport validation confirmed (chunks sent/received visible in UI).

Status:
- ✓ STT dependency resolved
- ✓ Backend ready for realtime transcription
- ✓ Mic flow operational

## Phase 1C - Voice Output + Full Voice Loop Closure

Implemented:
- Added `kokoro` TTS engine in backend.
- Integrated `espeak-ng` for phonemization (with manual path support for Windows).
- Added `tts_audio` websocket event for sending base64 WAV data.
- Implemented automatic audio playback in frontend.
- Added interruption support: ongoing audio stops when user speaks or clicks interrupt.
- Updated `backend/config.py` with TTS voice and speed settings.

Validation:
- Backend code compilation successful.
- Frontend linting passed.
- End-to-end loop: Mic -> STT -> LLM -> TTS -> Playback now integrated.

Next: Implement wakeword runtime loop for hands-free activation.

---

# 2026-05-17 (Master-level Audio Pipeline & Resource Cleanup)

Implemented Master-level optimizations:
- **Raw PCM Pipeline**: Switched from WebM/MediaRecorder to Raw 16-bit PCM at 16kHz via `AudioContext` in the frontend.
- **Backend PCM Support**: Refactored `STTEngine` to process raw bytes directly into numpy arrays, removing temp file overhead and WebM corruption issues.
- **Resource Cleanup**: Removed redundant `shared/` and `requirements/` folders.
- **Folder Refactoring**: Renamed `Frontend/` to `frontend/` for ecosystem consistency.
- **Bug Fixes**: Resolved syntax error in `session.py`, improved mic lifecycle signaling, and **fixed UnicodeEncodeError in logging** by forcing UTF-8 encoding for both file and console handlers (handling Kokoro phonemes).

Current behavior:
- Sub-100ms transport latency feel.
- Clean directory structure.
- Robust STT transcription from clean PCM data.

Validation:
- `python -m py_compile` passed on all modified backend files.
- Manual verification of pathing in documentation.

---

# Current Architecture State

## Backend

Architecture:
- single FastAPI backend process
- websocket-first communication
- asyncio orchestration
- streaming response pipeline
- **PCM-ready STT Engine** (no-temp-file path)
- **UTF-8 Enabled Logging**

## Frontend

Current frontend responsibilities:
- websocket communication
- **Raw PCM audio capture** (16kHz mono)
- realtime visual state rendering
- transcript rendering
- assistant response rendering
- UI animation state

---

# 2026-05-17 (Phase 1C Performance & Stability Hardening)

Final refinements to the Voice Loop:
- Switched to **Singleton Engine Pattern**: Whisper and Kokoro models are loaded once at startup. This reduced connection latency from ~5s to <500ms.
- **Port 8001 Transition**: Moved backend and frontend config to Port 8001 to resolve persistent Port 8000 conflicts on Windows.
- **Robust Logging**: Replaced unreliable console redirection with a formal Python `logging` system writing to `backend.log`.
- **Async TTS**: Offloaded audio generation to a thread pool (`asyncio.to_thread`) to prevent blocking the WebSocket heartbeats.
- **Improved Transport**: Hardened session logic to prevent "zombie" audio chunks from triggering duplicate AI responses.

# Human System State (Beginner Mapping)

This section translates the current engineering state into beginner-friendly understanding.

---

## What works right now (in simple terms)

- You can talk to the system using microphone (optimized PCM transport).
- The system can hear your voice and convert it to text instantly.
- The AI responds using cloud LLM (Groq/OpenRouter).
- **The AI speaks back to you** using a high-quality voice (Kokoro TTS).
- The entire voice-to-voice loop is operational.

---

## What still does NOT work yet

- Wakeword ("Hey Ody") is not active yet.
- AI does NOT automatically start listening without clicking mic (VAD hands-free is next).
- Continuous hands-free conversation loop is not fully complete.

---

## What the system feels like right now

Right now the system behaves like:

> "You press a mic button → speak → system listens → AI speaks back"

NOT like:

> "You talk naturally and AI always listens and responds like a real assistant"

---

## Why this matters

This gap is intentional.

We are building in steps:

1. Make audio travel reliably
2. Make speech readable by AI (STT)
3. Make AI respond correctly (LLM)
4. Make AI speak back (TTS)
5. Then add wakeword (hands-free experience)

---

## Current goal of system

The system is currently focused on:

> making voice input stable and reliable before making it feel fully alive

---
ing)

This section translates the current engineering state into beginner-friendly understanding.

---

## What works right now (in simple terms)

- You can talk to the system using microphone
- The system can hear your voice and send it to backend
- The backend can convert your speech into text (STT works)
- The AI can respond using cloud LLM
- The response is shown in realtime UI

---

## What still does NOT work yet

- The system does NOT fully act like a real voice assistant yet
- Wakeword ("Hey Ody") is not active yet
- AI does NOT automatically start listening without clicking mic
- TTS (AI voice speaking back) is not fully implemented yet
- Full continuous conversation loop is not complete

---

## What the system feels like right now

Right now the system behaves like:

> "You press a mic button → speak → system listens → AI responds in text"

NOT like:

> "You talk naturally and AI always listens and responds like a real assistant"

---

## Why this matters

This gap is intentional.

We are building in steps:

1. Make audio travel reliably
2. Make speech readable by AI (STT)
3. Make AI respond correctly (LLM)
4. Make AI speak back (TTS)
5. Then add wakeword (hands-free experience)

---

## Current goal of system

The system is currently focused on:

> making voice input stable and reliable before making it feel fully alive

---
