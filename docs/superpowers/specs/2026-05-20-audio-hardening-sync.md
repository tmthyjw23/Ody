# Design Spec: Audio Pipeline Hardening & Sync Fix
**Date:** 2026-05-20
**Topic:** Audio Stability and UI Sync
**Status:** Approved

## 1. Vision
Fix critical audio issues (feedback loops, self-detection) and ensure perfect synchronization between Ody's voice and the visual Orb animations. The goal is a professional, stable conversational loop.

## 2. Problem Statements
- **Feedback Loop:** User speech is routed back to speakers, causing echo.
- **Self-Detection:** Ody's own voice triggers the VAD/STT, creating "ghost" interactions.
- **Visual Desync:** The "Speaking" state starts before audio is heard.
- **Instant Response Visualizer:** The Halo visualizer doesn't show up for the initial "Yes, Sir" response.

## 3. Implementation Strategy

### 3.1 Feedback Loop Prevention (Frontend)
- **Action:** Remove the connection between the `ScriptProcessorNode` and the `audioContext.destination`.
- **Reason:** Microphones should only be used for data capture, not direct playback.

### 3.2 State-Audio Sync (Frontend)
- **Action:** Refactor `handleServerEvent` and `playAudio`.
- **Logic:** Instead of setting `assistantState = "speaking"` when receiving a server event, move this call inside the `audio.onplaying` callback in the `playAudio` function.
- **Result:** The Orb and Halo will only react when audio is actually coming out of the speakers.

### 3.3 Visualizer Fix for "Yes, Sir" (Frontend)
- **Action:** Ensure the `AudioContext` and `AnalyserNode` are fully initialized and connected before playing the first audio blob.
- **Logic:** Add a small safety check in `playAudio` to resume `AudioContext` if it's suspended and re-bind the analyzer source every time.

### 3.4 Smart Interruption / Muting (Backend)
- **Action:** Introduce a "High-Sensitivity" mode for the VAD engine.
- **Logic:** When the assistant is in the `speaking` state, the VAD threshold will be increased (e.g., from 0.4 to 0.8).
- **Result:** Normal speaker bleed will be ignored, but a loud user voice (interruption) will still trigger a transition.

## 4. Technical Changes
- **Files to Modify:**
  - `frontend/app/page.tsx`: Route logic, state updates, processor connections.
  - `backend/audio/vad.py`: Add threshold parameter to `process_audio`.
  - `backend/realtime/session.py`: Pass higher threshold when `state == STATE_SPEAKING`.

## 5. Success Criteria
- [ ] No user echo through speakers.
- [ ] "Yes, Sir" does not trigger a user transcript.
- [ ] Orb pulses exactly when audio is heard.
- [ ] "Yes, Sir" shows the circular waveform.
- [ ] User can still interrupt Ody by speaking loudly.
