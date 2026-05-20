# Design Spec: Audio Visualizer Sync - The Pulsing Halo
**Date:** 2026-05-20
**Topic:** Audio Visualization
**Status:** Approved

## 1. Vision
Enhance Ody's "presence" by providing real-time visual feedback that mirrors the energy of the conversation. The UI should physically react to both the user's voice and Ody's responses, creating a seamless, life-like interaction.

## 2. Component Design (The Pulsing Halo)
The visualizer consists of two main interactive layers:

### 2.1 The Core (Pulsing Orb)
- **Base:** The existing `motion.div` Orb.
- **Behavior:** The `scale` property is driven by the **Volume (RMS)** of the active audio stream.
- **Scaling Range:** 
    - Min: 1.0 (Silence)
    - Max: 1.3 (Loud speech)
- **Smoothing:** Use a spring animation or low-pass filter to prevent jittery scaling.

### 2.2 The Halo (Circular Waveform)
- **Shape:** An SVG `<path>` element forming a circle surrounding the Orb.
- **Behavior:** The circle's radius at various points fluctuates based on **Frequency Data** (FFT) from the audio analyzer.
- **Style:** 
    - Stroke: `var(--accent)` (Indigo-600)
    - Width: 1.5px
    - Opacity: 0.6 when active, 0 when idle/waiting.
    - Glow: Subtle neon glow using `drop-shadow`.

## 3. Technical Architecture
### 3.1 Web Audio API Integration
- **AnalyserNode:** A single `AnalyserNode` will be used as the central source of truth for visual data.
- **Input Sources:**
    - **Microphone:** When `assistantState` is `listening`, the mic stream is connected to the analyzer.
    - **TTS Player:** When `assistantState` is `speaking`, the audio from the TTS `Audio` object is routed through the analyzer.
- **Data Extraction:** 
    - `getByteFrequencyData` for the Halo visualization.
    - Calculate RMS (Root Mean Square) from `getByteTimeDomainData` for the Core pulse.

### 3.2 Animation Loop
- Use `requestAnimationFrame` or a dedicated hook to extract audio data at 60fps.
- Map the FFT bins to the circular path using trigonometry: 
    - `x = (radius + amplitude) * cos(angle)`
    - `y = (radius + amplitude) * sin(angle)`

## 4. Interaction States
- **IDLE/WAITING:** 
    - Orb: Default slow breathing (CSS animation).
    - Halo: Hidden (Opacity 0).
- **LISTENING:** 
    - Orb: Pulsing based on User volume.
    - Halo: Reacting to User frequency.
- **THINKING:** 
    - Orb: Gentle rotation/swirl (independent of audio).
    - Halo: Faint, slow ripple.
- **SPEAKING:** 
    - Orb: Pulsing based on Ody's volume.
    - Halo: Reacting to Ody's frequency.

## 5. Success Criteria
- [ ] Visualizer reacts with <50ms latency to audio.
- [ ] Movement feels fluid and "organic" rather than robotic.
- [ ] No significant performance impact on the browser main thread.
