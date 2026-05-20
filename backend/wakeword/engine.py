from __future__ import annotations

import logging
import numpy as np
import openwakeword
from openwakeword.model import Model

logger = logging.getLogger("jarvis")

class WakewordEngine:
    """
    OpenWakeWord implementation for 16kHz PCM audio.
    Detects specific wake words to trigger the assistant.
    """

    def __init__(self, model_names: list[str] | None = None) -> None:
        self.name = "openwakeword"
        self.model_names = model_names or ["hey_jarvis", "alexa"]
        self._model: Model | None = None
        
        # openWakeWord expects 1280 samples per prediction (80ms at 16kHz)
        self.chunk_size = 1280
        self._buffer = np.zeros(0, dtype=np.float32)
        
        logger.info(f"WakewordEngine initialized with models: {self.model_names}")
        # Preload models to reduce runtime latency
        try:
            self._load_model()
        except Exception as e:
            logger.error(f"WakewordEngine: Initial model load failed: {e}")

    def _load_model(self) -> Model:
        if self._model is None:
            logger.info(f"Loading openWakeWord models: {self.model_names}")
            self._model = Model(wakeword_models=self.model_names, inference_framework="onnx")
            logger.info("openWakeWord models loaded successfully.")
        return self._model

    def process_audio(self, audio_float32: np.ndarray) -> str | None:
        """
        Process incoming audio chunks and return the detected wakeword name if found.
        Expects float32 array at 16kHz.
        """
        model = self._load_model()
        
        # 1. Add new audio to internal buffer
        self._buffer = np.append(self._buffer, audio_float32)
        
        detected_model = None
        
        # 2. Sequential processing
        # openWakeWord models are stateful and expect non-overlapping 1280-sample chunks (80ms).
        # Overlapping chunks will distort the model's temporal state.
        step_size = 1280 
        
        while len(self._buffer) >= self.chunk_size:
            chunk = self._buffer[:self.chunk_size]
            
            # CRITICAL FIX: openWakeWord models are trained on int16 range audio.
            # Even when receiving float32 arrays, they expect values in the range [-32768, 32767].
            # Our current chunk is normalized to [-1.0, 1.0], so it sounds like silence to the AI.
            processed_chunk = chunk * 32768.0
            
            # Use raw audio features from the scaled chunk
            prediction = model.predict(processed_chunk)
            
            # Debug log to see scores
            max_score = 0.0
            best_mdl = ""
            for mdl, score in prediction.items():
                if score > max_score:
                    max_score = score
                    best_mdl = mdl
            
            # Diagnostics
            chunk_max = np.max(np.abs(chunk))
            chunk_mean = np.mean(chunk)

            # Log scores to monitor detection health
            if max_score > 0.05:
                logger.info(f"Wakeword Score: {best_mdl}={max_score:.4f} (peak={chunk_max:.4f}, mean={chunk_mean:.6f})")
            elif chunk_max > 0.1:
                logger.info(f"LOUD Audio but low score: peak={chunk_max:.4f}, mean={chunk_mean:.6f}, best_score={max_score:.4f}")

            # Check if any model exceeds threshold
            for mdl, score in prediction.items():
                if score > 0.4: # Back to standard 0.4 threshold
                    logger.info(f"WAKEWORD DETECTED: {mdl} (score: {score:.4f})")
                    # Clear buffer after detection to avoid double triggers in subsequent calls
                    self._buffer = np.zeros(0, dtype=np.float32)
                    return mdl # Return immediately to prevent multiple triggers from one buffer
            
            # Slide the window by the FULL chunk size (no overlap)
            self._buffer = self._buffer[step_size:]
                
        # Keep the buffer size reasonable (e.g., last 1 second)
        if len(self._buffer) > 16000:
            self._buffer = self._buffer[-16000:]
            
        return None

    def reset(self) -> None:
        """Clears the internal audio buffer and resets model state if possible."""
        self._buffer = np.zeros(0, dtype=np.float32)
        if self._model:
            # openWakeWord Model doesn't have a public reset, 
            # but we can re-initialize internal state if needed.
            # For now, clearing the buffer is the most important.
            pass
        logger.info("WakewordEngine buffer reset.")

