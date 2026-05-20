# Design Spec: Hermes UI/UX - The Floating Essence
**Date:** 2026-05-20
**Topic:** UI/UX Redesign
**Status:** Approved

## 1. Vision & Goals
Transform the current functional dashboard into a high-fidelity, minimalist "Zero UI" experience. The interface should feel like a living entity (Hermes) rather than a technical application, focusing on presence, fluid movement, and contextual clarity.

## 2. Visual Identity (Clean Minimalism)
- **Background:** Solid `#F9FAFB` (Off-white) with an optional, extremely subtle mesh gradient in the corners to add depth.
- **The Orb:** The central character. A high-fidelity radial gradient (`Indigo-600` to `Purple-600`) with a soft glow (`box-shadow`) and constant "breathing" animation.
- **Materials:** Extensive use of `backdrop-filter: blur(12px)` for all floating elements to create a premium "Glassmorphic" feel.
- **Typography:** Sans-serif (Inter or system fonts), clean, high tracking for headers, muted colors for secondary information.

## 3. Component Architecture
### 3.1 The Stage
- **Layout:** A full-viewport flex container centering the Orb.
- **Isolation:** No sidebars, headers, or persistent footers. All interactive elements are contextual.

### 3.2 The Floating Transcript Card
- **Position:** Floating 24px from the bottom edge, centered horizontally.
- **Sizing:** Responsive width (80% of viewport, capped at 600px).
- **Style:** 
    - `background: rgba(255, 255, 255, 0.7)`
    - `backdrop-filter: blur(16px)`
    - `border: 1px solid rgba(255, 255, 255, 0.3)`
    - `border-radius: 20px`
    - `padding: 16px 24px`
- **Behavior:** 
    - **Initial:** Hidden (Opacity 0, Transform: translateY(20px)).
    - **Active:** Slides up and fades in when `listening` starts.
    - **Idle:** Fades out and slides down after 5s of `assistant_idle` state.

## 4. Interaction States & Transitions
- **IDLE/WAITING:** 
    - Just the Orb breathing slowly.
    - Everything else hidden.
- **LISTENING:** 
    - Orb pulses rhythmically.
    - Transcript card appears with "Listening..." placeholder or partial transcript.
- **THINKING:** 
    - Orb expansion/contraction or a subtle swirling effect.
    - Transcript card displays the final user transcript.
- **SPEAKING:** 
    - Orb pulses in sync with audio amplitude (if available) or a consistent energetic pulse.
    - Transcript card displays the assistant's streaming response.
- **ERROR:**
    - Orb turns to a muted red/amber tone.
    - Small error toast appears above the transcript card.

## 5. Technical Implementation Notes
- **Animation Engine:** Framer Motion (already in project).
- **Styling:** TailwindCSS (already in project) supplemented with custom Vanilla CSS for glassmorphism.
- **State Coupling:** Direct mapping from existing `assistantState` to visual variants.

## 6. Success Criteria
- [ ] User can interact fully without seeing any "technical" UI elements (buttons, inputs) by default.
- [ ] Transitions between states feel fluid (no sudden jumps).
- [ ] Transcript card is readable but unobtrusive.
