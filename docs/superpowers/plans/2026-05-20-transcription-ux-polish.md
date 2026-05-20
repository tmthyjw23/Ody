# Transcription UX Polish Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Improve the transcription UX by showing a "Say something..." placeholder when listening and ensuring the transcript card is visible during active states.

**Architecture:** Update the frontend React component's conditional rendering and visibility logic to handle empty transcripts gracefully and maintain card presence during conversation.

**Tech Stack:** React, Framer Motion, Tailwind CSS

---

### Task 1: Update Transcript Card Visibility and Placeholder

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Refine visibility logic**
Update the `animate` prop of the transcript card container to remain visible when the state is `listening`, `thinking`, or `speaking`.

- [ ] **Step 2: Add "Say something..." placeholder**
Update the transcript display logic to show "Say something..." when `assistantState === "listening"` and `transcript` is empty.

```tsx
// frontend/app/page.tsx modification
// Around line 300
<motion.div
  initial={{ opacity: 0, y: 40 }}
  animate={{ 
    opacity: (assistantState === "listening" || assistantState === "thinking" || assistantState === "speaking") ? 1 : 0,
    y: (assistantState === "listening" || assistantState === "thinking" || assistantState === "speaking") ? 0 : 40
  }}
  className="fixed bottom-12 left-1/2 z-20 w-[90%] max-w-2xl -translate-x-1/2 overflow-hidden rounded-[24px] border border-white/40 bg-white/70 p-6 shadow-2xl backdrop-blur-2xl"
>
  <p className="text-xs font-semibold uppercase tracking-widest text-muted/60 mb-2">
    {assistantState === "listening" ? "Listening..." : "Conversation"}
  </p>
  <div className="space-y-4">
    <p className="text-lg font-medium leading-tight text-text/80">
      {transcript || (assistantState === "listening" ? "Say something..." : "")}
    </p>
    {assistantText && (
      <p className="text-xl font-semibold leading-snug text-text">{assistantText}</p>
    )}
  </div>
</motion.div>
```

- [ ] **Step 3: Verify syntax and basic rendering**
Ensure the code compiles and the logic correctly handles the states.

- [ ] **Step 4: Commit**
```bash
git add frontend/app/page.tsx
git commit -m "ui: polish transcript card visibility and placeholders"
```
