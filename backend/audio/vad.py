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
        # At ~250ms per chunk (from frontend), 10 chunks is ~2.5 seconds
        self.speech_end_threshold = 10 
        self._residual_buffer = np.zeros(0, dtype=np.float32)
        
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

    def process_audio(self, audio_float32: np.ndarray, threshold: float = 0.4) -> bool:
        """
        Processes audio and returns True if a transition from speaking to silence is detected.
        (End of speech detected).
        """
        model, utils = self._load_model()
        
        # Silero VAD expects 512 samples for 16kHz
        window_size_samples = 512
        
        # Combine with residual audio from previous call
        combined_audio = np.concatenate([self._residual_buffer, audio_float32])
        
        # Process in windows of 512
        num_windows = len(combined_audio) // window_size_samples
        for i in range(num_windows):
            start = i * window_size_samples
            chunk = combined_audio[start : start + window_size_samples]
                
            audio_tensor = torch.from_numpy(chunk)
            speech_prob = model(audio_tensor, self.sample_rate).item()
            
            if speech_prob > threshold: # Use dynamic threshold
                if not self.is_speaking:
                    logger.info(f"VAD: Speech started (prob={speech_prob:.4f}, threshold={threshold})")
                    self.is_speaking = True
                self.silence_chunks = 0
            else:
                if self.is_speaking:
                    self.silence_chunks += 1
                    if self.silence_chunks % 5 == 0:
                        logger.debug(f"VAD: Silence accumulating ({self.silence_chunks}/{self.speech_end_threshold})")
                    if self.silence_chunks >= self.speech_end_threshold:
                        logger.info(f"VAD: Speech ended (silence threshold {self.speech_end_threshold} reached)")
                        self.is_speaking = False
                        self.silence_chunks = 0
                        self._residual_buffer = np.zeros(0, dtype=np.float32)
                        return True # End of speech detected
        
        # Log periodically if speaking but no transition
        if self.is_speaking and num_windows > 0:
             logger.debug(f"VAD: Still speaking (silence_chunks={self.silence_chunks})")
             
        # Save remaining samples for next call
        self._residual_buffer = combined_audio[num_windows * window_size_samples :]
        
        return False

    def reset(self):
        self.is_speaking = False
        self.silence_chunks = 0
        self._residual_buffer = np.zeros(0, dtype=np.float32)
