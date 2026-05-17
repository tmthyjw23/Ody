from __future__ import annotations

import asyncio
import base64
import binascii
import logging
from dataclasses import dataclass, field
from typing import Any

from fastapi import WebSocket
from starlette.websockets import WebSocketState

from backend.audio.buffer import AudioBuffer
from backend.config import settings
from backend.llm.client import LLMClient
from backend.stt.engine import STTEngine
from backend.tts.engine import TTSEngine
from backend.websocket.events import event

logger = logging.getLogger("jarvis")


@dataclass
class RealtimeSession:
    websocket: WebSocket
    llm_client: LLMClient
    stt_engine: STTEngine
    tts_engine: TTSEngine
    current_task: asyncio.Task[None] | None = None
    partial_stt_task: asyncio.Task[None] | None = None
    interrupted: asyncio.Event = field(default_factory=asyncio.Event)
    audio_buffer: AudioBuffer = field(default_factory=AudioBuffer)
    audio_stream_active: bool = False
    audio_chunk_seq: int = 0
    last_partial_text: str = ""

    async def handle_message(self, message: dict[str, Any]) -> None:
        event_name = str(message.get("event", "")).strip()
        payload = message.get("payload", {}) or {}

        if event_name == "ping":
            await self.send("pong", {})
            return

        if event_name == "simulate_wakeword":
            await self.interrupt_generation()
            await self.send("wakeword_detected", {"wakeword": "hey hermes"})
            await self.send("listening_started", {})
            return

        if event_name == "interrupt":
            await self.interrupt_generation()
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
            await self.send(
                "audio_stream_started",
                {
                    "mime_type": str(payload.get("mime_type", "audio/webm")),
                    "chunk_ms": int(payload.get("chunk_ms", 300)),
                },
            )
            return

        if event_name == "audio_chunk":
            await self._handle_audio_chunk(payload)
            return

        if event_name == "audio_stream_stop":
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
            if final_text:
                await self.interrupt_generation()
                self.current_task = asyncio.create_task(self._run_conversation_turn(final_text))
            return

        await self.send("error", {"message": f"Unknown event: {event_name}"})

    async def _run_conversation_turn(self, user_text: str) -> None:
        try:
            logger.info(f"Starting conversation turn for: '{user_text}'")
            self.interrupted.clear()
            await self.send("partial_transcript", {"text": user_text})
            await self.send("transcript_final", {"text": user_text})
            await self.send("thinking_started", {})

            assistant_text_chunks: list[str] = []
            async for chunk in self.llm_client.stream_response(user_text):
                if self.interrupted.is_set():
                    logger.info("Conversation turn interrupted during LLM stream.")
                    return
                assistant_text_chunks.append(chunk)
                await self.send("llm_response_chunk", {"text": chunk})

            assistant_text = "".join(assistant_text_chunks).strip()
            if not assistant_text:
                assistant_text = "Maaf, saya belum bisa menghasilkan respons sekarang."

            logger.info(f"LLM response complete: '{assistant_text}'")
            await self.send("tts_started", {"text": assistant_text})

            if settings.tts_enabled:
                try:
                    logger.info(f"Requesting TTS audio for {len(assistant_text)} chars...")
                    audio_bytes = await self.tts_engine.generate_audio(assistant_text)
                    if audio_bytes and not self.interrupted.is_set():
                        logger.info(f"Sending tts_audio ({len(audio_bytes)} bytes)")
                        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
                        await self.send("tts_audio", {"audio": audio_b64, "mime_type": "audio/wav"})
                    elif not audio_bytes:
                        logger.warning("TTS generation returned 0 bytes! Check engines.")
                    elif self.interrupted.is_set():
                        logger.info("TTS generation finished but session was interrupted.")
                except Exception as tts_error:
                    logger.error(f"TTS generation error: {tts_error}")
                    await self.send("error", {"message": f"TTS generation failed: {tts_error}"})

            # Wait a bit if we are simulating or just to give frontend time
            if not settings.tts_enabled:
                await asyncio.sleep(min(1.5, max(0.2, len(assistant_text) / 70)))

            if self.interrupted.is_set():
                logger.info("Conversation turn interrupted at the end.")
                return
            await self.send("tts_finished", {})
            await self.send("assistant_idle", {})
            logger.info("Conversation turn finished successfully.")
        except asyncio.CancelledError:
            raise
        except Exception as error:  # noqa: BLE001
            logger.error(f"Conversation turn error: {error}")
            await self.send("error", {"message": str(error)})
            await self.send("assistant_idle", {"reason": "error"})

    async def _handle_audio_chunk(self, payload: dict[str, Any]) -> None:
        chunk_b64 = str(payload.get("chunk", "")).strip()
        mime_type = str(payload.get("mime_type", "audio/webm")).strip() or "audio/webm"
        try:
            seq = int(payload.get("seq", self.audio_chunk_seq + 1))
        except (TypeError, ValueError):
            await self.send("error", {"message": "audio_chunk payload.seq must be a number"})
            return

        if not chunk_b64:
            await self.send("error", {"message": "audio_chunk payload.chunk is empty"})
            return

        if not self.audio_stream_active:
            # Drop chunks if they arrive while mic is supposedly off.
            # This prevents "late" MediaRecorder chunks from triggering a second conversation turn.
            return

        try:
            raw = base64.b64decode(chunk_b64, validate=True)
        except (binascii.Error, ValueError):
            await self.send("error", {"message": "Invalid base64 audio chunk"})
            return

        self.audio_chunk_seq = seq
        self.audio_buffer.append_chunk(raw=raw, seq=seq, mime_type=mime_type)
        summary = self.audio_buffer.summary()
        await self.send(
            "audio_chunk_received",
            {
                "seq": seq,
                "chunk_bytes": len(raw),
                "chunk_count": summary["chunk_count"],
                "buffered_bytes": summary["buffered_bytes"],
            },
        )

        await self._maybe_emit_partial_transcript()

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
(event_name, payload))
