# Hermes UI Redesign: The Floating Essence Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transform the Hermes frontend into a minimalist "Zero UI" experience with a central breathing orb and a floating glassmorphic transcript card.

**Architecture:** Refactor `frontend/app/page.tsx` to move from a structured dashboard to a full-viewport stage using Framer Motion for state transitions. Use Tailwind CSS for the minimalist aesthetic and custom CSS for glassmorphism.

**Tech Stack:** Next.js, Tailwind CSS, Framer Motion.

---

### Task 1: Clean Up Layout & Standardize Theme

**Files:**
- Modify: `frontend/app/globals.css`
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Update Global Background**
Update the background color to a clean off-white as per spec.

```css
/* frontend/app/globals.css */
:root {
  --bg: #F9FAFB;
  --text: #111827;
  --muted: #6B7280;
  --accent: #6366F1;
  --panel: rgba(255, 255, 255, 0.7);
}

body {
  background-color: var(--bg);
  color: var(--text);
}
```

- [ ] **Step 2: Simplify `page.tsx` Structure**
Remove the header, sidebar, and existing dashboard panels. Replace with a single full-height container.

```tsx
// frontend/app/page.tsx (partial update)
return (
  <main className="relative h-screen w-screen overflow-hidden bg-bg text-text selection:bg-accent/20">
    <div className="relative flex h-full w-full flex-col items-center justify-center">
      {/* Content will go here */}
    </div>
  </main>
);
```

- [ ] **Step 3: Commit**
```bash
git add frontend/app/globals.css frontend/app/page.tsx
git commit -m "style: set minimalist background and cleanup layout"
```

---

### Task 2: Implement High-Fidelity Breathing Orb

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Refine Orb Styling**
Apply the new radial gradient and glow effects to the motion div.

```tsx
// frontend/app/page.tsx
<motion.div
  className="relative z-10 h-48 w-48 rounded-full bg-gradient-to-tr from-indigo-600 to-purple-600 shadow-[0_0_50px_rgba(99,102,241,0.4)]"
  animate={orbAnimation}
  transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
/>
```

- [ ] **Step 2: Update `orbAnimation` for States**
Adjust the scaling and opacity for different states to feel more "alive".

```tsx
const orbAnimation = useMemo(() => {
  switch (assistantState) {
    case "waiting":
      return { scale: [1, 1.05, 1], opacity: [0.5, 0.7, 0.5] };
    case "listening":
      return { scale: [1, 1.15, 1], opacity: [0.8, 1, 0.8] };
    case "thinking":
      return { scale: [1.1, 1.05, 1.1], rotate: [0, 360], opacity: 0.9 };
    case "speaking":
      return { scale: [1, 1.25, 1], opacity: 1 };
    default:
      return { scale: 1, opacity: 0.6 };
  }
}, [assistantState]);
```

- [ ] **Step 3: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "feat: implement high-fidelity breathing orb"
```

---

### Task 3: Glassmorphic Transcript Card

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Add the Transcript Component**
Create a floating card component that only appears during active states.

```tsx
// frontend/app/page.tsx (inside the main div)
<motion.div
  initial={{ opacity: 0, y: 40 }}
  animate={{ 
    opacity: (assistantState === "idle" || assistantState === "waiting") ? 0 : 1,
    y: (assistantState === "idle" || assistantState === "waiting") ? 40 : 0
  }}
  className="fixed bottom-12 z-20 w-[90%] max-w-2xl overflow-hidden rounded-[24px] border border-white/40 bg-white/70 p-6 shadow-2xl backdrop-blur-2xl"
>
  <p className="text-xs font-semibold uppercase tracking-widest text-muted/60 mb-2">
    {assistantState === "listening" ? "Listening..." : "Conversation"}
  </p>
  <div className="space-y-4">
    {transcript && (
      <p className="text-lg font-medium leading-tight text-text/80">{transcript}</p>
    )}
    {assistantText && (
      <p className="text-xl font-semibold leading-snug text-text">{assistantText}</p>
    )}
  </div>
</motion.div>
```

- [ ] **Step 2: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "feat: add glassmorphic transcript card"
```

---

### Task 4: Final Refinements & "Zero UI" Polish

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Hide Technical Buttons**
Wrap the debug buttons/mic controls in a hidden-by-default tray or remove them if not needed for production (keep them behind a subtle hover trigger or keybind). For now, let's make them extremely subtle at the bottom edge.

```tsx
<div className="fixed bottom-4 left-0 right-0 flex justify-center gap-4 opacity-0 transition-opacity hover:opacity-100">
  {/* Mic controls here */}
</div>
```

- [ ] **Step 2: Verify State Transitions**
Check that switching from `listening` to `thinking` to `speaking` feels smooth.

- [ ] **Step 3: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "ui: hide technical controls and polish transitions"
```
