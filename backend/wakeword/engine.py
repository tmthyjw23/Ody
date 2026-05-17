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
        self.model_names = model_names or ["hey_jarvis"]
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
        
        # Add new audio to internal buffer
        self._buffer = np.append(self._buffer, audio_float32)
        
        detected_model = None
        
        # Process in chunks of 1280 samples
        while len(self._buffer) >= self.chunk_size:
            chunk = self._buffer[:self.chunk_size]
            self._buffer = self._buffer[self.chunk_size:]
            
            # Get predictions
            prediction = model.predict(chunk)
            
            # Check if any model exceeds threshold (default 0.5)
            for mdl, score in prediction.items():
                if score > 0.5:
                    logger.info(f"Wakeword detected: {mdl} (score: {score:.2f})")
                    detected_model = mdl
                    # Clear buffer after detection to avoid double triggers
                    self._buffer = np.zeros(0, dtype=np.float32)
                    break
            
            if detected_model:
                break
                
        return detected_model

