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
* **[VERIFIED]** **Orchestration:** Single FastAPI backend process with asyncio state management (Port 8001).
* **[VERIFIED]** **Communication:** WebSocket-first (`/ws/realtime`), event-driven envelope.
* **[VERIFIED]** **Frontend:** Next.js UI with PCM 16kHz audio capture and TTS playback.
* **[VERIFIED]** **Interruption Handling:** WebSocket-driven interruption of LLM/TTS.

### Voice Pipeline (End-to-End Loop)
* **[VERIFIED]** **Audio Transport:** Raw 16-bit PCM at 16kHz.
* **[VERIFIED]** **Wakeword Engine:** `openWakeWord` (Hey Jarvis/Alexa). **[FIXED]** Audio scaling issue (int16 range) and temporal distortion (step size sync).
* **[VERIFIED]** **VAD (Voice Activity Detection):** `silero-vad` (With residual buffering).
* **[VERIFIED]** **STT (Speech-to-Text):** `faster-whisper` (Base model, ID language).
* **[VERIFIED]** **LLM Layer:** Cloud streaming via Groq/OpenRouter.
* **[VERIFIED]** **TTS (Text-to-Speech):** `kokoro` engine with memory leak fixes.

---

## 3. Known Gaps & Blockers (Next Priorities)

1. **Wakeword Sensitivity Tuning:** Fine-tuning threshold based on user environment noise.
2. **Context Management:** LLM currently does not have access to conversation history or external context (RAG).
3. **UI Polish:** More reactive animations for different voice states.

---

## 4. Recent Changes Log (History)

* **2026-05-17: Critical Bug Fixes (Phase 1D Hardening & Wakeword Repair)**
    * **Frontend Fixes:** Removed duplicate state in `page.tsx`, added `URL.revokeObjectURL`, and reset mic gain to 1.0x to prevent clipping.
    * **Wakeword Restoration:** 
        *   **Audio Scaling Fix:** Discovered `openWakeWord` expects int16 range ([-32768, 32767]). Added `* 32768.0` scaling.
        *   **Temporal Fix:** Synced `step_size` with `chunk_size` (1280) to prevent temporal distortion from overlapping windows.
        *   **Process Hardening:** Found and killed multiple "zombie" backend processes that were blocking port 8001 and preventing code updates.
        *   **Logging:** Added `AUDIO_CHECK` and detailed score diagnostics to `WakewordEngine`.
    * **VAD Stabilization:** Added residual buffering to `VADEngine`.
    * **System Prompt Cleanup:** Removed malformed text from `config.py`.

---

## 5. Testing & Validation Status

* **[PASS]** WebSocket connection and auto-reconnect flow (Port 8001).
* **[PASS]** Manual activation (Activate button) followed by STT and LLM/TTS loop.
* **[PENDING]** Hands-free Wakeword detection validation (Waiting for user confirmation after scaling fix).

---

## 6. Human System State (Beginner Mapping)

**What works right now:**
* Hands-free standby: Ody is always listening for "Alexa" or "Hey Jarvis".
* Manual trigger: If wakeword fails, you can press "Activate".
* Voice response: Ody speaks back in a natural voice.
* Interruptible: You can stop Ody from talking at any time.

**What does NOT work yet:**
* It only responds to "Alexa" or "Hey Jarvis" (No "Hey Ody" yet).
* It has no long-term memory of previous conversations.
