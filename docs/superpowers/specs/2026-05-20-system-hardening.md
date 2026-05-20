# Design Spec: System Hardening & Resilience (Phase 1F)
**Date:** 2026-05-20
**Topic:** Reliability, Memory Management, and Visual Polish
**Status:** Approved

## 1. Vision
Transform Ody from a functional prototype into a resilient, production-ready system by addressing edge cases in connectivity, memory usage, and visual synchronization.

## 2. Hardening Modules

### 2.1 Memory Hardening (Context Window Management)
- **Problem:** `message_history` grows indefinitely in RAM during long sessions.
- **Solution:** 
    - Implement a "Session TTL" (Time To Live).
    - Add `last_activity_timestamp` to `RealtimeSession`.
    - If `currentTime - last_activity_timestamp > 10 minutes`, clear the `message_history` list.
- **Result:** Efficient server resource usage for long-running processes.

### 2.2 Connection Hardening (Heartbeat Mechanism)
- **Problem:** Silent WebSocket disconnections cause data loss and UI "freezing".
- **Solution:**
    - **Frontend:** Implement a `setInterval` that sends a `{"event": "ping"}` every 10 seconds.
    - **Backend:** Update `handle_message` to respond with `{"event": "pong"}` immediately.
    - **UI Feedback:** If no `pong` is received for 15 seconds, trigger a "Connection Unstable" visual state (Orb turns muted Amber).
- **Result:** Instant detection of network issues.

### 2.3 Visual Hardening (Visualizer Resilience)
- **Problem:** Background tabs or long idle periods cause visualizers (Halo/Pulse) to freeze or desync.
- **Solution:**
    - Implement `resetVisualizer()` in the frontend.
    - Call this function on every significant state transition (`listening_started`, `tts_started`).
    - Explicitly resume the `AudioContext` and clear the `AnalyserNode` internal buffers.
- **Result:** Smooth, synchronized animations regardless of tab focus history.

## 3. Technical Changes
- **Files:**
    - `backend/realtime/session.py`: Activity tracking and pong response.
    - `frontend/app/page.tsx`: Ping logic, connection monitoring, and visualizer reset logic.

## 4. Success Criteria
- [ ] RAM usage remains stable even after hours of connectivity.
- [ ] UI accurately reflects connection status within 15 seconds of a network failure.
- [ ] Visualizer recovers immediately when returning to a backgrounded tab during speech.
