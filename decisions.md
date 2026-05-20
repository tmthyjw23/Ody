# Architecture Decisions

## 2026-05-20 - Unified Audio Visualizer (The Pulsing Halo)

### Decision

1.  **Unified Data Source:** Used a single `AnalyserNode` connected to both the user's `MediaStreamSource` and Ody's `MediaElementSource` (TTS player).
2.  **Hybrid Visualization:** Combined a circular SVG waveform (Halo) for frequency data with dynamic CSS scaling (Core pulse) for amplitude data.
3.  **Client-Side Animation Loop:** Implemented using `requestAnimationFrame` for 60fps responsiveness, independent of the WebSocket message frequency.

### Why

- A unified analyzer ensures that the visual identity of Ody remains consistent whether he is "hearing" or "speaking".
- Circular waveforms are more evocative of a futuristic AI than linear bars and fit perfectly with our "Zero UI" Orb-centric design.
- Direct Web Audio API integration provides the lowest possible latency for visual feedback, reinforcing the "Realtime" core product philosophy.

### Tradeoffs

- Pros:
  - Highly responsive visual presence.
  - Symmetrical interaction feedback (user and AI both affect the Orb).
- Cons:
  - Increases client-side CPU/GPU usage (SVG path recalculations 60 times per second).
  - Web Audio API behavior can vary slightly between browsers (e.g., auto-play policies).

## 2026-05-20 - Short-term Conversation Memory (Context)

### Decision

1.  **History Storage:** Implemented an in-memory `message_history` list within the `RealtimeSession` class.
2.  **Pruning Strategy:** Applied a sliding window approach with a `max_history` limit of 10 messages (user + assistant) to prevent context window bloat and manage latency.
3.  **Client Refactor:** Decoupled prompt construction from `LLMClient`, requiring the client to accept a standard list of message dictionaries.

### Why

- For the assistant to feel like a "companion", it must be able to handle follow-up questions and maintain context across turns.
- In-memory storage is sufficient for the current phase (Phase 1), as long-term persistence (RAG/Database) is slated for later phases.
- Pruning history ensures that we stay within model token limits and avoid increasing costs and latency as the session progresses.

### Tradeoffs

- Pros:
  - Supports follow-up questions (e.g., "Tell me more about that").
  - Better conversational flow.
- Cons:
  - Slightly higher token usage per turn (as history grows).
  - Context is lost if the backend process restarts or the WebSocket disconnects (temporary per-session memory).

## 2026-05-20 - "Zero UI" Frontend Redesign (The Floating Essence)

### Decision

1.  **Layout Paradigm:** Moved from a traditional dashboard layout (sidebar, distinct panels) to a full-viewport, centered "stage" focusing entirely on the AI presence.
2.  **State-Driven UI:** All informational UI (like transcripts) is hidden by default (`opacity-0`) and only appears conditionally via Framer Motion when `assistantState` changes from `idle` or `waiting`.
3.  **Theme Standardization:** Mapped Tailwind CSS configuration directly to CSS variables defined in `globals.css` to enable easier theming and maintain consistency.

### Why

- The primary product philosophy states the assistant should "feel alive" and "slightly futuristic". The old dashboard felt like a diagnostic tool.
- Hiding the UI by default reduces visual clutter and reinforces the voice-first nature of the product. The user is talking to the *Orb*, not a text box.
- Standardizing the theme ensures that any future visual iterations (e.g., Dark Mode) can be handled natively without hunting down hex codes in React components.

### Tradeoffs

- Pros:
  - Vastly improved aesthetics and immersion.
  - Aligns with the "calm intelligent assistant" vision.
  - Smoother state transitions using Framer Motion.
- Cons:
  - Technical controls (like mic toggles) had to be hidden in a hover tray, slightly reducing accessibility for debugging.
  - Less screen real estate dedicated to long conversational history (optimized for current turn only).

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

## 2026-05-19 - Immediate Wakeword Response (Zero Latency Acknowledgment)

### Decision

1.  **TTS Pre-warming:** Implemented a startup task in `TTSEngine` to pre-generate and cache audio for common short responses (e.g., "Yes, Sir").
2.  **Bypassing LLM:** Wakeword acknowledgment skips the LLM chain and is triggered directly from the `RealtimeSession` detection callback.

### Why

- **Responsiveness:** Waiting for LLM inference (even Groq) adds ~500ms-1s of latency. Acknowledging the wakeword immediately (<50ms) makes the assistant feel "alive" and confirms the system is listening.
- **Cache vs Pre-recorded:** Using pre-warmed TTS (Kokoro) instead of static `.wav` files maintains voice consistency and allows for easy updates to the acknowledgment text without needing new assets.

### Tradeoffs

- Pros:
  - Instant user feedback.
  - No LLM API costs for simple acknowledgments.
- Cons:
  - Slight increase in startup time (~1-2s) to pre-warm the cache.
