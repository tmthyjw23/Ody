# System Hardening & Resilience Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement memory management, WebSocket heartbeat, and visualizer resilience to ensure Ody's long-term stability.

**Architecture:** 
1. **Memory:** Track `last_activity_timestamp` in `RealtimeSession` and clear history after 10 minutes of inactivity.
2. **Connection:** Add client-side ping/pong logic and backend handlers.
3. **Visual:** Create a `resetVisualizer` function in the frontend and trigger it on state transitions.

**Tech Stack:** Python (FastAPI), React (Next.js), Web Audio API.

---

### Task 1: Memory Hardening (TTL-based Context Clearing)

**Files:**
- Modify: `backend/realtime/session.py`

- [ ] **Step 1: Add `last_activity_timestamp`**
Initialize the timestamp in the dataclass and update it on every message or interaction.

```python
# backend/realtime/session.py
from datetime import datetime

@dataclass
class RealtimeSession:
    # ...
    last_activity_timestamp: float = field(default_factory=lambda: datetime.now().timestamp())

    async def _update_activity(self):
        self.last_activity_timestamp = datetime.now().timestamp()
```

- [ ] **Step 2: Implement `_check_memory_ttl`**
Create a method to clear `message_history` if the threshold (10 minutes) is exceeded.

```python
# backend/realtime/session.py
    async def _check_memory_ttl(self):
        now = datetime.now().timestamp()
        if now - self.last_activity_timestamp > 600: # 10 minutes
            if self.message_history:
                logger.info("Memory TTL exceeded. Clearing message history.")
                self.message_history = []
```

- [ ] **Step 3: Integrate Activity Tracking**
Call `_update_activity` and `_check_memory_ttl` in `handle_message`.

- [ ] **Step 4: Commit**
```bash
git add backend/realtime/session.py
git commit -m "feat(backend): implement memory TTL hardening"
```

---

### Task 2: Connection Hardening (WebSocket Heartbeat)

**Files:**
- Modify: `backend/realtime/session.py`
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Implement Pong Response (Backend)**
Update `handle_message` to respond to `ping` events.

```python
# backend/realtime/session.py
if event_name == "ping":
    await self.send("pong", {})
    return
```

- [ ] **Step 2: Implement Ping Loop (Frontend)**
Add a `useEffect` to send pings and monitor the connection status.

```tsx
// frontend/app/page.tsx
const [isConnectionUnstable, setIsConnectionUnstable] = useState(false);
const lastPongRef = useRef(Date.now());

useEffect(() => {
  const interval = setInterval(() => {
    sendEvent("ping");
    if (Date.now() - lastPongRef.current > 15000) {
      setIsConnectionUnstable(true);
    }
  }, 10000);
  return () => clearInterval(interval);
}, []);
```

- [ ] **Step 3: Update `handleServerEvent` (Frontend)**
Handle the `pong` event to update `lastPongRef`.

```tsx
case "pong":
  lastPongRef.current = Date.now();
  setIsConnectionUnstable(false);
  break;
```

- [ ] **Step 4: Update UI Feedback**
Make the Orb turn muted Amber when `isConnectionUnstable` is true.

- [ ] **Step 5: Commit**
```bash
git add backend/realtime/session.py frontend/app/page.tsx
git commit -m "feat: implement WebSocket heartbeat and connection monitoring"
```

---

### Task 3: Visual Hardening (Visualizer Resilience)

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Implement `resetVisualizer`**
Create a function that re-syncs the audio context and analyzer.

```tsx
// frontend/app/page.tsx
const resetVisualizer = async () => {
  const audioContext = (window as any).audioContext;
  if (audioContext && audioContext.state === "suspended") {
    await audioContext.resume();
  }
  // Force clean existing analyzer buffers if possible
};
```

- [ ] **Step 2: Trigger Reset on State Transitions**
Call `resetVisualizer` in `handleServerEvent` for `listening_started` and `tts_started`.

- [ ] **Step 3: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "feat(ui): implement visualizer resilience for background tabs"
```

---

### Task 4: Final Verification

- [ ] **Step 1: Verify all hardening modules work as expected.**
- [ ] **Step 2: Commit**
```bash
git commit -m "test: verify system hardening implementation"
```
