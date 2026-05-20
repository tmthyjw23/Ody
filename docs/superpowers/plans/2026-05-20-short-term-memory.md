# Short-term Memory (Conversation Context) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enable multi-turn conversations by maintaining a sliding window of recent messages in the LLM client.

**Architecture:** Update `LLMClient` to accept a list of messages instead of just a string. Modify `RealtimeSession` to maintain a persistent `message_history` list and append new interactions. Implement a maximum history limit to prevent context window bloat.

**Tech Stack:** Python, httpx, asyncio.

---

### Task 1: Refactor LLMClient to Support Message History

**Files:**
- Modify: `backend/llm/client.py`

- [ ] **Step 1: Update `stream_response` Signature**
Modify the method to accept `messages: list[dict[str, str]]` instead of `user_text`.

```python
# backend/llm/client.py
async def stream_response(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
    # ... logic updates below ...
```

- [ ] **Step 2: Update internal streaming methods**
Update `_stream_openai_compatible` to use the provided `messages` list instead of constructing a new one from `user_text`.

```python
# backend/llm/client.py
async def _stream_openai_compatible(
    self,
    *,
    api_key: str,
    base_url: str,
    model: str,
    messages: list[dict[str, str]], # Changed parameter
    headers: dict[str, str],
) -> AsyncIterator[str]:
    payload = {
        "model": model,
        "stream": True,
        "temperature": 0.4,
        "messages": messages, # Use messages directly
    }
    # ... rest of method ...
```

- [ ] **Step 3: Update `_stream_mock_response`**
Make the mock response aware of history (optional but good for consistency).

```python
async def _stream_mock_response(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
    user_text = messages[-1]["content"] if messages else ""
    # ... rest of mock logic ...
```

- [ ] **Step 4: Commit**
```bash
git add backend/llm/client.py
git commit -m "feat(llm): refactor LLMClient to support message history"
```

---

### Task 2: Implement Persistent History in RealtimeSession

**Files:**
- Modify: `backend/realtime/session.py`

- [ ] **Step 1: Add `message_history` to `RealtimeSession`**
Initialize an empty list for history and define a limit (e.g., 10 messages).

```python
# backend/realtime/session.py
@dataclass
class RealtimeSession:
    # ... existing fields ...
    message_history: list[dict[str, str]] = field(default_factory=list)
    max_history: int = 10
```

- [ ] **Step 2: Update `_run_conversation_turn` to use history**
Modify the logic to append the new user utterance, call the refactored `llm_client`, and then append the assistant's response.

```python
# backend/realtime/session.py
async def _run_conversation_turn(self, user_text: str) -> None:
    # 1. Append user message to history
    self.message_history.append({"role": "user", "content": user_text})
    
    # 2. Keep history within limits (excluding system prompt)
    if len(self.message_history) > self.max_history:
        self.message_history = self.message_history[-self.max_history:]

    # 3. Construct full prompt for LLM
    full_messages = [
        {"role": "system", "content": settings.assistant_system_prompt}
    ] + self.message_history

    # 4. Stream response using history
    assistant_text_chunks: list[str] = []
    async for chunk in self.llm_client.stream_response(full_messages):
        # ... existing chunk handling ...
        assistant_text_chunks.append(chunk)

    # 5. Append final assistant text to history
    assistant_text = "".join(assistant_text_chunks).strip()
    if assistant_text:
        self.message_history.append({"role": "assistant", "content": assistant_text})
```

- [ ] **Step 3: Commit**
```bash
git add backend/realtime/session.py
git commit -m "feat(realtime): implement persistent message history in session"
```

---

### Task 3: Verification & Edge Cases

- [ ] **Step 1: Test multi-turn logic**
Manually verify that Ody can answer "Siapa namamu?" followed by "Apa lagi yang bisa kamu lakukan?".

- [ ] **Step 2: Verify "Interrupt" resets/handles history correctly**
Ensure that if a turn is interrupted, the partial response isn't added to history in a way that breaks context. (The `_run_conversation_turn` should already handle this if `assistant_text` only appends at the end).

- [ ] **Step 3: Final Commit**
```bash
git add backend/realtime/session.py
git commit -m "test: verify multi-turn conversation memory"
```
