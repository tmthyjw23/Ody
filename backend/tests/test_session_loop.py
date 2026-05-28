import asyncio
import json
from unittest.mock import AsyncMock, MagicMock
from backend.realtime.session import RealtimeSession, STATE_WAITING_FOR_WAKEWORD, STATE_ACTIVE_LISTENING, STATE_SPEAKING

async def test_session_loop_bug():
    print("Testing Session Loop State Transition Bug...")
    
    # Mock dependencies
    websocket = AsyncMock()
    websocket.application_state = MagicMock()
    llm_client = MagicMock()
    stt_engine = MagicMock()
    tts_engine = MagicMock()
    wakeword_engine = MagicMock()
    vad_engine = MagicMock()
    
    session = RealtimeSession(
        websocket=websocket,
        llm_client=llm_client,
        stt_engine=stt_engine,
        tts_engine=tts_engine,
        wakeword_engine=wakeword_engine,
        vad_engine=vad_engine
    )
    
    # Test Case 1: Normal conversation turn (not a wakeword ack)
    session.state = STATE_SPEAKING
    session._is_wakeword_ack = False
    session.audio_buffer.append_chunk(raw=b"fake audio data", seq=1, mime_type="audio/l16") 
    
    print(f"Case 1 - Initial state: {session.state}, _is_wakeword_ack: {session._is_wakeword_ack}")
    await session.handle_message({"event": "tts_finished", "payload": {}})
    print(f"Case 1 - State after tts_finished: {session.state}")
    
    assert session.state == STATE_WAITING_FOR_WAKEWORD, f"Expected waiting_for_wakeword, got {session.state}"

    # Test Case 2: Wakeword acknowledgment
    session.state = STATE_SPEAKING
    session._is_wakeword_ack = True
    session.audio_buffer.append_chunk(raw=b"fake audio data", seq=2, mime_type="audio/l16")
    
    print(f"Case 2 - Initial state: {session.state}, _is_wakeword_ack: {session._is_wakeword_ack}")
    await session.handle_message({"event": "tts_finished", "payload": {}})
    print(f"Case 2 - State after tts_finished: {session.state}")
    
    assert session.state == STATE_ACTIVE_LISTENING, f"Expected active_listening, got {session.state}"
    assert session._is_wakeword_ack == False, "Expected _is_wakeword_ack to be reset"

    print("SUCCESS: All session loop state transition tests passed!")

if __name__ == "__main__":
    asyncio.run(test_session_loop_bug())
