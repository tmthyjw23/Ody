# Ody Project — Master Session & State Log

> **DOCUMENTATION INTEGRITY RULE:**
> This document is the single source of truth for the project's state. Do not duplicate sections. Do not append contradictory updates. Update existing states inline using the explicit classification schema below.

## 1. Truth Hierarchy & State Schema

To prevent AI misinterpretation and state drift, all system components must be evaluated against this hierarchy:

1. **Runtime Behavior** (Highest Truth - supersedes all docs)
2. **Backend Logs**
3. **Session.md** (This document)
4. **Guide.md** (Lowest Truth - for beginner UX only)

**State Classifications:**
* **[VERIFIED]**: Tested end-to-end and functionally stable.
* **[IMPLEMENTED]**: Coded and integrated, but lacking robust validation.
* **[PARTIAL]**: Works under specific conditions; incomplete.
* **[PLACEHOLDER]**: Scaffolded only; not functional.

---

## 2. Verified System State (Truth Layer)

### Phase 1C: Realtime Conversational Foundation
**Primary Objective:** Establish a working realtime conversational loop before RAG integration.

### Core Architecture
* **[VERIFIED]** **Orchestration:** Single FastAPI backend process with asyncio.
* **[VERIFIED]** **Communication:** WebSocket-first (`/ws/realtime`), event-driven envelope.
* **[VERIFIED]** **Frontend:** Next.js minimal UI (Realtime visual state rendering, transcript/response rendering).
* **[VERIFIED]** **Interruption Handling:** Ongoing audio stops when user speaks or clicks interrupt.

### Voice Pipeline (End-to-End Loop)
* **[VERIFIED]** **Audio Transport:** Raw 16-bit PCM at 16kHz via `AudioContext` (Frontend) -> Backend unbounded in-memory buffering.
* **[VERIFIED]** **STT (Speech-to-Text):** `faster-whisper` (Singleton Engine, no-temp-file processing, partial/final transcript emission).
* **[VERIFIED]** **LLM Layer:** Cloud-assisted streaming via Groq/OpenRouter with strict `.env` validation.
* **[VERIFIED]** **TTS (Text-to-Speech):** `kokoro` engine with `espeak-ng` phonemization (Singleton Engine, async thread pool generation).

---

## 3. Known Gaps & Blockers (Next Priorities)

The following systems are currently **[PLACEHOLDER]** or explicitly omitted from the current phase:

1. **VAD (Voice Activity Detection):** Silero VAD integration for speech segmentation and auto-listening is pending.
2. **Wakeword Engine:** OpenWakeWord runtime loop ("Hey Ody") is pending.
3. **Continuous Listening Lifecycle:** The system still requires manual microphone activation via UI.
4. **Advanced Memory/RAG:** Obsidian integration, vector databases, and semantic retrieval are deferred to Phase 2.

---

## 4. Recent Changes Log (History)

* **Audio Pipeline Migration:** Switched from WebM/MediaRecorder to Raw PCM 16kHz, eliminating temporary files and WebM corruption issues.
* **Performance Hardening:** Implemented Singleton Engine Pattern for Whisper and Kokoro, reducing connection latency from ~5s to <500ms.
* **Concurrency Fixes:** Moved TTS audio generation to `asyncio.to_thread` to prevent WebSocket heartbeat blocking.
* **Configuration Updates:** Moved backend/frontend to Port 8001 to resolve Windows conflicts; enforced UTF-8 logging.
* **Dependency Resolution:** Fixed `faster-whisper` worker thread import failures by explicitly adding `requests==2.32.3` to requirements.

---

## 5. Testing & Validation Status

* **[PASS]** WebSocket connection and auto-reconnect flow.
* **[PASS]** Direct LLM stream via Groq/OpenRouter.
* **[PASS]** End-to-end voice loop (Mic -> STT -> LLM -> TTS -> Playback).
* **[PASS]** Frontend/Backend environment variable validation.
* **[PENDING]** Real-time interruption race condition stress-testing.
* **[PENDING]** Long-running session stability (memory leak checks).

---

## 6. Human System State (Beginner Mapping)

*This section provides a simplified mental model of the system for documentation and guide generation. It must sync with the Verified System State.*

**What works right now:**
* You can talk to the system using the microphone (via the Next.js UI).
* The system hears your voice, converts it to text instantly, and streams it to the AI.
* The AI thinks and responds using a cloud-based brain (Groq/OpenRouter).
* The system speaks the answer back to you using a highly realistic AI voice (Kokoro).
* You can interrupt the AI at any time.

**What does NOT work yet:**
* The assistant cannot be woken up by saying its name ("Hey Ody").
* You must manually click the microphone button to start talking; it does not automatically detect when you start or stop speaking naturally.
* It does not remember past sessions or have access to your personal files yet.

**Current System Feel:**
It feels like a highly responsive walkie-talkie. You press a button, speak, and the AI speaks back instantly. It does not yet feel like an always-on, hands-free presence in the room. This is intentional as we stabilize the core audio transport before adding hands-free autonomy.