# PHASE 1A IMPLEMENTATION PROMPT
# Realtime Audio Transport Foundation

You are continuing development of a JARVIS-like realtime voice AI companion.

Before implementing anything:
- read `agents.md`
- read `session.md`
- read `requirements/README.md`
- read `decisions.md`
- read `guide.md`

Respect:
- current architecture
- current project phase
- existing websocket event flow
- existing realtime orchestration design

Do NOT rewrite existing architecture unnecessarily.

---

# CURRENT PROJECT STATE

The project already has:

## Backend
- FastAPI backend
- websocket realtime endpoint
- realtime session orchestrator
- interruption handling
- streaming LLM provider layer
- websocket event envelope system

## Frontend
- Next.js frontend
- websocket client
- realtime orb UI
- assistant status rendering
- transcript rendering
- streamed response rendering

## Existing Realtime Events
- `wakeword_detected`
- `listening_started`
- `partial_transcript`
- `transcript_final`
- `llm_response_chunk`
- `tts_started`
- `tts_finished`
- `assistant_idle`
- `error`

## Existing Product Goal
Current goal is:
> make the assistant feel alive through realtime interaction.

The project is currently:
> a simulated realtime conversational assistant

Voice systems are still scaffolded.

---

# CURRENT PHASE

Current phase:
> Phase 1A — Realtime Audio Transport Foundation

The objective of this phase is ONLY:

1. capture microphone audio from browser
2. chunk microphone audio continuously
3. stream audio chunks to backend through websocket
4. validate stable realtime audio transport
5. establish backend audio buffering foundation

This phase is NOT about:
- wakeword yet
- real STT yet
- VAD yet
- TTS yet
- RAG
- memory
- agents
- automation

Do not skip ahead.

---

# IMPLEMENTATION OBJECTIVE

Implement a stable realtime microphone transport pipeline.

Target flow:

Browser Microphone
↓
MediaRecorder
↓
Small audio chunks
↓
WebSocket transport
↓
Backend receives chunks
↓
Backend audio buffer

The goal is:
> stable realtime audio transport

NOT:
> intelligent audio processing yet

---

# FRONTEND REQUIREMENTS

Implement browser microphone capture.

Use:
- `navigator.mediaDevices.getUserMedia`
- `MediaRecorder`

Do NOT use:
- WebRTC complexity
- AudioWorklets yet
- raw PCM processing yet
- unnecessary audio frameworks

Keep implementation simple and debuggable.

---

# AUDIO FORMAT

Use:
- `audio/webm`

Do NOT implement:
- raw PCM streaming
- WAV conversion
- transcoding pipelines
- compression optimization

Keep MVP implementation simple.

---

# AUDIO CHUNKING

Implement continuous chunk streaming.

Recommended chunk interval:
- 250ms to 500ms

Do not create:
- extremely small chunks
- large buffered uploads

Goal:
> near-realtime transport feel

---

# WEBSOCKET AUDIO EVENT DESIGN

Add a new websocket event:

## Frontend → Backend

Event:
```json
{
  "type": "audio_chunk",
  "payload": {
    "chunk": "<binary or base64 audio chunk>"
  }
}

---

# Documentation Requirements

After implementation:
- update `session.md`
- update `guide.md`
- update `requirements/README.md` if setup changes
- update `decisions.md` if architecture decisions changed

---

# guide.md Requirements

The implementation must include beginner-friendly operational guidance.

After implementing new functionality:
- explain how to run it
- explain how to test it
- explain expected behavior
- explain known limitations
- explain troubleshooting steps

Assume the reader:
> is a beginner learning realtime AI engineering.

Documentation must:
- use simple language
- avoid unnecessary jargon
- explain expected outputs clearly
- explain success conditions clearly

---

# Beginner Experience Priority

Prioritize:
- easy setup
- easy testing
- understandable debugging
- visible progress

The project should feel:
> approachable to beginners

not:
> intimidating engineering infrastructure

---

# Important Documentation Principle

A feature is NOT considered complete unless:
1. implementation works
2. testing flow is explained
3. beginner setup is documented
4. troubleshooting guidance exists

Documentation is part of implementation.