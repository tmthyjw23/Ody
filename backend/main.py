from __future__ import annotations

import logging
import sys
import codecs
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

# Monkeypatch phonemizer for Kokoro/Misaki compatibility
try:
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    if not hasattr(EspeakWrapper, "set_data_path"):
        # We need a logger here but it might not be initialized yet, so use a basic one or print
        print("Monkeypatching phonemizer.backend.espeak.wrapper.EspeakWrapper.set_data_path")
        EspeakWrapper.set_data_path = classmethod(lambda cls, path: None)
except ImportError:
    pass

from backend.config import settings
from backend.llm.client import LLMClient
from backend.realtime.session import RealtimeSession
from backend.stt.engine import STTEngine
from backend.tts.engine import TTSEngine
from backend.wakeword.engine import WakewordEngine
from backend.audio.vad import VADEngine
from backend.websocket.manager import manager

# Setup logging with UTF-8 support
logging.root.setLevel(logging.INFO)

# File handler with explicit utf-8
file_handler = logging.FileHandler("backend.log", mode='w', encoding='utf-8')
file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
logging.root.addHandler(file_handler)

# Stream handler for console
stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
logging.root.addHandler(stream_handler)

logger = logging.getLogger("jarvis")
logger.info("Backend starting up with root logging...")

app = FastAPI(title="Jarvis Realtime Backend", version="0.1.0")

# Initialize engines at startup
stt_engine = STTEngine()
tts_engine = TTSEngine()
wakeword_engine = WakewordEngine()
vad_engine = VADEngine()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_origin] if settings.cors_origin != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.websocket("/ws/realtime")
async def realtime_socket(websocket: WebSocket) -> None:
    logger.info("New WebSocket connection request")
    await manager.connect(websocket)
    session = RealtimeSession(
        websocket=websocket,
        llm_client=LLMClient(),
        stt_engine=stt_engine,
        tts_engine=tts_engine,
        wakeword_engine=wakeword_engine,
        vad_engine=vad_engine,
    )
    logger.info("WebSocket connection established and session created")
    try:
        await session.send("assistant_idle", {"reason": "connected"})
        while True:
            message = await websocket.receive_json()
            event_name = message.get("event")
            if event_name != "audio_chunk":
                logger.debug(f"Received WebSocket message: {event_name}")
            try:
                await session.handle_message(message)
            except Exception as error:  # noqa: BLE001
                logger.error(f"Error handling message {event_name}: {error}")
                await session.send("error", {"message": str(error)})
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
        await session.interrupt_generation()
        manager.disconnect(websocket)
