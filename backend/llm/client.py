from __future__ import annotations

import asyncio
import json
from typing import AsyncIterator

import httpx

from backend.config import settings


class LLMClient:
    async def stream_response(self, user_text: str) -> AsyncIterator[str]:
        provider = settings.llm_provider.lower().strip()

        if provider == "groq":
            if not settings.groq_api_key:
                raise RuntimeError(
                    "LLM provider is 'groq' but GROQ_API_KEY is missing. "
                    "Check that .env is loaded and key is set."
                )
            async for chunk in self._stream_openai_compatible(
                api_key=settings.groq_api_key,
                base_url=settings.groq_base_url,
                model=settings.groq_model,
                user_text=user_text,
                headers={},
            ):
                yield chunk
            return

        if provider == "openrouter":
            if not settings.openrouter_api_key:
                raise RuntimeError(
                    "LLM provider is 'openrouter' but OPENROUTER_API_KEY is missing. "
                    "Check that .env is loaded and key is set."
                )
            async for chunk in self._stream_openai_compatible(
                api_key=settings.openrouter_api_key,
                base_url=settings.openrouter_base_url,
                model=settings.openrouter_model,
                user_text=user_text,
                headers={
                    "HTTP-Referer": "http://localhost:3000",
                    "X-Title": "Jarvis Realtime Companion",
                },
            ):
                yield chunk
            return

        if provider not in {"mock", "groq", "openrouter"}:
            raise RuntimeError(
                f"Unsupported JARVIS_LLM_PROVIDER='{provider}'. "
                "Use one of: mock, groq, openrouter."
            )

        async for chunk in self._stream_mock_response(user_text):
            yield chunk

    async def _stream_openai_compatible(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        user_text: str,
        headers: dict[str, str],
    ) -> AsyncIterator[str]:
        payload = {
            "model": model,
            "stream": True,
            "temperature": 0.4,
            "messages": [
                {"role": "system", "content": settings.assistant_system_prompt},
                {"role": "user", "content": user_text},
            ],
        }
        request_headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            **headers,
        }
        chat_url = f"{base_url.rstrip('/')}/chat/completions"

        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            async with client.stream(
                "POST",
                chat_url,
                headers=request_headers,
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if not data or data == "[DONE]":
                        continue
                    try:
                        parsed = json.loads(data)
                    except json.JSONDecodeError:
                        continue

                    choices = parsed.get("choices", [])
                    if not choices:
                        continue
                    delta = choices[0].get("delta", {})
                    text = delta.get("content")
                    if text:
                        yield text

    async def _stream_mock_response(self, user_text: str) -> AsyncIterator[str]:
        message = (
            f"Saya dengar: '{user_text}'. "
            "Sistem realtime kita aktif dan siap lanjut. "
            "Kalau kamu mau, kita bisa langsung lanjut ke input suara penuh."
        )
        for token in message.split(" "):
            await asyncio.sleep(0.05)
            yield token + " "
