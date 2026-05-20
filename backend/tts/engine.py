from __future__ import annotations

import asyncio
import io
import logging
import os

import numpy as np
import soundfile as sf

# Monkeypatch phonemizer for Kokoro/Misaki compatibility
try:
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    if not hasattr(EspeakWrapper, "set_data_path"):
        logging.getLogger("jarvis").info("Monkeypatching phonemizer.backend.espeak.wrapper.EspeakWrapper.set_data_path")
        EspeakWrapper.set_data_path = classmethod(lambda cls, path: None)
except ImportError:
    pass

from kokoro import KPipeline

from backend.config import settings

logger = logging.getLogger("jarvis")


class TTSEngine:
    """
    Kokoro TTS implementation.
    Generates audio from text using the Kokoro-82M model.
    """

    def __init__(self) -> None:
        self.name = "kokoro"
        self._pipeline: KPipeline | None = None
        # Cache for short immediate responses (e.g., "Yes, Sir")
        self._response_cache: dict[str, bytes] = {}
        
        # Set phonemizer library path if provided in config
        if settings.espeak_lib_path and os.path.exists(settings.espeak_lib_path):
            os.environ["PHONEMIZER_ESPEAK_LIBRARY"] = settings.espeak_lib_path
        
        logger.info(f"TTSEngine initialized. Espeak path: {os.environ.get('PHONEMIZER_ESPEAK_LIBRARY')}")
        # Preload pipeline and pre-warm cache
        try:
            self._get_pipeline()
            asyncio.create_task(self._prewarm_cache())
        except Exception as e:
            logger.error(f"TTSEngine: Initial pipeline load failed: {e}")

    async def _prewarm_cache(self):
        """Pre-generate common short responses to ensure zero latency."""
        common_phrases = ["Yes, Sir", "Online, Sir"]
        for phrase in common_phrases:
            try:
                logger.info(f"Pre-warming TTS cache for: '{phrase}'")
                audio = await self.generate_audio(phrase)
                self._response_cache[phrase.lower()] = audio
            except Exception as e:
                logger.error(f"Failed to pre-warm cache for '{phrase}': {e}")

    def _get_pipeline(self) -> KPipeline:
        if self._pipeline is None:
            logger.info(f"Initializing Kokoro KPipeline (lang_code='{settings.tts_lang_code}')...")
            # Initialization can be slow (downloads model)
            self._pipeline = KPipeline(lang_code=settings.tts_lang_code)
            logger.info("Kokoro KPipeline initialized.")
        return self._pipeline

    def _generate_sync(self, text: str) -> bytes:
        """
        Synchronous part of audio generation to be run in a thread.
        """
        logger.info(f"_generate_sync starting for text: '{text[:50]}...'")
        try:
            pipeline = self._get_pipeline()
            logger.info(f"Calling pipeline with voice='{settings.tts_voice}', speed={settings.tts_speed}")
            
            # Kokoro returns a generator of (graphemes, phonemes, audio)
            generator = pipeline(
                text,
                voice=settings.tts_voice,
                speed=settings.tts_speed,
                split_pattern=r"\n+",
            )

            audio_segments = []
            for i, (gs, ps, audio) in enumerate(generator):
                logger.info(f"Generated segment {i}, phonemes: '{ps}'")
                if audio is not None:
                    audio_segments.append(audio)
                else:
                    logger.info(f"Segment {i} audio is None!")

            if not audio_segments:
                logger.warning("No audio segments were generated in _generate_sync.")
                return b""

            # Concatenate segments
            full_audio = np.concatenate(audio_segments)
            logger.info(f"Concatenated {len(audio_segments)} segments, total samples: {len(full_audio)}")

            # Write to memory as WAV
            buffer = io.BytesIO()
            sf.write(buffer, full_audio, 24000, format="WAV")
            wav_bytes = buffer.getvalue()
            logger.info(f"WAV generation complete, size: {len(wav_bytes)} bytes")
            return wav_bytes
        except Exception as e:
            logger.error(f"Exception in _generate_sync: {e}")
            raise

    async def generate_audio(self, text: str) -> bytes:
        """
        Generates WAV bytes from text using a separate thread to avoid blocking.
        """
        if not text.strip():
            return b""

        # Offload CPU-intensive task to a thread
        return await asyncio.to_thread(self._generate_sync, text)
