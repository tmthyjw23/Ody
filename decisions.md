# Architecture Decisions

## 2026-05-17 - Phase 1 Baseline Realtime Loop
(Existing decisions kept for history...)

## 2026-05-17 - Phase 1D Audio Pipeline Stabilization (Final Hardening)

### Decision

1.  **Wakeword Scaling:** Re-scaled float32 audio input by **32768.0** before passing to `openWakeWord`.
2.  **Wakeword Temporal Sync:** Set `step_size` equal to `chunk_size` (1280) to maintain stateful audio continuity.
3.  **Ghost Trigger Prevention:** Implemented **Silence Flushing**—feeding zeroed audio arrays to the wakeword engine when Ody is in non-waiting states.
4.  **VAD Thread Offloading:** Moved VAD processing to a separate thread using `asyncio.to_thread` and increased silence threshold to **10 chunks (~2.5s)**.

### Why

- **Scaling:** Discovered through diagnostic logs that `openWakeWord` expects input in the int16 amplitude range (ribuan) despite receiving float arrays. Inputting `1.0` (normalized) resulted in zero detection scores.
- **Temporal Sync:** Overlapping windows distorted the temporal memory of the stateful `predict` method, confusing the AI.
- **Ghost Triggers:** The stateful model "froze" the last positive detection score when processing stopped during speech. Flushing with silence resets the internal score to zero.
- **VAD stability:** VAD is CPU-intensive; running it in the event loop blocked WebSocket keep-alives and LLM stream processing.

### Tradeoffs

- Pros:
  - Highly stable hands-free loop.
  - No more infinite "Listening" states.
  - Accurate wakeword detection without re-triggering bugs.
- Cons:
  - Higher CPU usage during standby due to constant wakeword/silence processing.
  - Slower "auto-stop" (2.5s) compared to walkie-talkie mode, but more natural for conversation.

## 2026-05-17 - Performance and Stability Hardening
(Existing singleton and port decisions kept...)
