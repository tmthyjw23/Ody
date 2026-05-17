import sys
import os
import asyncio
import base64

# Add backend to path
sys.path.append(os.getcwd())

from backend.config import settings
from backend.tts.engine import TTSEngine

async def test_tts():
    print(f"Testing TTS with voice: {settings.tts_voice}")
    print(f"Espeak lib path: {settings.espeak_lib_path}")
    print(f"Espeak lib exists: {os.path.exists(settings.espeak_lib_path)}")
    
    engine = TTSEngine()
    try:
        print("Attempting to generate audio for 'Hello world'...")
        audio_bytes = await engine.generate_audio("Hello world, this is a test.")
        if audio_bytes:
            print(f"✓ SUCCESS: Generated {len(audio_bytes)} bytes of audio.")
        else:
            print("✗ FAILURE: Generated 0 bytes.")
    except Exception as e:
        print(f"✗ ERROR during TTS generation: {e}")

if __name__ == "__main__":
    asyncio.run(test_tts())
