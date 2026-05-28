# Task Checklist

- [ ] Fix Bug B: initialize `_residual_buffer` in `backend/audio/vad.py`.
- [ ] Fix Bug A: add `_is_wakeword_ack` flag and adjust state transitions in `backend/realtime/session.py`.
- [ ] Implement sentence‑level TTS streaming on backend (`_tts_worker`, sentence extraction, queue).
- [ ] Implement frontend audio queue and new WebSocket messages in `frontend/app/page.tsx`.
- [ ] Run verification scripts:
  - `test_vad.py`
  - `test_session_loop.py`
  - `test_tts_stream.py`
- [ ] Manual end‑to‑end test of wakeword → speaking → idle flow.
