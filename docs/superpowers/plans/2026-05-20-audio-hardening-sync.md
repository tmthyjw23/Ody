# Audio Hardening & Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Resolve feedback loops, self-detection bugs, and visual synchronization issues in the conversational loop.

**Architecture:** 
1. **Frontend:** Decouple mic processor from speaker output; synchronize "Speaking" state with the `onplaying` audio event.
2. **Backend:** Implement dynamic VAD thresholds to ignore assistant speech bleed while allowing loud user interruptions.

**Tech Stack:** Next.js (Web Audio API), FastAPI (Silero VAD).

---

### Task 1: Fix Feedback Loop & Sync Speaking State

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Remove Mic-to-Speaker Connection**
Disconnect the `processor` from `audioContext.destination` to stop routing microphone audio to the speakers.

```tsx
// frontend/app/page.tsx -> startMic
// Find and REMOVE this line:
// processor.connect(audioContext.destination);
```

- [ ] **Step 2: Sync State with Audio Playback**
Refactor `handleServerEvent` to remove immediate state switching to `speaking`. Move state update to `playAudio` using the `onplaying` event.

```tsx
// frontend/app/page.tsx -> handleServerEvent
// Remove: setAssistantState("speaking"); from "tts_started"

// frontend/app/page.tsx -> playAudio
audio.onplaying = () => {
  setAssistantState("speaking");
};
```

- [ ] **Step 3: Fix Instant Response Visualizer**
Ensure `AudioContext` is resumed and analyzer is connected before every `audio.play()`.

```tsx
// frontend/app/page.tsx -> playAudio
if (audioContext.state === "suspended") await audioContext.resume();
// (Ensure analyzer connection logic is robust)
```

- [ ] **Step 4: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "fix(ui): resolve feedback loop and sync speaking state"
```

---

### Task 2: Implement Dynamic VAD Threshold (Backend)

**Files:**
- Modify: `backend/audio/vad.py`
- Modify: `backend/realtime/session.py`

- [ ] **Step 1: Update `VADEngine.process_audio` Signature**
Add an optional `threshold` parameter to allow runtime sensitivity adjustments.

```python
# backend/audio/vad.py
def process_audio(self, audio_float32: np.ndarray, threshold: float = 0.4) -> bool:
    # ... use threshold instead of hardcoded 0.4 ...
```

- [ ] **Step 2: Pass High Threshold during Speaking**
Update `RealtimeSession` to pass a higher threshold when Ody is talking.

```python
# backend/realtime/session.py -> _handle_audio_chunk
threshold = 0.8 if self.state == "speaking" else 0.4 # Hypothetical state check
# OR pass current state to vad
detected_end = await asyncio.to_thread(self.vad_engine.process_audio, audio_float32, threshold=threshold)
```

- [ ] **Step 3: Commit**
```bash
git add backend/audio/vad.py backend/realtime/session.py
git commit -m "fix(audio): implement dynamic VAD threshold for interruption handling"
```

---

### Task 3: Verification & Polish

- [ ] **Step 1: Verify Feedback**
Ensure speaking into the mic does not produce audio in headphones/speakers.

- [ ] **Step 2: Verify Sync**
Ensure Orb only pulses when audio is actually heard.

- [ ] **Step 3: Verify Interruption**
Ensure Ody ignores himself but stops when the user speaks loudly.

- [ ] **Step 4: Final Commit**
```bash
git commit -m "test: verify audio hardening and sync fixes"
```
