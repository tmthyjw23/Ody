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
* **[VERIFIED]** **Immediate Wakeword Response:** Pre-warmed TTS cache for instant "Yes, Sir" acknowledgment without LLM latency.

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

* **2026-05-20: Audio Hardening & Sync Fix**
    * **Feedback Loop:** Decoupled mic processor from speaker output in `page.tsx` to stop user speech from echoing.
    * **Speaking Sync:** Refactored UI to trigger "Speaking" state and visualizers only when audio actually begins playing (`onplaying` event).
    * **Smart Interruption:** Implemented dynamic VAD thresholds in `VADEngine`. Backend now ignores assistant speech bleed (threshold 0.8) while still allowing loud user interruptions.

* **2026-05-20: Audio Visualizer Sync (The Pulsing Halo)**
    * **Web Audio API:** Integrated `AnalyserNode` to capture frequency and time-domain data from both microphone and TTS streams.
    * **Halo Visualizer:** Implemented a circular SVG waveform that reacts to audio frequencies around the Orb.
    * **Core Sync:** Connected the Orb's scale directly to real-time audio amplitude (RMS) with smoothing for an "organic" feel.

* **2026-05-20: Short-term Memory (Conversation Context)**
    * **LLMClient:** Refactored to support list-based message history instead of single prompts, enabling multi-turn context.
    * **RealtimeSession:** Integrated `message_history` (limit 10 messages) to store user and assistant interactions.
    * **Turn Logic:** Updated conversation turns to append messages to history and prune old ones to maintain context window efficiency.

* **2026-05-20: Hermes "Zero UI" Redesign**
    * **Visual Identity:** Transitioned from a functional dashboard to a minimalist full-viewport stage using Tailwind CSS and CSS variables.
    * **Orb Animation:** Implemented a high-fidelity breathing orb with Framer Motion that reacts visually to the assistant's state (`waiting`, `listening`, `thinking`, `speaking`).
    * **Transcript Card:** Added a glassmorphic transcript card that smoothly slides up only during active interactions.
    * **Technical Controls:** Hid technical buttons (Start Mic, Stop Mic) inside a subtle hover tray at the bottom edge to maximize immersion while preserving functionality.

* **2026-05-20: Wakeword Multi-Trigger Fix**
    * **WakewordEngine:** Modified `process_audio` to return immediately upon detection, preventing multiple "WAKEWORD DETECTED" events from a single buffer. Added `reset()` method to clear the internal buffer.
    * **RealtimeSession:** Integrated `wakeword_engine.reset()` into `_on_wakeword_detected` and `_stop_listening_and_transcribe` to ensure a clean state when transitioning between waiting and active listening.
    * **Stability:** Verified syntax via `py_compile`. Logic fixes address "ghost triggers" and redundant logs observed in `backend.log`.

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
