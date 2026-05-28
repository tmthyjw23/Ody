# Ody ↔ Obsidian RAG Architecture

## Vision

Transform Ody from:

> "AI that can talk"

into:

> "AI that understands and lives inside the user's knowledge ecosystem."

The goal is NOT to build:
- a markdown search engine
- a document chatbot
- a generic retrieval assistant

The goal IS to build:
- a realtime conversational companion
- deeply connected to the user's Obsidian vault
- with memory-like semantic retrieval

---

# Core Design Philosophy

## Presence First, Intelligence Second

Realtime conversational feel must remain the highest priority.

RAG should:
- support conversation
- enhance memory
- inject relevant knowledge

RAG should NOT:
- dominate prompts
- overload context windows
- destroy conversational latency

---

# High-Level System Architecture

```text
User Voice
   ↓
Wakeword + VAD
   ↓
STT
   ↓
Conversation State Machine
   ↓
Intent Layer
   ↓
RAG Orchestrator
   ↓
Obsidian Retrieval
   ↓
Context Injection
   ↓
LLM Reasoning
   ↓
TTS
   ↓
Voice Response
```

---

# Architecture Principles

## Rule 1 — Voice Experience Comes First

Voice responsiveness is more important than retrieval completeness.

Prefer:
- fast response
- smaller context
- conversational flow

Over:
- giant prompts
- excessive retrieval
- high latency

---

## Rule 2 — Vault Is Memory, Not Prompt Dump

Do NOT inject entire notes.

Only retrieve:
- relevant chunks
- semantically related context
- minimal useful memory

---

## Rule 3 — Retrieval Must Be Async

RAG retrieval should NEVER block:
- wakeword
- audio transport
- TTS playback
- realtime UI updates

All retrieval should run asynchronously with timeouts.

---

# Phase 2A — Vault Ingestion System

## Objective

Read and index Obsidian markdown vault locally.

---

## Vault Source

Example:

```text
D:/ObsidianVault
```

Path should be configurable.

---

## Supported Files

Only ingest:

```text
*.md
```

---

## Ignored Directories

```text
.obsidian/
trash/
templates/
attachments/
node_modules/
```

---

# Phase 2B — Markdown Parsing

## Objective

Convert markdown files into structured semantic chunks.

---

## Extracted Elements

| Element | Purpose |
|---|---|
| title | semantic identity |
| headings | structure |
| paragraphs | retrieval |
| wikilinks | relationship graph |
| tags | metadata |
| frontmatter | metadata |
| code blocks | optional |

---

## Example Parsed Structure

```json
{
  "note": "HermesAgent",
  "path": "AI/HermesAgent.md",
  "chunk_id": "hermes_001",
  "content": "Realtime orchestration layer...",
  "tags": ["ai", "agent"],
  "links": ["OpenClaw", "RAG"],
  "heading": "Architecture"
}
```

---

# Phase 2C — Chunking Strategy

## Objective

Create retrieval-friendly semantic chunks.

---

## Recommended Chunking

Chunk by:
- heading
- section
- paragraph groups

Avoid:
- whole-note chunking
- arbitrary token slicing

---

## Recommended Chunk Size

```text
300–800 tokens
```

This balances:
- semantic meaning
- retrieval quality
- realtime latency

---

# Phase 2D — Embedding System

## Objective

Convert chunks into vector embeddings.

---

# Recommended Embedding Runtime

## Local Embeddings via Ollama

Recommended model:

```text
nomic-embed-text
```

Advantages:
- free
- local
- low latency
- privacy-friendly
- easy integration

---

## Embedding Flow

```text
Markdown Chunk
   ↓
Embedding Model
   ↓
Vector
   ↓
Vector Database
```

---

# Phase 2E — Vector Database

## Recommended Options

### Option A — FAISS
Simple and lightweight.

### Option B — ChromaDB (Recommended)
Better developer experience and metadata support.

---

# Recommended Choice

Use:

```text
ChromaDB
```

Reason:
- persistent storage
- metadata filtering
- beginner-friendly
- good local development workflow

---

# Phase 2F — Retrieval Orchestrator

## Objective

Retrieve only relevant knowledge for the current conversation.

---

# Retrieval Flow

```text
User Query
   ↓
Query Embedding
   ↓
Semantic Search
   ↓
Top-K Retrieval
   ↓
Context Assembly
   ↓
LLM
```

---

# Retrieval Rules

## NEVER:

```text
Inject entire vault into prompt
```

## ALWAYS:

Retrieve:
- top 3–5 chunks
- semantically related notes
- lightweight context only

---

# Phase 2G — Context Injection

## Objective

Inject retrieved knowledge naturally into the LLM context.

---

# WRONG APPROACH

```text
Here are 50 notes from the vault...
```

---

# CORRECT APPROACH

```text
Relevant memory retrieved from user's vault:

[1] ...
[2] ...
[3] ...

Use these memories naturally if relevant.
```

---

# Phase 2H — Obsidian Knowledge Graph

## Objective

Leverage Obsidian wikilinks as semantic relationships.

---

# Example

```text
HermesAgent
 ↔ OpenClaw
 ↔ MCP
 ↔ GenUI
 ↔ RAG
```

---

# Why This Matters

This enables:
- associative memory
- semantic relationships
- concept linking
- knowledge continuity

Eventually Ody may:
- understand idea relationships
- recall connected concepts
- behave more like a cognitive companion

---

# Memory Layer Architecture

## Tier 1 — Short-Term Memory

Current conversation context.

Already implemented.

---

## Tier 2 — Working Memory

Recently retrieved relevant notes.

Temporary semantic context.

---

## Tier 3 — Long-Term Memory

Full vault embeddings and semantic graph.

Persistent knowledge system.

---

# Future Conversational Retrieval Flow

```text
Wakeword
   ↓
Conversation Starts
   ↓
User Asks Question
   ↓
Intent Detection
   ↓
Need Vault Retrieval?
   ↓ YES
Semantic Retrieval
   ↓
Context Injection
   ↓
LLM Reasoning
   ↓
Natural Voice Response
```

---

# Important Performance Constraints

## Constraint 1

RAG must NEVER break realtime responsiveness.

---

## Constraint 2

Voice loop stability is more important than retrieval completeness.

---

## Constraint 3

Retrieval should degrade gracefully.

If retrieval fails:
- assistant should still respond naturally
- conversation should not freeze

---

# Long-Term Vision

Ody eventually becomes:

- a conversational cognitive layer
- connected to the user's knowledge ecosystem
- capable of semantic recall
- capable of associative understanding

NOT:
- a document search bot
- a markdown QA tool
- a retrieval dashboard

---

# Final Mental Model

Ody should feel like:

> "An intelligent conversational presence living inside the user's knowledge universe."

NOT:

> "An AI that searches markdown files."