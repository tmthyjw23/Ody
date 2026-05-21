from __future__ import annotations

import asyncio
import base64
import binascii
import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from fastapi import WebSocket
from starlette.websockets import WebSocketState

import numpy as np
from backend.audio.buffer import AudioBuffer
from backend.audio.vad import VADEngine
from backend.config import settings
from backend.llm.client import LLMClient
from backend.stt.engine import STTEngine
from backend.tts.engine import TTSEngine
from backend.wakeword.engine import WakewordEngine
from backend.websocket.events import event

logger = logging.getLogger("jarvis")

# Session States
STATE_WAITING_FOR_WAKEWORD = "waiting_for_wakeword"
STATE_ACTIVE_LISTENING = "active_listening"
STATE_SPEAKING = "speaking"

@dataclass
class RealtimeSession:
    websocket: WebSocket
    llm_client: LLMClient
    stt_engine: STTEngine
    tts_engine: TTSEngine
    wakeword_engine: WakewordEngine
    vad_engine: VADEngine
    current_task: asyncio.Task[None] | None = None
    partial_stt_task: asyncio.Task[None] | None = None
    interrupted: asyncio.Event = field(default_factory=asyncio.Event)
    audio_buffer: AudioBuffer = field(default_factory=AudioBuffer)
    audio_stream_active: bool = False
    audio_chunk_seq: int = 0
    last_partial_text: str = ""
    
    # Hands-free state
    state: str = STATE_WAITING_FOR_WAKEWORD
    _is_wakeword_ack: bool = False
    tts_worker_task: asyncio.Task[None] | None = None

    # Activity Tracking
    last_activity_timestamp: float = field(default_factory=lambda: datetime.now().timestamp())

    # Conversation History
    message_history: list[dict[str, str]] = field(default_factory=list)
    max_history: int = 10

    async def _update_activity(self):
        self.last_activity_timestamp = datetime.now().timestamp()

    def _extract_sentences_from_buffer(self, buffer: str) -> tuple[list[str], str]:
        import re
        # Split by sentence boundaries but keep the delimiter
        # Regex explanation: (?<=[.?!]) - lookbehind for sentence enders
        # \s+ - one or more whitespace characters
        # | \n+ - OR one or more newlines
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

    async def _check_memory_ttl(self):
        now = datetime.now().timestamp()
        if now - self.last_activity_timestamp > 600: # 10 minutes
            if self.message_history:
                logger.info("Memory TTL exceeded. Clearing message history.")
                self.message_history = []

    async def handle_message(self, message: dict[str, Any]) -> None:
        await self._check_memory_ttl()
        await self._update_activity()
        
        event_name = str(message.get("event", "")).strip()
        payload = message.get("payload", {}) or {}

        if event_name != "audio_chunk":
            logger.info(f"RECEIVED EVENT: {event_name}")
        else:
            # Periodic log for audio chunks to avoid flooding
            try:
                seq = int(payload.get("seq", 0))
                if seq % 50 == 0:
                    logger.info(f"RECEIVED AUDIO CHUNK: seq={seq}")
            except:
                pass

        if event_name == "ping":
            await self.send("pong", {})
            return

        if event_name == "simulate_wakeword":
            await self._on_wakeword_detected("simulated")
            return

        if event_name == "interrupt":
            await self.interrupt_generation()
            self.state = STATE_WAITING_FOR_WAKEWORD
            await self.send("assistant_idle", {"reason": "interrupted"})
            return

        if event_name == "user_utterance":
            text = str(payload.get("text", "")).strip()
            if not text:
                await self.send("error", {"message": "Empty utterance"})
                return
            await self.interrupt_generation()
            self.current_task = asyncio.create_task(self._run_conversation_turn(text))
            return

        if event_name == "audio_stream_start":
            self.audio_buffer.start_stream()
            self.audio_stream_active = True
            self.audio_chunk_seq = 0
            self.last_partial_text = ""
            self.state = STATE_WAITING_FOR_WAKEWORD
            self.vad_engine.reset()
            await self.send(
                "audio_stream_started",
                {
                    "mime_type": str(payload.get("mime_type", "audio/l16")),
                    "chunk_ms": int(payload.get("chunk_ms", 250)),
                },
            )
            return

        if event_name == "audio_chunk":
            await self._handle_audio_chunk(payload)
            return

        if event_name == "audio_stream_stop":
            await self._stop_listening_and_transcribe(manual=True)
            return

        if event_name == "tts_finished":
            # Frontend reported that playback is complete.
            # If we were speaking a wakeword response, go to listening.
            # If we were speaking an LLM response, go to waiting for wakeword.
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

        await self.send("error", {"message": f"Unknown event: {event_name}"})

    async def _on_wakeword_detected(self, wakeword_name: str) -> None:
        logger.info(f"Transitioning to ACTIVE_LISTENING via: {wakeword_name}")
        await self.interrupt_generation()
        self.state = STATE_SPEAKING # High threshold mode
        self._is_wakeword_ack = True
        self.audio_buffer.clear() # Clear wakeword audio from buffer
        self.vad_engine.reset()
        self.wakeword_engine.reset() # Reset engine to clear its internal buffer too
        await self.send("wakeword_detected", {"wakeword": wakeword_name})
        await self.send("listening_started", {"initial": True})

        # Immediate response without LLM
        immediate_text = "Yes, Sir"
        await self.send("llm_response_chunk", {"text": immediate_text})
        
        # Check cache first for zero latency
        audio_bytes = self.tts_engine._response_cache.get(immediate_text.lower())
        if not audio_bytes:
            # Fallback to generation if not in cache for some reason
            audio_bytes = await self.tts_engine.generate_audio(immediate_text)
            
        if audio_bytes:
            audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
            await self.send("tts_audio", {"audio": audio_b64, "mime_type": "audio/wav"})

    async def _stop_listening_and_transcribe(self, manual: bool = False) -> None:
        if manual:
            self.audio_stream_active = False
            
        if self.partial_stt_task and not self.partial_stt_task.done():
            self.partial_stt_task.cancel()
            try:
                await self.partial_stt_task
            except asyncio.CancelledError:
                pass
        self.partial_stt_task = None

        final_text = await self._run_final_transcription()
        summary = self.audio_buffer.summary()
        if final_text:
            summary["transcript_final"] = final_text
        await self.send("audio_stream_stopped", summary)
        
        # Reset to waiting for wakeword for next turn
        self.state = STATE_WAITING_FOR_WAKEWORD
        self._is_wakeword_ack = False
        self.audio_buffer.clear()
        self.wakeword_engine.reset()
        
        if final_text:
            await self.interrupt_generation()
            self.current_task = asyncio.create_task(self._run_conversation_turn(final_text))

    async def _handle_audio_chunk(self, payload: dict[str, Any]) -> None:
        chunk_b64 = str(payload.get("chunk", "")).strip()
        # Ensure we use audio/l16 as default if not specified or coming from PCM stream
        mime_type = str(payload.get("mime_type", "audio/l16")).strip()
        if not mime_type or mime_type == "audio/webm": # Override if frontend sends webm but data is PCM
             mime_type = "audio/l16"
             
        try:
            seq = int(payload.get("seq", self.audio_chunk_seq + 1))
        except (TypeError, ValueError):
            return

        if not chunk_b64:
            logger.warning("Empty audio chunk received")
            return
            
        if not self.audio_stream_active:
            # Log once every 100 chunks if inactive to avoid spam but still show the issue
            if seq % 100 == 0:
                logger.warning(f"Audio chunk {seq} received while stream NOT active")
            return

        try:
            raw = base64.b64decode(chunk_b64, validate=True)
            audio_int16 = np.frombuffer(raw, dtype=np.int16)
            audio_float32 = audio_int16.astype(np.float32) / 32768.0
            
            if seq % 20 == 0:
                rms = np.sqrt(np.mean(audio_float32**2))
                logger.info(f"AUDIO_CHECK: seq={seq} rms={rms:.6f} state={self.state}")
        except Exception as e:
            logger.error(f"Failed to decode or convert audio chunk: {e}")
            return

        self.audio_chunk_seq = seq
        
        # 1. ALWAYS LISTEN FOR WAKEWORD (if waiting)
        if self.state == STATE_WAITING_FOR_WAKEWORD:
            if seq % 20 == 0:
                logger.info(f"DEBUG: Processing wakeword for seq {seq}, samples: {len(audio_float32)}")
            
            detected = await asyncio.to_thread(self.wakeword_engine.process_audio, audio_float32)
            
            if detected:
                await self._on_wakeword_detected(detected)
                return 
        else:
            # CRITICAL: Flush wakeword engine with silence while active 
            # to prevent "freezing" the detection score from the last trigger.
            # This prevents ghost triggers when returning to WAITING state.
            silence = np.zeros_like(audio_float32)
            await asyncio.to_thread(self.wakeword_engine.process_audio, silence)

        # 2. IF ACTIVE, BUFFER AND PROCESS VAD/STT
        if self.state == STATE_ACTIVE_LISTENING or self.state == STATE_SPEAKING:
            self.audio_buffer.append_chunk(raw=raw, seq=seq, mime_type=mime_type)
            
            # Use higher VAD threshold when assistant is speaking to ignore speaker bleed
            # but still allow loud user interruptions.
            vad_threshold = 0.8 if self.state == STATE_SPEAKING else 0.4
            
            # Auto-stop via VAD - Moved to thread to prevent blocking
            if await asyncio.to_thread(self.vad_engine.process_audio, audio_float32, threshold=vad_threshold):
                if self.state == STATE_SPEAKING:
                    logger.info("VAD detected interruption during assistant speech!")
                    await self.interrupt_generation()
                    # Transition to active listening for the interruption
                    self.state = STATE_ACTIVE_LISTENING
                    self.audio_buffer.clear()
                    await self.send("listening_started", {})
                else:
                    logger.info("VAD detected end of speech. Auto-stopping transcription turn.")
                    # We don't stop the mic stream, just the current turn and transcribe
                    await self._stop_listening_and_transcribe(manual=False)
                return

            # Also emit partial transcripts so the user sees something happening
            if self.state == STATE_ACTIVE_LISTENING:
                await self._maybe_emit_partial_transcript()
        else:
            # For UX: Even when waiting, keep a small rolling buffer of recent audio 
            # so the "Bytes on backend" is not 0, and we have context if needed.
            self.audio_buffer.append_chunk(raw=raw, seq=seq, mime_type=mime_type)
        
        # Send receipt back for monitoring
        await self.send(
            "audio_chunk_received",
            {
                "seq": seq,
                "chunk_bytes": len(raw),
                "chunk_count": self.audio_buffer.chunk_count,
                "buffered_bytes": self.audio_buffer._total_bytes,
                "state": self.state
            },
        )

    async def _run_conversation_turn(self, user_text: str) -> None:
        try:
            logger.info(f"Starting conversation turn for: '{user_text}'")
            self.interrupted.clear()
            await self.send("partial_transcript", {"text": user_text})
            await self.send("transcript_final", {"text": user_text})
            await self.send("thinking_started", {})

            # 1. Append user message to history
            self.message_history.append({"role": "user", "content": user_text})
            
            # 2. Keep history within limits
            if len(self.message_history) > self.max_history:
                self.message_history = self.message_history[-self.max_history:]

            # 3. Construct full prompt for LLM
            full_messages = [
                {"role": "system", "content": settings.assistant_system_prompt}
            ] + self.message_history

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

            # Signal worker to finish
            sentence_queue.put_nowait(None)
            
            if self.tts_worker_task:
                await self.tts_worker_task

            # Fallback for when TTS is disabled to simulate thinking/speaking time
            if not settings.tts_enabled:
                await asyncio.sleep(min(1.5, max(0.2, len(assistant_text) / 70)))

            if self.interrupted.is_set():
                logger.info("Conversation turn interrupted at the end.")
                return
            
            await self.send("assistant_idle", {})
            logger.info(f"Conversation turn complete. Assistant text: {assistant_text}")
        except asyncio.CancelledError:
            raise
        except Exception as error:  # noqa: BLE001
            logger.error(f"Conversation turn error: {error}")
            await self.send("error", {"message": str(error)})
            await self.send("assistant_idle", {"reason": "error"})

    async def _maybe_emit_partial_transcript(self) -> None:
        if not settings.stt_enabled:
            return
        if self.audio_buffer.chunk_count < settings.stt_min_chunks_for_partial:
            return
        if self.audio_chunk_seq % max(1, settings.stt_partial_every_chunks) != 0:
            return
        if self.partial_stt_task and not self.partial_stt_task.done():
            return
        self.partial_stt_task = asyncio.create_task(self._run_partial_transcription())

    async def _run_partial_transcription(self) -> None:
        try:
            summary = self.audio_buffer.summary()
            mime_type = self.audio_buffer._metas[0].mime_type if self.audio_buffer._metas else "audio/webm"
            text = await self.stt_engine.transcribe_audio_bytes(
                self.audio_buffer.concatenated_bytes(),
                partial=True,
                mime_type=mime_type,
            )
            text = text.strip()
            if text and text != self.last_partial_text:
                self.last_partial_text = text
                await self.send("partial_transcript", {"text": text})
        except asyncio.CancelledError:
            raise
        except Exception as error:  # noqa: BLE001
            await self.send("error", {"message": f"STT partial error: {error}"})
        finally:
            self.partial_stt_task = None

    async def _run_final_transcription(self) -> str:
        if not settings.stt_enabled:
            return ""
        if self.audio_buffer.chunk_count == 0:
            return ""
        try:
            mime_type = self.audio_buffer._metas[0].mime_type if self.audio_buffer._metas else "audio/webm"
            text = await self.stt_engine.transcribe_audio_bytes(
                self.audio_buffer.concatenated_bytes(),
                partial=False,
                mime_type=mime_type,
            )
            text = text.strip()
            if text:
                await self.send("transcript_final", {"text": text})
            return text
        except Exception as error:  # noqa: BLE001
            await self.send("error", {"message": f"STT final error: {error}"})
            return ""

    async def interrupt_generation(self) -> None:
        self.interrupted.set()
        self._is_wakeword_ack = False
        
        if self.tts_worker_task and not self.tts_worker_task.done():
            self.tts_worker_task.cancel()
            try:
                await self.tts_worker_task
            except asyncio.CancelledError:
                pass
        self.tts_worker_task = None

        if self.current_task and not self.current_task.done():
            self.current_task.cancel()
            try:
                await self.current_task
            except asyncio.CancelledError:
                pass
        self.current_task = None

    async def send(self, event_name: str, payload: dict[str, Any]) -> None:
        if self.websocket.application_state != WebSocketState.CONNECTED:
            return
        await self.websocket.send_json(event(event_name, payload))
