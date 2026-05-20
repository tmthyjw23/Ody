# Audio Visualizer Sync (The Pulsing Halo) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement a real-time audio visualizer that syncs the Orb's pulse and a circular SVG waveform with both the user's microphone and Ody's voice.

**Architecture:** Integrate Web Audio API `AnalyserNode` into the existing `page.tsx`. Connect microphone and TTS audio sources to the analyzer. Use `requestAnimationFrame` to drive a circular SVG path and dynamic scaling for the Orb.

**Tech Stack:** Next.js, Framer Motion, Web Audio API, SVG trigonometry.

---

### Task 1: Setup Audio Analyzer Infrastructure

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Add Analyzer Ref**
Add a `useRef` to store the `AnalyserNode`.

```tsx
// frontend/app/page.tsx
const analyserRef = useRef<AnalyserNode | null>(null);
const [audioLevel, setAudioLevel] = useState(0); // 0 to 1 for Orb scaling
```

- [ ] **Step 2: Initialize Analyzer in `startMic`**
Create and connect the analyzer in the `startMic` function.

```tsx
// frontend/app/page.tsx -> startMic
const analyser = audioContext.createAnalyser();
analyser.fftSize = 256;
source.connect(gainNode);
gainNode.connect(analyser); // Connect analyzer
analyser.connect(processor);
// ...
analyserRef.current = analyser;
```

- [ ] **Step 3: Connect TTS to Analyzer**
In the `playAudio` function, ensure the TTS audio is also routed through the same analyzer.

```tsx
// frontend/app/page.tsx -> playAudio
const audioContext = (window as any).audioContext;
if (audioContext && analyserRef.current) {
  const ttsSource = audioContext.createMediaElementSource(audio);
  ttsSource.connect(analyserRef.current);
  analyserRef.current.connect(audioContext.destination);
}
```

- [ ] **Step 4: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "feat(audio): setup Web Audio API analyzer infrastructure"
```

---

### Task 2: Implement Circular Waveform (The Halo)

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Create Circular Path Helper**
Add a helper function to generate the SVG path data from frequency bins.

```tsx
// frontend/app/page.tsx (outside component)
const getCircularPath = (data: Uint8Array, radius: number, centerX: number, centerY: number) => {
  const points = [];
  const numPoints = data.length;
  for (let i = 0; i < numPoints; i++) {
    const angle = (i / numPoints) * Math.PI * 2;
    const amplitude = (data[i] / 255) * 30; // Max vibration 30px
    const x = centerX + (radius + amplitude) * Math.cos(angle);
    const y = centerY + (radius + amplitude) * Math.sin(angle);
    points.push(`${i === 0 ? "M" : "L"} ${x} ${y}`);
  }
  return points.join(" ") + " Z";
};
```

- [ ] **Step 2: Add SVG Halo to Render**
Render an SVG sibling to the Orb.

```tsx
// frontend/app/page.tsx (inside centered container)
<svg className="absolute h-[300px] w-[300px] pointer-events-none" viewBox="0 0 300 300">
  <motion.path
    id="halo-path"
    fill="none"
    stroke="var(--accent)"
    strokeWidth="2"
    strokeLinecap="round"
    initial={{ opacity: 0 }}
    animate={{ opacity: (assistantState === "listening" || assistantState === "speaking") ? 0.6 : 0 }}
    style={{ filter: "drop-shadow(0 0 8px var(--accent))" }}
  />
</svg>
```

- [ ] **Step 3: Start Animation Loop**
Add a `useEffect` with `requestAnimationFrame` to update the path and `audioLevel` state.

```tsx
useEffect(() => {
  let rafId: number;
  const update = () => {
    if (analyserRef.current) {
      const dataArray = new Uint8Array(analyserRef.current.frequencyBinCount);
      analyserRef.current.getByteFrequencyData(dataArray);
      
      const path = getCircularPath(dataArray, 100, 150, 150);
      const pathEl = document.getElementById("halo-path");
      if (pathEl) pathEl.setAttribute("d", path);

      // Calculate RMS for Orb scaling
      let sum = 0;
      for(let i=0; i<dataArray.length; i++) sum += dataArray[i] * dataArray[i];
      const rms = Math.sqrt(sum / dataArray.length) / 255;
      setAudioLevel(rms);
    }
    rafId = requestAnimationFrame(update);
  };
  update();
  return () => cancelAnimationFrame(rafId);
}, []);
```

- [ ] **Step 4: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "feat(ui): implement circular waveform halo"
```

---

### Task 3: Sync Orb Pulse (Core)

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Update Orb Scaling with `audioLevel`**
Modify the `animate` prop of the Orb to factor in the real-time `audioLevel`.

```tsx
// frontend/app/page.tsx
const orbScale = useMemo(() => {
  const baseScale = assistantState === "idle" ? 1 : 1.05;
  return baseScale + (audioLevel * 0.3); // Pulse up to 1.3
}, [assistantState, audioLevel]);

// Inside motion.div (Orb)
animate={{ scale: orbScale }}
```

- [ ] **Step 2: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "feat(ui): sync orb pulse with audio amplitude"
```

---

### Task 4: Polish & Performance

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Add Smoothing to Level**
Prevent flickering by averaging the audio level or using a simpler CSS transition.

- [ ] **Step 2: Final Commit**
```bash
git add frontend/app/page.tsx
git commit -m "ui: polish visualizer smoothing and transitions"
```
