from __future__ import annotations

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.llm.client import LLMClient
from backend.realtime.session import RealtimeSession
from backend.stt.engine import STTEngine
from backend.websocket.manager import manager

app = FastAPI(title="Jarvis Realtime Backend", version="0.1.0")
stt_engine = STTEngine()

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
    await manager.connect(websocket)
    session = RealtimeSession(websocket=websocket, llm_client=LLMClient(), stt_engine=stt_engine)
    try:
        await session.send("assistant_idle", {"reason": "connected"})
        while True:
            message = await websocket.receive_json()
            try:
                await session.handle_message(message)
            except Exception as error:  # noqa: BLE001
                await session.send("error", {"message": str(error)})
    except WebSocketDisconnect:
        await session.interrupt_generation()
        manager.disconnect(websocket)
