# Ody Project — Master Session & State Log

> **DOCUMENTATION INTEGRITY RULE:**
> This document is the single source of truth for the project's state. Do not duplicate sections. Do not append contradictory updates. Update existing states inline using the explicit classification schema below.

## 1. Truth Hierarchy & State Schema

1. **Runtime Behavior** (Highest Truth - Port 8001, Base STT, Raw PCM)
2. **Backend Logs**
3. **Session.md** (This document)
4. **Guide.md** (Beginner UX)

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
* **[VERIFIED]** **Orchestration:** Single FastAPI backend (Port 8001) with asyncio.
* **[VERIFIED]** **Communication:** WebSocket-first (`/ws/realtime`), event-driven.
* **[VERIFIED]** **Frontend:** Next.js UI with PCM 16kHz audio capture and automatic TTS playback.
* **[VERIFIED]** **Interruption Handling:** User speech or manual clicks stop ongoing assistant audio.

### Voice Pipeline (End-to-End Loop)
* **[VERIFIED]** **Audio Transport:** Raw 16-bit PCM at 16kHz (Standardized).
* **[VERIFIED]** **Wakeword Engine:** `openWakeWord` (Hey Jarvis/Alexa). 
    * **[FIXED]** Audio scaling (int16 range) and temporal distortion (step size).
    * **[FIXED]** Ghost re-triggering via "Silence Flushing" logic.
* **[VERIFIED]** **VAD (Voice Activity Detection):** `silero-vad`.
    * **[FIXED]** Offloaded to thread; 2-second silence threshold for stability.
* **[VERIFIED]** **STT (Speech-to-Text):** `faster-whisper` (Base model, ID language).
* **[VERIFIED]** **LLM Layer:** Cloud streaming via Groq/OpenRouter.
* **[VERIFIED]** **TTS (Text-to-Speech):** `kokoro` engine with memory cleanup.

---

## 3. Known Gaps & Blockers (Next Priorities)

1. **Environmental Noise:** High ambient noise still affects VAD accuracy.
2. **Context Management:** LLM currently lacks conversation history/memory.
3. **UI Polish:** Orb animations need tighter coupling with actual audio amplitude.

---

## 4. Recent Changes Log (History)

* **2026-05-17: Stability & Hands-Free Hardening**
    * **Wakeword Logic Repair:** 
        * Scaled input to int16 range (x32768) as required by openWakeWord models.
        * Synced `step_size` to `chunk_size` (1280) to prevent stateful distortion.
        * Implemented **Silence Flushing**: Engine is fed zeros when Ody is active to prevent ghost re-triggers.
    * **VAD Stabilization:** Moved to `asyncio.to_thread` and increased silence threshold to 10 chunks (~2.5s) to prevent premature cut-offs.
    * **Frontend Polish:** Reset mic gain to 1.0 to prevent clipping; added memory leak fixes for Blob URLs.
    * **State Persistence:** Kept rolling buffer in `Waiting` state for better UI feedback (no more "0 bytes").

---

## 5. Testing & Validation Status

* **[PASS]** End-to-end loop: Wake -> Speak -> Respond -> Wait.
* **[PASS]** Multi-turn stability without manual resets.
* **[PASS]** Port 8001 zombie process cleanup.

---

## 6. Human System State (Beginner Mapping)

**What works right now:**
* Call Ody: Say "Alexa" or "Hey Jarvis".
* Talk naturally: Ody listens and knows when you stop.
* Hear response: Ody speaks back automatically.
* Interrupt: Talk over Ody to stop him.

**What does NOT work yet:**
* No "Hey Ody" yet (Coming in Phase 1E).
* No persistent memory between sessions.
