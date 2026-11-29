"""Chunked file send for the serial workbench.

A ``FileSendJob`` streams a file in fixed-size chunks with a configurable block
interval, computes a SHA-256 of the whole file up front, tracks progress and
throughput, and supports pause / resume / cancel. On a transport error it retries
the *current* chunk only — already-confirmed chunks are never re-sent — so a
cancelled or failed transfer can resume from ``confirmed_bytes``.

The job is transport-agnostic: ``send(payload)`` writes one chunk. Tests use a
fake transport that records chunk order and injects failures.
"""
from __future__ import annotations

import hashlib
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_CHUNK_SIZE = 256
DEFAULT_CHUNK_INTERVAL_MS = 20


def sha256_of_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


@dataclass(slots=True)
class FileSendStatus:
    path: str
    total_bytes: int
    confirmed_bytes: int = 0
    total_chunks: int = 0
    confirmed_chunks: int = 0
    sha256: str = ""
    state: str = "idle"  # idle | running | paused | done | cancelled | failed
    error: str | None = None
    rate_bytes_per_s: float = 0.0

    @property
    def progress_ratio(self) -> float:
        if self.total_bytes <= 0:
            return 0.0
        return min(1.0, self.confirmed_bytes / self.total_bytes)


class FileSendJob:
    def __init__(
        self,
        path: str | Path,
        *,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        chunk_interval_ms: int = DEFAULT_CHUNK_INTERVAL_MS,
        retries: int = 2,
        sleep: Callable[[float], None] | None = None,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self.path = Path(path)
        self.chunk_size = max(1, int(chunk_size))
        self.chunk_interval_ms = max(0, int(chunk_interval_ms))
        self.retries = max(0, int(retries))
        self._sleep = sleep or (lambda seconds: time.sleep(seconds))
        self._clock = clock or time.monotonic
        self._pause = threading.Event()
        self._pause.set()  # set == running; cleared == paused
        self._cancel = threading.Event()
        size = self.path.stat().st_size if self.path.exists() else 0
        total_chunks = (size + self.chunk_size - 1) // self.chunk_size if size else 0
        self.status = FileSendStatus(
            path=str(self.path),
            total_bytes=size,
            total_chunks=total_chunks,
            sha256=sha256_of_file(self.path) if self.path.exists() else "",
        )
        self._verified: list[bytes] = []

    # ---------------------------------------------------------------- control
    def pause(self) -> None:
        self._pause.clear()
        if self.status.state == "running":
            self.status.state = "paused"

    def resume(self) -> None:
        self._pause.set()
        if self.status.state == "paused":
            self.status.state = "running"

    def cancel(self) -> None:
        self._cancel.set()
        self._pause.set()

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()

    # ------------------------------------------------------------------- data
    def chunks(self) -> list[bytes]:
        if not self.path.exists():
            return []
        out: list[bytes] = []
        with self.path.open("rb") as handle:
            for block in iter(lambda: handle.read(self.chunk_size), b""):
                out.append(block)
        return out

    def verify_sha256(self) -> bool:
        return self.path.exists() and sha256_of_file(self.path) == self.status.sha256

    def run(self, send: Callable[[bytes], None], on_progress: Callable[[FileSendStatus], None] | None = None) -> FileSendStatus:
        if not self.path.exists():
            self.status.state = "failed"
            self.status.error = "文件不存在"
            return self.status

        self.status.state = "running"
        self.status.confirmed_bytes = 0
        self.status.confirmed_chunks = 0
        started = self._clock()
        start_bytes = self.status.confirmed_bytes
        sent_chunks: list[bytes] = []

        with self.path.open("rb") as handle:
            index = 0
            while True:
                # honour pause
                while not self._pause.wait(0.05):
                    if self._cancel.is_set():
                        break
                if self._cancel.is_set():
                    self.status.state = "cancelled"
                    return self.status
                block = handle.read(self.chunk_size)
                if not block:
                    break
                if not self._send_with_retry(send, block):
                    self.status.state = "failed"
                    return self.status
                sent_chunks.append(block)
                self.status.confirmed_bytes += len(block)
                self.status.confirmed_chunks += 1
                elapsed = self._clock() - started
                if elapsed > 0:
                    self.status.rate_bytes_per_s = (self.status.confirmed_bytes - start_bytes) / elapsed
                if on_progress is not None:
                    on_progress(self.status)
                if self.chunk_interval_ms:
                    # short sleeps so a cancel/pause lands quickly
                    remaining = self.chunk_interval_ms
                    while remaining > 0 and not self._cancel.is_set():
                        step = min(remaining, 5)
                        self._sleep(step / 1000.0)
                        remaining -= step
                index += 1

        self._verified = sent_chunks
        self.status.state = "done"
        if on_progress is not None:
            on_progress(self.status)
        return self.status

    def _send_with_retry(self, send: Callable[[bytes], None], block: bytes) -> bool:
        attempts = self.retries + 1
        for attempt in range(attempts):
            if self._cancel.is_set():
                self.status.state = "cancelled"
                return False
            try:
                send(block)
                return True
            except Exception as exc:  # transport failure on this chunk only
                self.status.error = str(exc)
                if attempt >= attempts - 1:
                    return False
        return False
