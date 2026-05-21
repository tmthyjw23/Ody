# Ody Atmospheric SFX & Personality Tuning Design Spec

**Goal:** Enhance the "Zero UI" immersion by adding a dynamic, procedural ambient audio layer and sharpening Ody's personality into a "Silent Professional".

**Architecture:**
1. **Frontend Ambient Engine:** A dedicated Web Audio API controller in `frontend/app/page.tsx` that manages an `OscillatorNode` and `GainNode`. 
   - **Idle/Waiting State:** A deep, low-frequency sine wave (40Hz) with a "breathing" gain cycle (slow LFO).
   - **Thinking State:** Frequency shifts to 60Hz with a subtle "data-pulse" (square wave LFO at low gain) to indicate processing.
   - **Listening State:** Ambient layer dims slightly to prioritize mic input and VAD.
2. **Personality Tuning:** Update `backend/config.py` (or the system prompt) to define the "Silent Professional" persona.
   - **Characteristics:** Precise, efficient, proactive, and calm.
   - **Language:** Avoids conversational filler (e.g., "Sure, I can help with that"). Uses concise confirmations.

**Data Flow:**
1. `assistantState` changes in React.
2. `AmbientController` (new ref/component logic) updates oscillator parameters (frequency, gain, modulation) in real-time.
3. Backend receives the updated `system_prompt` from settings during LLM calls.

**Error Handling:**
- Web Audio context must be resumed on user interaction (handled by current "Start Mic" flow).
- Fail-safe: Ambient layer should never exceed -30dB to ensure it doesn't interfere with TTS.

**Testing:**
- Visual/Audio verification: Ensure "hum" starts when session begins.
- Personality check: Verify LLM responses are concise and follow the new style.
