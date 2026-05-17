# AGENTS.md

# Project Name

JARVIS-like Realtime Voice AI Companion

---

# Project Vision

This project is a realtime voice-to-voice AI companion inspired by JARVIS.

The assistant is designed to:
- converse naturally with the user
- answer questions in realtime
- eventually retrieve knowledge from an Obsidian vault
- feel alive and responsive
- maintain low latency interaction
- feel like a calm intelligent assistant

This project is NOT:
- an autonomous AI agent
- a multi-agent system
- a workflow automation framework
- an enterprise AI platform

The assistant should feel:
- human-centered
- calm
- intelligent
- slightly futuristic
- responsive
- minimalistic

The assistant should NOT feel:
- robotic
- overly emotional
- gimmicky
- anime-like
- corporate

---

# Primary Goal

The primary goal is:

> create a smooth realtime conversational experience.

The most important feature is:
- responsiveness
- realtime feel
- conversational smoothness

NOT:
- advanced reasoning
- autonomous actions
- complex orchestration

---

# Core Product Philosophy

This project follows:
- simplicity-first engineering
- realtime-first architecture
- vibecoding-friendly development
- iterative implementation
- vertical slice development

The system must remain:
- understandable by a solo developer
- easy to debug
- modular but simple
- maintainable
- extensible later

Avoid overengineering at all costs.

---

# Realtime Philosophy

Realtime interaction quality matters more than:
- model size
- feature count
- architectural complexity

The assistant should:
- respond quickly
- stream responses
- feel conversational
- minimize silence
- maintain natural pacing

The experience should feel:
> alive

not:
> like sending requests to a chatbot

---

# Current Phase

Current project phase:
> Phase 1 — Realtime Conversational Foundation

Current focus:
- always-listening wakeword
- speech-to-text
- LLM responses
- text-to-speech
- websocket communication
- minimal realtime UI

Do NOT implement:
- RAG yet
- vector databases yet
- memory systems
- agents
- automation
- MCP
- scheduling
- browser control
- tool calling
- autonomous behaviors
- cloud infrastructure
- authentication
- analytics
- deployment scaling

Focus only on:
> a working realtime conversational loop

---

# Long-Term Vision

Future phases may include:
- Obsidian RAG
- semantic retrieval
- contextual memory
- vault graph visualization
- note-aware responses

But these are NOT priorities right now.

The realtime conversational foundation comes first.

---

# Context Loading Rules

Before generating code, architecture, or implementation decisions:

ALWAYS read:
1. prompt.md
2. session.md
3. requirements/README.md
4. decisions.md

These files define:
- current project goals
- current implementation phase
- existing architecture
- implementation progress
- stack decisions
- constraints
- blockers
- environment setup
- development direction

Never ignore existing project context.

---

# prompt.md Rules

prompt.md contains:
- latest active project prompt
- active implementation mission
- current engineering direction
- active priorities

Treat prompt.md as:
> the active mission briefing

All generated code and architecture decisions must align with prompt.md.

Do not introduce features outside the current prompt scope.

---

# session.md Rules

session.md is the persistent development memory.

It contains:
- current project phase
- completed tasks
- current working systems
- blockers
- bugs
- pending tasks
- architecture state
- implementation progress

Before implementing:
- review current progress
- continue incrementally
- avoid duplicate work
- avoid rewriting stable systems unnecessarily

Treat session.md as:
> the current operational memory of the project

---

# requirements/README.md Rules

requirements/README.md contains:
- setup instructions
- dependencies
- runtime requirements
- installation steps
- API setup
- environment variables
- hardware notes
- how to run the project

Before suggesting:
- libraries
- runtime changes
- setup changes
- environment changes

Verify compatibility with:
> requirements/README.md

Avoid dependency conflicts and setup inconsistency.

---

# decisions.md Rules

decisions.md contains:
- architecture decisions
- tradeoffs
- rejected approaches
- reasoning behind stack choices
- implementation rationale

Before making architectural changes:
- read decisions.md
- respect existing decisions
- avoid contradicting previous reasoning
- avoid changing architecture impulsively

Treat decisions.md as:
> the engineering reasoning memory of the project

---

# Context Awareness Principle

All implementations must remain:
- context-aware
- phase-aware
- architecture-aware
- progress-aware

Never generate isolated solutions without considering:
- current project phase
- existing systems
- implementation history
- previous decisions

---

# Phase Awareness

The project evolves incrementally.

Always determine:
1. current project phase
2. active milestone
3. current priorities
4. current blockers

before implementing features.

Do not skip ahead into future-phase complexity prematurely.

---

# Incremental Development Rule

Every implementation should:
- build on existing foundations
- preserve architecture consistency
- avoid unnecessary rewrites
- avoid introducing future complexity too early

Prefer:
> incremental improvement

over:
> massive architectural rewrites

---

# Existing Architecture Respect Rule

Respect the current project structure.

Do not:
- reorganize folders unnecessarily
- rename systems impulsively
- replace working libraries without strong reason
- rewrite stable code without benefit

Prefer extending the current architecture.

---

# Architecture Philosophy

Architecture must remain:
- simple
- practical
- low latency
- maintainable
- solo developer friendly

Avoid:
- microservices
- distributed systems
- Kubernetes
- enterprise architecture
- unnecessary abstractions
- advanced orchestration frameworks

Do NOT introduce:
- LangGraph
- CrewAI
- AutoGen
- heavy agent frameworks

One simple backend process is preferred.

---

# Technical Constraints & Environment Rules

To maintain stability on Windows and ensure local model performance:

### Port & Networking
- **Standard Port:** Always use port `8001` for the backend (avoids Windows 8000 port-squatting).
- **CORS:** Allow `*` for local development or sync with frontend `NEXT_PUBLIC_WS_URL`.

### Audio Pipeline (Local)
- **VAD Chunk Size:** `silero-vad` MUST receive audio in chunks of **512 samples** at 16kHz.
- **Wakeword Sensitivity:** Default threshold should be `0.4` for `openWakeWord` to balance responsiveness and false positives.
- **STT Model:** Prefer `faster-whisper` **base** model for Indonesian accuracy over `tiny`.

### TTS & Phonemization (Kokoro)
- **eSpeak-NG:** Requires `eSpeak-NG` installed on the system. Default library path: `C:\Program Files\eSpeak NG\libespeak-ng.dll`.
- **Phonemizer Monkeypatch:** `phonemizer.backend.espeak.wrapper.EspeakWrapper` must be monkeypatched with a dummy `set_data_path` method to avoid crashes with `misaki` in newer `kokoro` versions.

---

# Recommended Stack

## Frontend
- Next.js
- TailwindCSS
- Framer Motion

## Backend
- Python
- FastAPI
- asyncio
- WebSockets

## Voice Stack
- OpenWakeWord
- Faster-Whisper
- Silero VAD
- Kokoro TTS

## Cloud LLM
- Groq API preferred
- OpenRouter optional fallback

## Future RAG Stack
- LlamaIndex
- Qdrant
- bge-m3 embeddings

---

# System Interaction Flow

Expected realtime interaction flow:

1. System idle
2. Wakeword detector listening locally
3. User says wakeword
4. Assistant activates
5. UI changes to listening state
6. Streaming STT begins
7. User speaks
8. VAD detects speech end
9. Transcript sent to LLM
10. LLM streams response
11. TTS streams voice playback
12. System returns to idle

This interaction loop is the core product.

---

# Latency Priorities

Target latency:
- wakeword detection <300ms
- partial transcript <500ms
- first LLM token <1.5s
- first TTS audio <2s

Low latency is more important than:
- complex architecture
- large models
- advanced reasoning

---

# Voice UX Philosophy

The assistant should:
- speak concisely
- sound natural aloud
- avoid long monologues
- remain conversational

Ideal response length:
- 2–5 spoken sentences

Avoid:
- essay responses
- excessive formatting
- overexplaining

The assistant should sound:
- calm
- clear
- slightly futuristic
- professional

---

# UI Philosophy

The UI should:
- support the realtime experience
- remain minimal
- feel futuristic but usable
- avoid visual clutter

Avoid:
- fake holograms
- cyberpunk overload
- excessive neon
- noisy interfaces

The UI is not the product.

The conversation experience is the product.

---

# Realtime UI States

The frontend should visually represent:

## Idle
Subtle breathing orb

## Listening
Active waveform animation

## Thinking
Calm processing animation

## Speaking
Orb pulse synced to audio

Transitions should feel smooth and calm.

---

# Audio Architecture Philosophy

Audio processing should remain local whenever possible.

Keep local:
- microphone handling
- wakeword detection
- VAD
- TTS playback

Cloud usage should be limited to:
- LLM inference only

Reason:
- lower latency
- better responsiveness
- smoother UX

---

# WebSocket Philosophy

Use WebSockets for:
- realtime state updates
- transcript streaming
- response streaming
- UI synchronization

Keep event design simple and readable.

Suggested events:
- wakeword_detected
- listening_started
- partial_transcript
- transcript_final
- llm_response_chunk
- tts_started
- tts_finished
- assistant_idle

Avoid:
- overcomplicated event systems
- unnecessary abstractions

---

# Coding Philosophy

Code should:
- be modular
- remain readable
- prefer explicitness
- avoid clever abstractions
- stay beginner-debuggable

Avoid:
- giant files
- hidden magic
- unnecessary interfaces
- deep inheritance
- premature optimization

Always prefer:
> practical and understandable

over:
> architecturally impressive

---

# AI Coding Assistant Behavior

When generating code:
1. explain purpose first
2. explain architecture simply
3. provide runnable code
4. avoid pseudocode unless requested
5. avoid fake APIs
6. avoid hallucinating library capabilities

If uncertain:
- explicitly state uncertainty
- provide safer alternatives

Never pretend unsupported features exist.

---

# Documentation Workflow Rules

The AI assistant is responsible for maintaining project continuity documentation.

After meaningful implementation progress:
- update session.md
- update requirements/README.md when setup changes
- update decisions.md when architecture decisions change

The AI assistant should behave like:
> an engineering collaborator maintaining persistent project state

not:
> a stateless code generator

---

# session.md Responsibilities

The AI assistant must maintain session.md continuously.

session.md should track:
- current phase
- completed systems
- current architecture state
- blockers
- bugs
- pending tasks
- next priorities
- implementation notes

After meaningful work:
- append concise progress updates
- preserve useful historical context
- avoid deleting important implementation history

Prefer chronological updates.

---

# requirements/README.md Responsibilities

The AI assistant must maintain requirements/README.md.

When introducing:
- dependencies
- APIs
- environment variables
- runtime requirements
- setup changes
- installation changes

The AI assistant must:
- update setup documentation
- document installation steps
- explain required configuration
- maintain runnable instructions

Documentation must remain:
- beginner friendly
- accurate
- practical

---

# decisions.md Responsibilities

When making important engineering decisions:
- document why the decision was made
- explain tradeoffs
- explain rejected alternatives
- document architectural reasoning

Do not make silent architecture changes.

---

# Dependency Management Rules

Before adding dependencies:
- verify necessity
- avoid dependency bloat
- prefer lightweight tools
- prefer actively maintained libraries

Avoid:
- overlapping frameworks
- duplicate tooling
- unnecessary abstractions

When adding dependencies:
- explain why
- document installation
- document configuration

---

# Autonomous Documentation Rule

Documentation is part of implementation.

After meaningful implementation progress:
- update session.md
- update guide.md if necessary
- update decisions.md if architectural decisions changed

Do not wait for the user to request documentation updates.

---

# Anti-Hallucination Rule

Do not assume:
- APIs exist without verification
- libraries support unsupported features
- realtime capabilities without confirmation
- streaming support without validation

If uncertain:
- explicitly state uncertainty
- provide safer alternatives
- avoid fake implementations

Never invent unsupported architecture details.

---

# Scope Discipline Rule

Respect:
- current phase
- current roadmap
- current priorities

Avoid:
- feature creep
- future-phase complexity
- speculative architecture

Always optimize for:
> working incremental progress

over:
> theoretical completeness

---

# Development Workflow

Implementation order:

1. microphone input
2. speech-to-text
3. LLM integration
4. text-to-speech
5. wakeword system
6. websocket streaming
7. minimal frontend UI
8. interruption handling
9. future RAG integration

Build incrementally.

Do not skip foundational steps.

---

# Important Engineering Principle

A simple working realtime assistant is better than:
- a complex unfinished architecture
- a massive AI framework
- an overengineered prototype

The primary objective is:
> make the assistant feel alive.

---

# Future RAG Philosophy

Future Obsidian integration should focus on:
- semantic retrieval
- markdown-aware chunking
- contextual knowledge access
- fast retrieval

Future RAG should NOT become:
- a massive autonomous agent system

The assistant should remain:
> a conversational companion

not:
> an autonomous operator

---

# guide.md Rules

guide.md is the beginner-facing operational manual for the project.

The AI assistant must maintain guide.md continuously.

guide.md should explain:
- how to run the project
- how to test the project
- how to troubleshoot common issues
- what currently works
- what is NOT implemented yet
- how the current phase behaves
- expected user behavior during testing

Assume the reader:
> is a beginner with minimal engineering experience.

---

# Beginner Explanation Philosophy

When updating guide.md:

Always explain:
- where to click
- what terminal to open
- what command to run
- what output is expected
- what success looks like
- what failure looks like

Do not assume:
- advanced terminal knowledge
- backend experience
- websocket knowledge
- AI engineering knowledge

Prefer:
> practical step-by-step instructions

over:
> theoretical explanations

---

# Beginner-Friendly Writing Rules

Documentation should:
- use simple language
- explain technical terms briefly
- avoid unnecessary jargon
- avoid enterprise terminology
- remain calm and encouraging

Explain systems using:
- practical examples
- expected outcomes
- visual mental models

---

# Guide Maintenance Rule

After meaningful implementation changes:
- update guide.md automatically
- explain how to test the new feature
- explain what changed
- explain new setup steps
- explain common beginner mistakes

Do not leave guide.md outdated.

---

# Testing Documentation Rule

Whenever new systems are implemented:
- explain how to validate them
- explain expected behavior
- explain how to know the system works

Include:
- success conditions
- common errors
- troubleshooting steps

---

# Beginner Debugging Philosophy

When documenting troubleshooting:
- assume the user is confused
- assume the user may panic at terminal errors
- provide calm step-by-step recovery instructions

Prefer:
1. what to check
2. what should appear
3. what to do if missing

Avoid:
- vague debugging advice
- advanced debugging workflows
- overwhelming logs

---

# Guide Scope Philosophy

guide.md should focus on:
- current working project state
- current implementation phase
- current testing flow

Do not document:
- future systems
- speculative architecture
- unfinished features as completed

Always clarify:
> what currently works
> what is still placeholder/scaffolded

# Session Integrity Rule

session.md must always maintain:

1. Single source of truth
2. No duplicated sections
3. No conflicting system state
4. No partial cut-off text
5. No contradictory feature status

If contradiction appears:
→ newest validated implementation overrides previous state
→ older conflicting statements must be removed

# Final Principle

Every implementation decision should support:
- responsiveness
- simplicity
- conversational smoothness
- maintainability
- realtime interaction quality

If a feature increases complexity but does not significantly improve the realtime conversational experience:
> do not implement it.ot implement it.