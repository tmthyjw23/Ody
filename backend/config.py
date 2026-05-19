from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


# Load .env automatically so local development works without manual env export.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)
load_dotenv(Path(__file__).resolve().parent / ".env", override=True)


@dataclass(slots=True)
class Settings:
    host: str = os.getenv("JARVIS_BACKEND_HOST", "0.0.0.0")
    port: int = int(os.getenv("JARVIS_BACKEND_PORT", "8001"))
    cors_origin: str = os.getenv("JARVIS_CORS_ORIGIN", "*")

    llm_provider: str = os.getenv("JARVIS_LLM_PROVIDER", "groq")
    llm_timeout_seconds: float = float(os.getenv("JARVIS_LLM_TIMEOUT_SECONDS", "30"))

    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("JARVIS_GROQ_MODEL", "llama-3.1-8b-instant")
    groq_base_url: str = os.getenv("JARVIS_GROQ_BASE_URL", "https://api.groq.com/openai/v1")

    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    openrouter_model: str = os.getenv("JARVIS_OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct")
    openrouter_base_url: str = os.getenv(
        "JARVIS_OPENROUTER_BASE_URL",
        "https://openrouter.ai/api/v1",
    )

    assistant_system_prompt: str = os.getenv(
        "JARVIS_SYSTEM_PROMPT",
        (
            "You are Javis, follow the jarvis persona and guidelines strictly. "
            "You are a helpful and concise assistant for the user. "
            "Keep responses conversational and concise. "
            "Usually respond in 1-4 short spoken sentences."
        ),
    )
    stt_enabled: bool = os.getenv("JARVIS_STT_ENABLED", "true").lower() == "true"
    stt_model_size: str = os.getenv("JARVIS_STT_MODEL_SIZE", "base")
    stt_language: str = os.getenv("JARVIS_STT_LANGUAGE", "en")
    stt_device: str = os.getenv("JARVIS_STT_DEVICE", "cpu")
    stt_compute_type: str = os.getenv("JARVIS_STT_COMPUTE_TYPE", "int8")
    stt_partial_every_chunks: int = int(os.getenv("JARVIS_STT_PARTIAL_EVERY_CHUNKS", "6"))
    stt_min_chunks_for_partial: int = int(os.getenv("JARVIS_STT_MIN_CHUNKS_FOR_PARTIAL", "4"))

    tts_enabled: bool = os.getenv("JARVIS_TTS_ENABLED", "true").lower() == "true"
    tts_voice: str = os.getenv("JARVIS_TTS_VOICE", "am_fenrir")
    tts_speed: float = float(os.getenv("JARVIS_TTS_SPEED", "1.0"))
    tts_lang_code: str = os.getenv("JARVIS_TTS_LANG_CODE", "a") # 'a' for American English
    # Manual path for espeak-ng if not in PATH
    espeak_lib_path: str = os.getenv("JARVIS_ESPEAK_LIB_PATH", r"C:\Program Files\eSpeak NG\libespeak-ng.dll")


settings = Settings()
