from __future__ import annotations

import logging
import torch
import numpy as np

logger = logging.getLogger("jarvis")

class VADEngine:
    """
    Silero VAD implementation for detecting speech and silence.
    Used for automatic speech end detection.
    """

    def __init__(self) -> None:
        self.name = "silero-vad"
        self._model = None
        self._utils = None
        self.sample_rate = 16000
        
        # Internal state for speech detection
        self.is_speaking = False
        self.silence_chunks = 0
        # How many chunks of silence before we consider speech ended
        # At ~250ms per chunk (from frontend), 3-4 chunks is ~750ms-1s
        # If frontend sends every 100ms, this would be different.
        # Frontend sends 4096 samples at 16kHz = ~256ms per chunk.
        self.speech_end_threshold = 3 
        
        logger.info("VADEngine initialized.")
        # Preload model to reduce runtime latency
        try:
            self._load_model()
        except Exception as e:
            logger.error(f"VADEngine: Initial model load failed: {e}")

    def _load_model(self):
        if self._model is None:
            logger.info("Loading Silero VAD model...")
            self._model, self._utils = torch.hub.load(
                repo_or_dir='snakers4/silero-vad',
                model='silero_vad',
                force_reload=False,
                trust_repo=True
            )
            logger.info("Silero VAD model loaded.")
        return self._model, self._utils

    def process_audio(self, audio_float32: np.ndarray) -> bool:
        """
        Processes audio and returns True if a transition from speaking to silence is detected.
        (End of speech detected).
        """
        model, utils = self._load_model()
        get_speech_timestamps, save_audio, read_audio, VADIterator, collect_chunks = utils
        
        # Silero VAD expects a specific tensor format
        audio_tensor = torch.from_numpy(audio_float32)
        
        # Get probability of speech
        speech_prob = model(audio_tensor, self.sample_rate).item()
        
        if speech_prob > 0.5:
            if not self.is_speaking:
                logger.debug("VAD: Speech started")
                self.is_speaking = True
            self.silence_chunks = 0
        else:
            if self.is_speaking:
                self.silence_chunks += 1
                if self.silence_chunks >= self.speech_end_threshold:
                    logger.info("VAD: Speech ended (silence threshold reached)")
                    self.is_speaking = False
                    self.silence_chunks = 0
                    return True # End of speech detected
        
        return False

    def reset(self):
        self.is_speaking = False
        self.silence_chunks = 0
