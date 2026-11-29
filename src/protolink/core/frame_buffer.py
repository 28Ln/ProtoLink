from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from protolink.core.logging import StructuredLogEntry


@dataclass(frozen=True, slots=True)
class FrameBufferStats:
    received_total: int
    retained_count: int
    dropped_count: int
    estimated_bytes: int
    oldest_at: datetime | None
    newest_at: datetime | None


def estimate_entry_bytes(entry: StructuredLogEntry) -> int:
    """Cheap retention estimate; deliberately conservative, not an allocator metric."""
    size = 160
    size += len(entry.entry_id.encode("utf-8"))
    size += len(entry.category.encode("utf-8"))
    size += len(entry.message.encode("utf-8"))
    size += len((entry.session_id or "").encode("utf-8"))
    size += len((entry.transport_kind or "").encode("utf-8"))
    size += len(entry.raw_payload or b"")
    size += sum(len(str(key)) + len(str(value)) for key, value in entry.metadata.items())
    return size


class FrameBuffer:
    """Count/age/byte bounded ring buffer with batch notification.

    Evidence persistence is intentionally outside this class: the buffer only decides
    what remains reviewable in memory. A caller can stream evicted entries to disk.
    """

    def __init__(
        self,
        *,
        max_frames: int = 50_000,
        max_age: timedelta = timedelta(hours=24),
        max_bytes: int = 500 * 1024 * 1024,
    ) -> None:
        self.max_frames = max(1, max_frames)
        self.max_age = max_age
        self.max_bytes = max(1, max_bytes)
        self._items: deque[tuple[StructuredLogEntry, int]] = deque()
        self._estimated_bytes = 0
        self._received_total = 0
        self._dropped_count = 0
        self._listeners: list[Callable[[], None]] = []

    def subscribe(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(listener)

        def unsubscribe() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return unsubscribe

    def append(self, entry: StructuredLogEntry, *, now: datetime | None = None) -> None:
        self.extend((entry,), now=now)

    def extend(self, entries: Iterable[StructuredLogEntry], *, now: datetime | None = None) -> None:
        changed = False
        for entry in entries:
            changed = True
            self._received_total += 1
            size = estimate_entry_bytes(entry)
            self._items.append((entry, size))
            self._estimated_bytes += size
        if not changed:
            return
        self._trim(now)
        self._notify()

    def snapshot(self, *, now: datetime | None = None) -> tuple[StructuredLogEntry, ...]:
        self._trim(now)
        return tuple(entry for entry, _size in self._items)

    def clear(self) -> None:
        """Drop the in-memory ring only.

        This clears what is reviewable in the UI. It does not touch the separate
        raw-evidence store (24h / 500MB), and it keeps the monotonic
        ``received_total`` / ``dropped_count`` history so counters never rewind.
        """
        if not self._items:
            return
        self._items.clear()
        self._estimated_bytes = 0
        self._notify()

    def stats(self, *, now: datetime | None = None) -> FrameBufferStats:
        self._trim(now)
        oldest = self._items[0][0].timestamp if self._items else None
        newest = self._items[-1][0].timestamp if self._items else None
        return FrameBufferStats(
            received_total=self._received_total,
            retained_count=len(self._items),
            dropped_count=self._dropped_count,
            estimated_bytes=self._estimated_bytes,
            oldest_at=oldest,
            newest_at=newest,
        )

    def _trim(self, now: datetime | None) -> None:
        current = now or datetime.now(UTC)
        if current.tzinfo is None:
            current = current.replace(tzinfo=UTC)
        while self._items and self._is_older_than(self._items[0][0], current):
            self._drop_oldest()
        while len(self._items) > self.max_frames:
            self._drop_oldest()
        while self._estimated_bytes > self.max_bytes and self._items:
            self._drop_oldest()

    def _is_older_than(self, entry: StructuredLogEntry, now: datetime) -> bool:
        timestamp = entry.timestamp
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=UTC)
        return timestamp < now - self.max_age

    def _drop_oldest(self) -> None:
        entry, size = self._items.popleft()
        self._estimated_bytes -= size
        self._dropped_count += 1

    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()
