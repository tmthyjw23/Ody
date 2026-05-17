# Architecture Decisions

## 2026-05-17 - Phase 1 Baseline Realtime Loop

### Decision

Start with a **single-process FastAPI + WebSocket realtime loop** and a minimal Next.js UI, while scaffolding wakeword/STT/TTS modules for incremental local audio integration.

### Why

- Keeps implementation small and solo-developer friendly.
- Enables immediate end-to-end testing of interaction flow and UI states.
- Preserves realtime-first architecture without overengineering.
- Allows cloud LLM streaming now, while local audio modules can be integrated step-by-step.

### Tradeoffs

- Pros:
  - Fast bring-up
  - Easy debugging
  - Clear event contract between backend and frontend
- Cons:
  - Wakeword/STT/TTS are placeholders in this baseline and not yet full voice pipeline.

### Rejected Alternatives

- Multi-service architecture for each voice component:
  - Rejected due to unnecessary complexity for Phase 1.
- Agent framework-based orchestration:
  - Rejected as out of scope and conflicting with project philosophy.

### Scope Safety

This decision stays inside current Phase 1 boundaries:

- no RAG
- no memory system
- no automation
- no tool calling
- no deployment/infrastructure complexity


# LLM Strategy Decision

Current strategy:
- cloud-first for realtime conversational quality
- local Ollama support added later as optional provider

Reasoning:
- realtime voice interaction is highly latency-sensitive
- Groq provides significantly lower first-token latency
- architecture remains provider-agnostic
- Ollama support planned for offline/privacy mode later

Decision:
- prioritize conversational responsiveness first
- prioritize local/offline flexibility later


## 2026-05-17 - Phase 1A Audio Transport Decision

### Decision

Implement microphone transport with browser `MediaRecorder` (`audio/webm`) and WebSocket `audio_chunk` events, then buffer chunks in backend memory for validation.

### Why

- Fastest path to prove stable realtime microphone transport.
- Keeps architecture simple and beginner-debuggable.
- Avoids premature complexity (raw PCM, transcoding, AudioWorklet).

### Tradeoffs

- Pros:
  - Minimal implementation overhead
  - Easy browser compatibility on Chromium
  - Clear transport counters for debugging
- Cons:
  - Audio remains compressed WebM and not yet connected to STT
  - In-memory buffer is temporary and bounded

### Deferred

- Raw PCM transport
- STT consumption pipeline from buffered chunks
- VAD-driven segmentation


## 2026-05-17 - Phase 1B STT Integration Decision

### Decision

Integrate `faster-whisper` in backend and transcribe buffered WebM audio in two modes:

- partial transcription during active mic stream
- final transcription when mic stream stops

Then auto-forward final transcript into the existing LLM conversation pipeline.

### Why

- Reuses existing websocket flow with minimal architecture change.
- Keeps implementation incremental and beginner-debuggable.
- Provides immediate user-visible value (speak -> transcript -> AI reply).

### Tradeoffs

- Pros:
  - Simple integration path
  - Fast CPU-friendly defaults (`tiny`, `int8`)
  - No new service/process required
- Cons:
  - Accuracy and latency are limited by model size and CPU speed
  - Partial transcript quality may fluctuate before finalization

### Deferred

- true low-latency streaming decoder with frame-level buffering
- VAD-driven segment boundaries
- wakeword-gated STT lifecycle


## 2026-05-17 - Phase 1C TTS Integration Decision

### Decision

Integrate `kokoro` TTS engine and stream full audio responses as base64 WAV blobs over WebSockets for immediate frontend playback.

### Why

- `kokoro` provides high-quality, lightweight local synthesis (82M parameters).
- WAV format ensures broad browser compatibility without complex decoding.
- Simple base64 transport avoids binary WebSocket framing complexity in MVP.
- Immediate playback closes the "voice-to-voice" interaction loop.

### Tradeoffs

- Pros:
  - Natural sounding voice (Kokoro).
  - Low latency for shorter responses.
  - Robust interruption handling (frontend-driven pause).
- Cons:
  - Requires `espeak-ng` system dependency.
  - Full-audio generation (non-streaming) can have slight delay for very long paragraphs.

### Scope Safety

- No phoneme-level streaming yet.
- No GPU acceleration required (CPU-friendly).


## 2026-05-17 - Phase 1C Performance and Stability Hardening

### Decision

1.  **Singleton Engine Pattern:** Move `STTEngine` and `TTSEngine` initialization to the application root (`main.py`) as shared singletons instead of per-session instances.
2.  **Port Relocation (8001):** Move backend from port 8000 to 8001.
3.  **Internal Logging System:** Implement a formal Python `logging` based infrastructure writing to `backend.log`.
4.  **Non-blocking TTS:** Use `asyncio.to_thread` for CPU-intensive Kokoro synthesis.

### Why

- **Singleton:** AI models (Whisper/Kokoro) are heavy (100MB+). Re-loading them per WebSocket connection causes massive memory spikes and multi-second latency. Shared instances allow instant connection times.
- **Port 8001:** Environmental conflicts on Windows (orphaned processes or system services) often squat on port 8000, causing silent failures where the browser talks to an old/zombie version of the backend.
- **Logging:** Standard `print` and shell redirection are unreliable in multi-process/reloader environments. Internal file logging ensures persistent, time-stamped diagnostic data.
- **Non-blocking:** Kokoro synthesis is synchronous and CPU-heavy. Running it in the main event loop blocks all other WebSocket traffic (ping/pong, interruptions).

### Tradeoffs

- Pros:
  - Sub-second connection latency.
  - Highly reliable diagnostic visibility.
  - Efficient memory usage (only 1 set of models in RAM).
  - Responsive interruption handling during synthesis.
- Cons:
  - Port 8001 is non-standard (requires frontend config sync).
  - Global engine state requires careful handling for concurrent sessions (though fine for current single-user MVP).

## 2026-05-17 - Phase 1D Audio Pipeline Stabilization

### Decision

Implement several critical fixes for audio pipeline stability and accuracy:
1.  **VAD Chunking:** Enforce 512-sample chunking for `silero-vad` in `VADEngine` to prevent TorchScript crashes (which occur when receiving 4096-sample websocket chunks).
2.  **Kokoro Monkeypatch:** Apply a dummy `set_data_path` method to `phonemizer.backend.espeak.wrapper.EspeakWrapper` in `main.py` before importing TTS engines, fixing an `AttributeError` caused by version mismatches between `kokoro`, `misaki`, and `phonemizer`.
3.  **STT Model Upgrade:** Bump `faster-whisper` model from `tiny` to `base` to fix hallucination and accuracy issues, specifically for Indonesian language (`id`).
4.  **Wakeword Sensitivity:** Lower `openWakeWord` detection threshold from `0.5` to `0.4` and add debugging logs to improve responsiveness to "Alexa" and "Hey Jarvis".

### Why

These are necessary adjustments discovered during end-to-end integration testing of Phase 1D. The audio libraries (`silero-vad`, `phonemizer`) have strict internal expectations that caused silent failures or hard crashes when integrated into the realtime websocket loop. The STT upgrade was required for usability.

### Tradeoffs

- Pros:
  - Stable server that does not crash on audio input.
  - Better STT accuracy for non-English languages.
  - More responsive wakeword.
- Cons:
  - `base` STT model uses slightly more RAM and CPU than `tiny`.
  - Monkeypatching is brittle and relies on internal library structures, though necessary for the current library versions.

