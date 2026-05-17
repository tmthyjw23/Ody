from __future__ import annotations

import asyncio
import sys
import tempfile
import threading
from pathlib import Path

from backend.config import settings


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

    @property
    def enabled(self) -> bool:
        return settings.stt_enabled

    async def transcribe_webm_bytes(self, webm_bytes: bytes, *, partial: bool) -> str:
        if not webm_bytes:
            return ""
        return await asyncio.to_thread(self._transcribe_sync, webm_bytes, partial)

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
                from faster_whisper import WhisperModel
            except ImportError as error:  # pragma: no cover - environment dependent
                self._load_error = RuntimeError(
                    f"STT dependency missing: faster-whisper not found. "
                    f"Install with 'pip install faster-whisper==1.1.1'. "
                    f"Current sys.executable: {sys.executable}"
                )
                raise self._load_error from error

            try:
                self._model = WhisperModel(
                    settings.stt_model_size,
                    device=settings.stt_device,
                    compute_type=settings.stt_compute_type,
                )
            except Exception as error:  # pragma: no cover
                self._load_error = RuntimeError(
                    f"STT model load failed: {error}. "
                    f"Check model size, device, compute_type settings."
                )
                raise self._load_error from error

    def _transcribe_sync(self, webm_bytes: bytes, partial: bool) -> str:
        self._load_model()
        assert self._model is not None

        temp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp:
                temp.write(webm_bytes)
                temp_path = Path(temp.name)

            segments, _ = self._model.transcribe(
                str(temp_path),
                language=settings.stt_language or None,
                beam_size=1 if partial else 5,
                vad_filter=True,
                condition_on_previous_text=not partial,
                without_timestamps=True,
            )
            text_parts = [segment.text.strip() for segment in segments if segment.text.strip()]
            return " ".join(text_parts).strip()
        finally:
            if temp_path and temp_path.exists():
                temp_path.unlink(missing_ok=True)
