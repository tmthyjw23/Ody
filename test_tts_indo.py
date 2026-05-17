import asyncio
import io
import os
import sys

# Add backend to path
sys.path.append(os.getcwd())

from kokoro import KPipeline
import soundfile as sf
import numpy as np

async def test_indonesian():
    print("Testing Kokoro with Indonesian text using lang_code='a'...")
    try:
        pipeline = KPipeline(lang_code='a')
        text = "Hai! Ya, aku ada di sini. Bagaimana hari kamu?"
        generator = pipeline(text, voice='af_heart', speed=1.0)
        
        audio_segments = []
        for i, (gs, ps, audio) in enumerate(generator):
            print(f"Segment {i} phonemes: {ps}")
            if audio is not None:
                audio_segments.append(audio)
        
        if audio_segments:
            full_audio = np.concatenate(audio_segments)
            print(f"✓ Success: Generated {len(full_audio)} samples.")
        else:
            print("✗ Failure: No audio segments generated.")
            
    except Exception as e:
        print(f"✗ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_indonesian())
