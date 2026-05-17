from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def utc_iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def event(name: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "event": name,
        "timestamp": utc_iso_now(),
        "payload": payload or {},
    }

