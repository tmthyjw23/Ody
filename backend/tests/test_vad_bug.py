import numpy as np
from backend.audio.vad import VADEngine
import logging

# Setup basic logging to avoid errors if jarvis logger is not configured
logging.basicConfig(level=logging.INFO)

def test_vad_initialization_crash():
    print("Testing VADEngine initialization and first process_audio call...")
    vad = VADEngine()
    # 1600 samples at 16kHz is 100ms
    audio = np.zeros(1600, dtype=np.float32)
    
    try:
        # This will fail with AttributeError if _residual_buffer is missing
        vad.process_audio(audio)
        print("SUCCESS: VADEngine processed audio without crashing.")
    except AttributeError as e:
        print(f"FAILURE: Caught expected crash: {e}")
        raise e
    except Exception as e:
        print(f"FAILURE: Caught unexpected exception: {e}")
        raise e

if __name__ == "__main__":
    test_vad_initialization_crash()
