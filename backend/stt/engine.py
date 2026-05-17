from __future__ import annotations

import asyncio
import logging
import sys
import tempfile
import threading
from pathlib import Path

from backend.config import settings

logger = logging.getLogger("jarvis")


class STTEngine:
    """
    Minimal Faster-Whisper wrapper for Phase 1B.
    - partial transcript: called periodically while mic stream is active
    - final transcript: called once when stream stops
    """

    def __init__(self) -> None:
        self._model = None
        self._model_lock = threading.Lock()
        self._load_error: Exception | None = None
        # Preload model at initialization to reduce runtime latency
        try:
            self._load_model()
        except Exception as e:
            logger.error(f"STTEngine: Initial model load failed: {e}")

    @property
    def enabled(self) -> bool:
        return settings.stt_enabled

    async def transcribe_audio_bytes(self, audio_bytes: bytes, *, partial: bool, mime_type: str = "audio/webm") -> str:
        if not audio_bytes:
            return ""
        return await asyncio.to_thread(self._transcribe_sync, audio_bytes, partial, mime_type)

    def _load_model(self) -> None:
        if self._model is not None:
            return
        if self._load_error is not None:
            raise self._load_error
        
        with self._model_lock:
            if self._model is not None:
                return
            if self._load_error is not None:
                raise self._load_error
            
            try:
                import numpy as np
                from faster_whisper import WhisperModel
            except ImportError as error:  # pragma: no cover - environment dependent
                self._load_error = RuntimeError(
                    f"STT dependency missing: faster-whisper or numpy not found. "
                    f"Install with 'pip install faster-whisper==1.1.1 numpy'. "
                )
                raise self._load_error from error

            try:
                logger.info(f"STTEngine: Loading Whisper model '{settings.stt_model_size}' on {settings.stt_device}...")
                self._model = WhisperModel(
                    settings.stt_model_size,
                    device=settings.stt_device,
                    compute_type=settings.stt_compute_type,
                )
                logger.info(f"STTEngine: Whisper model '{settings.stt_model_size}' loaded successfully.")
            except Exception as error:  # pragma: no cover
                self._load_error = RuntimeError(
                    f"STT model load failed: {error}. "
                    f"Check model size, device, compute_type settings."
                )
                raise self._load_error from error

    def _transcribe_sync(self, audio_bytes: bytes, partial: bool, mime_type: str) -> str:
        self._load_model()
        assert self._model is not None
        import numpy as np

        audio_input: str | np.ndarray
        temp_path: Path | None = None

        try:
            # Handle Raw PCM (audio/l16) directly from memory
            if "pcm" in mime_type.lower() or "l16" in mime_type.lower():
                logger.info(f"STT: Processing raw PCM audio ({len(audio_bytes)} bytes)")
                # Assume 16-bit PCM, 16kHz mono (standard for this project)
                audio_input = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            else:
                # Fallback to temp file for containerized formats (webm, opus, etc.)
                logger.info(f"STT: Processing containerized audio ({mime_type}, {len(audio_bytes)} bytes)")
                with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp:
                    temp.write(audio_bytes)
                    temp_path = Path(temp.name)
                audio_input = str(temp_path)

            segments, _ = self._model.transcribe(
                audio_input,
                language=settings.stt_language or None,
                beam_size=1 if partial else 5,
                vad_filter=True,
                condition_on_previous_text=not partial,
                without_timestamps=True,
            )
            text_parts = [segment.text.strip() for segment in segments if segment.text.strip()]
            return " ".join(text_parts).strip()
        except Exception as e:
            logger.error(f"STT: Transcription failed: {e}")
            return ""
        finally:
            if temp_path and temp_path.exists():
                temp_path.unlink(missing_ok=True)
