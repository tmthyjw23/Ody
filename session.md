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
* **[VERIFIED]** **Wakeword Engine:** `openWakeWord` (Hey Jarvis/Alexa, Threshold 0.3).
* **[VERIFIED]** **VAD (Voice Activity Detection):** `silero-vad` (With residual buffering for stability).
* **[VERIFIED]** **STT (Speech-to-Text):** `faster-whisper` (Base model, ID language).
* **[VERIFIED]** **LLM Layer:** Cloud streaming via Groq/OpenRouter.
* **[VERIFIED]** **TTS (Text-to-Speech):** `kokoro` engine with memory leak fixes (Blob URL revocation).

---

## 3. Known Gaps & Blockers (Next Priorities)

1. **Context Management:** LLM currently does not have access to conversation history or external context (RAG).
2. **Personalized Wakeword:** Fine-tuning "Hey Ody" specifically.
3. **UI Polish:** More reactive animations for different voice states.

---

## 4. Recent Changes Log (History)

* **2026-05-17: Critical Bug Fixes (Phase 1D Hardening)**
    * **Frontend Fixes:** Removed duplicate state in `page.tsx`, added `URL.revokeObjectURL` to prevent memory leaks, and lowered mic gain to 2.0x.
    * **VAD Stabilization:** Added residual buffering to `VADEngine` to prevent audio loss when chunks are not 512-sample aligned.
    * **System Prompt Cleanup:** Removed malformed text and unused `{context}` placeholder from `config.py`.
    * **Wakeword Sensitivity:** Threshold lowered to 0.3 for better responsiveness.
* **Phase 1D Hands-Free Integration:** Integrated `openWakeWord` and `silero-vad` into the `RealtimeSession`.
* **Audio Pipeline Migration:** Switched from WebM to Raw PCM 16kHz.
* **Performance Hardening:** Implemented Singleton Engine Pattern and moved to Port 8001.

---

## 5. Testing & Validation Status

* **[PASS]** End-to-end hands-free loop (Wake -> Speak -> Respond -> Wait).
* **[PASS]** Memory stability during long TTS sessions.
* **[PASS]** Audio chunking robustness (No VAD crashes).
* **[PASS]** STT accuracy for Indonesian language.

---

## 6. Human System State (Beginner Mapping)

**What works right now:**
* Hands-free conversation: Say "Hey Jarvis" and start talking.
* Automatic speech detection: Ody knows when you're done.
* Voice response: Ody speaks back in a natural voice.
* Interruptible: You can stop Ody from talking at any time by speaking again or clicking.

**What does NOT work yet:**
* It only responds to "Alexa" or "Hey Jarvis" (No "Hey Ody" yet).
* It has no long-term memory of previous conversations.
