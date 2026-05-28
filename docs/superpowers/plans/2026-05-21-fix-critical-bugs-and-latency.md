# Fix Critical Bugs and Latency Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix the infinite conversational loop, VAD Engine initialization crash, and Kokoro TTS latency by implementing sentence-level TTS streaming and frontend audio queuing.

**Architecture:** Use a background TTS worker queue on the backend to synthesize sentences in parallel with LLM generation, stream audio segments, and implement a sequential audio queue on the frontend to play them back in order. Maintain state tracking using a wakeword acknowledgment flag to prevent infinite active listening loop.

**Tech Stack:** Python, asyncio, FastAPI, WebSockets, Next.js, Web Audio API.

---

## User Review Required

> [!IMPORTANT]
> This plan introduces a new WebSocket message type `tts_stream_end` to signal the end of sentence-by-sentence TTS audio chunks. The frontend will transition state and reply with `tts_finished` only when the last audio segment has finished playing. This represents a minor state-machine change but preserves complete backward compatibility for immediate responses like "Yes, Sir".

## Open Questions

None. All issues have been traced and verified via local reproduction scripts.

## Proposed Changes

---

### Task 1: Fix Bug B (VAD Engine Uninitialized Buffer)

**Files:**
- Modify: `backend/audio/vad.py`
- Test: [test_vad.py](file:///C:/Users/ASUS/.gemini/antigravity/brain/030b6dd3-e637-4841-bf70-099e6e3358c9/scratch/test_vad.py)

- [ ] **Step 1: Run verification script to confirm it fails**
  Run: `.\backend\.venv\Scripts\python.exe C:\Users\ASUS\.gemini\antigravity\brain\030b6dd3-e637-4841-bf70-099e6e3358c9\scratch\test_vad.py`
  Expected: FAIL with `AttributeError: 'VADEngine' object has no attribute '_residual_buffer'`

- [ ] **Step 2: Modify `backend/audio/vad.py`**
  Add `self._residual_buffer` initialization inside `VADEngine.__init__`.
  
  ```python
  # backend/audio/vad.py:L27
  self.speech_end_threshold = 10
  self._residual_buffer = np.zeros(0, dtype=np.float32) # Add this line
  ```

- [ ] **Step 3: Run verification script to confirm it passes**
  Run: `.\backend\.venv\Scripts\python.exe C:\Users\ASUS\.gemini\antigravity\brain\030b6dd3-e637-4841-bf70-099e6e3358c9\scratch\test_vad.py`
  Expected: PASS

- [ ] **Step 4: Commit changes**
  Run:
  ```bash
  git add backend/audio/vad.py
  git commit -m "fix: initialize residual buffer in VADEngine constructor"
  ```

---

### Task 2: Fix Bug A (Session Loop State Transition)

**Files:**
- Modify: `backend/realtime/session.py`
- Test: [test_session_loop.py](file:///C:/Users/ASUS/.gemini/antigravity/brain/030b6dd3-e637-4841-bf70-099e6e3358c9/scratch/test_session_loop.py)

- [ ] **Step 1: Run verification script to confirm it fails**
  Run: `.\backend\.venv\Scripts\python.exe C:\Users\ASUS\.gemini\antigravity\brain\030b6dd3-e637-4841-bf70-099e6e3358c9\scratch\test_session_loop.py`
  Expected: FAIL with `AssertionError: Bug present! Transited to: active_listening`

- [ ] **Step 2: Modify `backend/realtime/session.py`**
  1. Add `_is_wakeword_ack: bool = False` as a field of `RealtimeSession`.
  2. Set `self._is_wakeword_ack = True` inside `_on_wakeword_detected`.
  3. Reset `self._is_wakeword_ack = False` inside `interrupt_generation` and `_stop_listening_and_transcribe`.
  4. Modify `handle_message` for `"tts_finished"` to check `self._is_wakeword_ack`.

  ```python
  # Add to RealtimeSession fields:
  _is_wakeword_ack: bool = False
  
  # Inside handle_message:
  if event_name == "tts_finished":
      if self.state == STATE_SPEAKING:
          if self._is_wakeword_ack:
              self.state = STATE_ACTIVE_LISTENING
              self.audio_buffer.clear()
              self._is_wakeword_ack = False
          else:
              self.state = STATE_WAITING_FOR_WAKEWORD
              self.audio_buffer.clear()
              self.wakeword_engine.reset()
              self.vad_engine.reset()
      logger.info(f"TTS finished event received. Backend state -> {self.state}")
      return
  ```

- [ ] **Step 3: Run verification script to confirm it passes**
  Run: `.\backend\.venv\Scripts\python.exe C:\Users\ASUS\.gemini\antigravity\brain\030b6dd3-e637-4841-bf70-099e6e3358c9\scratch\test_session_loop.py`
  Expected: PASS

- [ ] **Step 4: Commit changes**
  Run:
  ```bash
  git add backend/realtime/session.py
  git commit -m "fix: introduce wakeword ack flag to prevent infinite listening loop"
  ```

---

### Task 3: Implement Sentence-level TTS Streaming (Backend)

**Files:**
- Modify: `backend/realtime/session.py`
- Test: [test_tts_stream.py](file:///C:/Users/ASUS/.gemini/antigravity/brain/030b6dd3-e637-4841-bf70-099e6e3358c9/scratch/test_tts_stream.py)

- [ ] **Step 1: Modify `backend/realtime/session.py`**
  1. Add `tts_worker_task: asyncio.Task[None] | None = None` to `RealtimeSession` fields.
  2. Implement `_extract_sentences_from_buffer` helper method.
  3. Implement `_tts_worker` background task.
  4. Refactor `_run_conversation_turn` to use the background worker and sentence boundary extraction.
  5. Update `interrupt_generation` to cancel the worker task.

  ```python
  # RealtimeSession fields:
  tts_worker_task: asyncio.Task[None] | None = None

  # Methods inside RealtimeSession:
  def _extract_sentences_from_buffer(self, buffer: str) -> tuple[list[str], str]:
      import re
      parts = re.split(r"(?<=[.?!])\s+|\n+", buffer)
      if len(parts) <= 1:
          return [], buffer
      completed = [p.strip() for p in parts[:-1] if p.strip()]
      remaining = parts[-1]
      return completed, remaining

  async def _tts_worker(self, queue: asyncio.Queue[str | None]) -> None:
      logger.info("TTS Worker started.")
      await self.send("tts_started", {})
      self.state = STATE_SPEAKING

      try:
          while True:
              sentence = await queue.get()
              if sentence is None:
                  logger.info("TTS Worker received sentinel. Exiting.")
                  queue.task_done()
                  break

              if self.interrupted.is_set():
                  logger.info("TTS Worker interrupted. Exiting.")
                  queue.task_done()
                  break

              logger.info(f"TTS Worker: Synthesizing sentence: '{sentence}'")
              if settings.tts_enabled:
                  try:
                      audio_bytes = await self.tts_engine.generate_audio(sentence)
                      if audio_bytes and not self.interrupted.is_set():
                          logger.info(f"TTS Worker: Sending tts_audio ({len(audio_bytes)} bytes) for: '{sentence}'")
                          audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
                          await self.send("tts_audio", {"audio": audio_b64, "mime_type": "audio/wav"})
                      elif not audio_bytes:
                          logger.warning(f"TTS Worker: Generated 0 bytes for sentence: '{sentence}'")
                  except Exception as e:
                      logger.error(f"TTS Worker error generating/sending audio: {e}")
                      await self.send("error", {"message": f"TTS chunk failed: {e}"})
              
              queue.task_done()
      except asyncio.CancelledError:
          logger.info("TTS Worker cancelled.")
      finally:
          await self.send("tts_stream_end", {})
          logger.info("TTS Worker finished.")

  # Inside _run_conversation_turn:
  # Replace the old LLM generation and full TTS generation block with:
  assistant_text_chunks: list[str] = []
  sentence_buffer = ""
  sentence_queue: asyncio.Queue[str | None] = asyncio.Queue()
  self.tts_worker_task = asyncio.create_task(self._tts_worker(sentence_queue))

  async for chunk in self.llm_client.stream_response(full_messages):
      if self.interrupted.is_set():
          logger.info("Conversation turn interrupted during LLM stream.")
          sentence_queue.put_nowait(None)
          return
      assistant_text_chunks.append(chunk)
      await self.send("llm_response_chunk", {"text": chunk})
      
      sentence_buffer += chunk
      completed_sentences, sentence_buffer = self._extract_sentences_from_buffer(sentence_buffer)
      for sentence in completed_sentences:
          sentence_queue.put_nowait(sentence)

  assistant_text = "".join(assistant_text_chunks).strip()
  if not assistant_text:
      assistant_text = "Maaf, saya belum bisa menghasilkan respons sekarang."
      self.message_history.append({"role": "assistant", "content": assistant_text})
      sentence_queue.put_nowait(assistant_text)
  else:
      self.message_history.append({"role": "assistant", "content": assistant_text})
      remaining_sentence = sentence_buffer.strip()
      if remaining_sentence:
          sentence_queue.put_nowait(remaining_sentence)

  sentence_queue.put_nowait(None)
  
  if self.tts_worker_task:
      await self.tts_worker_task

  if not settings.tts_enabled:
      await asyncio.sleep(min(1.5, max(0.2, len(assistant_text) / 70)))
  ```

- [ ] **Step 2: Commit changes**
  Run:
  ```bash
  git add backend/realtime/session.py
  git commit -m "feat: implement sentence-level parallel TTS streaming"
  ```

---

### Task 4: Implement Audio Queue and Sync (Frontend)

**Files:**
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Modify `frontend/app/page.tsx`**
  1. Add React refs for queueing audio:
     ```typescript
     const ttsQueueRef = useRef<string[]>([]);
     const isPlayingTtsRef = useRef<boolean>(false);
     const ttsStreamFinishedRef = useRef<boolean>(true);
     ```
  2. Implement `playNextInTtsQueue` and update `playAudio` and `interruptAudio` to use it:
     ```typescript
     const playNextInTtsQueue = async () => {
       if (ttsQueueRef.current.length === 0) {
         isPlayingTtsRef.current = false;
         if (ttsStreamFinishedRef.current) {
           const nextState = isInitialResponseRef.current ? "listening" : (micActiveRef.current ? "waiting" : "idle");
           setAssistantState(nextState);
           isInitialResponseRef.current = false;
           sendEvent("tts_finished");
         }
         return;
       }

       isPlayingTtsRef.current = true;
       const base64Data = ttsQueueRef.current.shift()!;
       try {
         const ctx = audioContextRef.current;
         if (!ctx) return;
         if (ctx.state === "suspended") await ctx.resume();

         const binaryString = window.atob(base64Data);
         const bytes = new Uint8Array(binaryString.length);
         for (let i = 0; i < binaryString.length; i++) {
           bytes[i] = binaryString.charCodeAt(i);
         }

         const audioBuffer = await ctx.decodeAudioData(bytes.buffer);
         const sourceNode = ctx.createBufferSource();
         sourceNode.buffer = audioBuffer;
         activeTtsSourceRef.current = sourceNode;

         sourceNode.connect(ctx.destination);
         if (analyserRef.current) {
           sourceNode.connect(analyserRef.current);
         }

         sourceNode.onended = () => {
           activeTtsSourceRef.current = null;
           playNextInTtsQueue();
         };

         sourceNode.start();
         setAssistantState("speaking");
       } catch (err) {
         console.error("[DEBUG] TTS playback failed:", err);
         playNextInTtsQueue();
       }
     };

     const interruptAudio = () => {
       ttsQueueRef.current = [];
       isPlayingTtsRef.current = false;
       if (activeTtsSourceRef.current) {
         try {
           activeTtsSourceRef.current.stop();
         } catch (e) {}
         activeTtsSourceRef.current.disconnect();
         activeTtsSourceRef.current = null;
       }
     };
     ```
  3. Modify event listeners in `handleServerEvent`:
     ```typescript
     case "tts_started":
       ttsQueueRef.current = [];
       isPlayingTtsRef.current = false;
       ttsStreamFinishedRef.current = false;
       resetVisualizer();
       break;
     case "tts_audio":
       if (typeof message.payload?.audio === "string") {
         ttsQueueRef.current.push(message.payload.audio);
         if (!isPlayingTtsRef.current) {
           playNextInTtsQueue();
         }
       }
       break;
     case "tts_stream_end":
       ttsStreamFinishedRef.current = true;
       if (!isPlayingTtsRef.current && ttsQueueRef.current.length === 0) {
         const nextState = isInitialResponseRef.current ? "listening" : (micActiveRef.current ? "waiting" : "idle");
         setAssistantState(nextState);
         isInitialResponseRef.current = false;
         sendEvent("tts_finished");
       }
       break;
     case "assistant_idle":
       if (!isPlayingTtsRef.current && ttsQueueRef.current.length === 0 && ttsStreamFinishedRef.current) {
         setAssistantState(micActiveRef.current ? "waiting" : "idle");
       }
       break;
     ```

- [ ] **Step 2: Commit changes**
  Run:
  ```bash
  git add frontend/app/page.tsx
  git commit -m "feat: implement frontend sequential audio playback queue"
  ```

---

## Verification Plan

### Automated Tests
- Run `.\backend\.venv\Scripts\python.exe C:\Users\ASUS\.gemini\antigravity\brain\030b6dd3-e637-4841-bf70-099e6e3358c9\scratch\test_vad.py` (Must pass)
- Run `.\backend\.venv\Scripts\python.exe C:\Users\ASUS\.gemini\antigravity\brain\030b6dd3-e637-4841-bf70-099e6e3358c9\scratch\test_session_loop.py` (Must pass)
- Run `.\backend\.venv\Scripts\python.exe C:\Users\ASUS\.gemini\antigravity\brain\030b6dd3-e637-4841-bf70-099e6e3358c9\scratch\test_tts_stream.py` (Must pass)

### Manual Verification
1. Start the backend: `.\start-backend.ps1` (runs FastAPI on port 8001).
2. Start the frontend: `npm run dev` in the `frontend` folder (runs on port 3000).
3. Open a browser to `http://localhost:3000`.
4. Say the wakeword ("Alexa" or "Hey Jarvis") and confirm "Yes, Sir" is spoken immediately.
5. Speak a longer query.
6. Verify:
   - The first sentence begins playing in <2s.
   - Subsequent sentences flow smoothly without overlaps or gaps.
   - After the assistant finishes speaking, the orb transitions back to the breathing "waiting" state.
   - Confirm that background silence or ambient noise does not trigger a self-response loop.
