from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from time import monotonic


@dataclass(slots=True)
class AudioChunkMeta:
    seq: int
    size_bytes: int
    mime_type: str
    received_at: float


class AudioBuffer:
    """
    In-memory buffer for incoming microphone chunks.
    Keeps only a bounded amount of recent audio for Phase 1A transport validation.
    """

    def __init__(self, max_bytes: int = 5 * 1024 * 1024) -> None:
        self.max_bytes = max_bytes
        self._chunks: deque[bytes] = deque()
        self._metas: deque[AudioChunkMeta] = deque()
        self._total_bytes = 0
        self._started_at: float | None = None

    def start_stream(self) -> None:
        self.clear()
        self._started_at = monotonic()

    def append_chunk(self, *, raw: bytes, seq: int, mime_type: str) -> None:
        if self._started_at is None:
            self._started_at = monotonic()

        self._chunks.append(raw)
        self._metas.append(
            AudioChunkMeta(
                seq=seq,
                size_bytes=len(raw),
                mime_type=mime_type,
                received_at=monotonic(),
            )
        )
        self._total_bytes += len(raw)
        self._trim_to_limit()

    def _trim_to_limit(self) -> None:
        while self._total_bytes > self.max_bytes and self._chunks:
            removed = self._chunks.popleft()
            self._total_bytes -= len(removed)
            if self._metas:
                self._metas.popleft()

    def clear(self) -> None:
        self._chunks.clear()
        self._metas.clear()
        self._total_bytes = 0
        self._started_at = None

    def concatenated_bytes(self) -> bytes:
        return b"".join(self._chunks)

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    def summary(self) -> dict[str, int | float]:
        first_at = self._metas[0].received_at if self._metas else None
        last_at = self._metas[-1].received_at if self._metas else None
        duration = 0.0
        if first_at is not None and last_at is not None:
            duration = max(0.0, last_at - first_at)

        return {
            "chunk_count": len(self._chunks),
            "buffered_bytes": self._total_bytes,
            "buffer_max_bytes": self.max_bytes,
            "duration_seconds_estimate": round(duration, 3),
        }
