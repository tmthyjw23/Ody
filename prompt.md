# PHASE 1C IMPLEMENTATION PROMPT
# Voice Output + Full Voice Loop Closure (TTS Integration)

You are continuing development of a JARVIS-like realtime voice AI companion.

Before implementing anything:
- read `agents.md`
- read `session.md`
- read `backend/requirements.txt`
- read `decisions.md`
- understand current Phase 1B state

Do NOT refactor existing architecture unless absolutely necessary.

---

# CURRENT PROJECT STATE

The system currently has:

## Working Features
- Microphone audio transport (browser → backend)
- Realtime STT using faster-whisper
- Partial + final transcription streaming
- LLM streaming response (Groq/OpenRouter/mock)
- WebSocket realtime orchestration
- Interrupt handling system
- Frontend realtime UI (orb + transcript + assistant stream)

## Current System Behavior

System currently behaves like:

> User speaks → system transcribes → AI responds in TEXT only

There is NO voice output yet.

---

# CURRENT GAP

Missing critical component:

> Text-to-Speech (TTS) + audio playback loop

Without TTS, system is NOT a full voice assistant.

---

# PHASE OBJECTIVE

Phase 1C goal:

> Convert AI text responses into natural spoken audio and complete voice-to-voice loop.

---

# TARGET FINAL FLOW (END OF PHASE)

Full system loop must become:

1. User speaks into microphone
2. Audio streamed to backend
3. STT generates partial + final transcript
4. Transcript sent to LLM
5. LLM streams response
6. TTS converts response into speech
7. Audio is played in frontend in realtime
8. System returns to idle state

Result:

> true voice-to-voice conversational assistant (no typing required)

---

# TTS REQUIREMENTS

Implement Text-to-Speech system.

## Backend Responsibilities

Add TTS engine (Kokoro or equivalent):

- Convert LLM response text → audio
- Support streaming or chunked generation (preferred later)
- Initially allow simple full-audio generation (MVP)

Do NOT over-engineer streaming TTS in first iteration.

---

## Recommended TTS Approach (MVP FIRST)

Start with:

- generate full audio from final LLM response
- send audio blob/file to frontend
- frontend plays audio

Avoid:
- real-time phoneme streaming
- complex audio synthesis pipelines
- GPU optimization layers

Keep it simple and stable first.

---

# FRONTEND REQUIREMENTS

Frontend must:

1. Receive TTS audio from backend
2. Play audio automatically when received
3. Sync UI state:
   - `tts_started`
   - `tts_finished`

4. Ensure audio playback does not block UI

Optional:
- simple audio buffering indicator
- mute toggle

---

# WEBSOCKET EXTENSIONS

Add new events:

## Backend → Frontend

```json
{
  "type": "tts_started"
}