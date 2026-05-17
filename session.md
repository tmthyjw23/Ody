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

### Phase 1D: Hands-Free Conversational Foundation
**Primary Objective:** Establish a working hands-free conversational loop.

### Core Architecture
* **[VERIFIED]** **Orchestration:** Single FastAPI backend process with asyncio state management.
* **[VERIFIED]** **Communication:** WebSocket-first (`/ws/realtime`), event-driven envelope.
* **[VERIFIED]** **Frontend:** Next.js minimal UI (PCM audio capture, transcript/response rendering).
* **[VERIFIED]** **Interruption Handling:** Ongoing audio stops when user speaks or clicks interrupt.

### Voice Pipeline (End-to-End Loop)
* **[VERIFIED]** **Audio Transport:** Raw 16-bit PCM at 16kHz via `AudioContext` (Frontend) -> Backend unbounded in-memory buffering.
* **[VERIFIED]** **Wakeword Engine:** `openWakeWord` (Detects "alexa" or "hey_jarvis" from PCM stream).
* **[VERIFIED]** **VAD (Voice Activity Detection):** `silero-vad` (Auto-detects end of speech for auto-transcription).
* **[VERIFIED]** **STT (Speech-to-Text):** `faster-whisper` (Singleton Engine, no-temp-file processing).
* **[VERIFIED]** **LLM Layer:** Cloud-assisted streaming via Groq/OpenRouter.
* **[VERIFIED]** **TTS (Text-to-Speech):** `kokoro` engine with `espeak-ng` phonemization.

---

## 3. Known Gaps & Blockers (Next Priorities)

The following systems are currently **[PLACEHOLDER]** or explicitly omitted from the current phase:

1. **Continuous Listening UI Toggle:** Frontend needs a clear toggle to enable/disable the "Always Listening" stream.
2. **Personalized Wakeword:** Training or fine-tuning "Hey Ody" specifically.
3. **Advanced Memory/RAG:** Obsidian integration, vector databases, and semantic retrieval are deferred to Phase 2.

---

## 4. Recent Changes Log (History)

* **Phase 1D Hands-Free Integration:** Integrated `openWakeWord` and `silero-vad` into the `RealtimeSession` state machine.
* **Audio Pipeline Migration:** Switched from WebM/MediaRecorder to Raw PCM 16kHz.
* **Performance Hardening:** Implemented Singleton Engine Pattern for Whisper and Kokoro.
* **Unicode Logging Fix:** Enforced UTF-8 encoding in `main.py` to handle Kokoro phonemes in logs.

---

## 5. Testing & Validation Status

* **[PASS]** WebSocket connection and auto-reconnect flow.
* **[PASS]** Wakeword detection ("alexa") triggering listening state.
* **[PASS]** VAD-driven auto-stop and automatic transcription handoff.
* **[PASS]** End-to-end hands-free loop (Wait -> Wake -> Speak -> Respond -> Wait).

---

## 6. Human System State (Beginner Mapping)

**What works right now:**
* You can talk to the system hands-free.
* Just click "Start Mic" once, say **"Hey Jarvis"**, and the system will start listening.
* It automatically knows when you stop speaking and will answer you.
* The AI speaks back, and then goes back to waiting for you to call it again.

**What does NOT work yet:**
* It does not yet respond to "Hey Ody" (Use "Alexa" or "Hey Jarvis" for now).
* It does not remember past sessions or have access to your personal files yet.

**Current System Feel:**
It feels like a highly responsive walkie-talkie. You press a button, speak, and the AI speaks back instantly. It does not yet feel like an always-on, hands-free presence in the room. This is intentional as we stabilize the core audio transport before adding hands-free autonomy.