import sys
import asyncio

print(f"Main thread Python: {sys.executable}")

async def test_stt():
    def check_import():
        import sys
        print(f"Worker thread Python: {sys.executable}")
        try:
            from faster_whisper import WhisperModel
            print("✓ faster_whisper import SUCCESS in worker thread")
            return True
        except ImportError as e:
            print(f"✗ faster_whisper import FAILED in worker thread: {e}")
            return False
    
    result = await asyncio.to_thread(check_import)
    return result

result = asyncio.run(test_stt())
print(f"Import test result: {result}")
