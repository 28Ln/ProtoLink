from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from protolink.core.frame_buffer import FrameBuffer, estimate_entry_bytes
from protolink.core.logging import LogLevel, StructuredLogEntry


def _entry(*, timestamp: datetime | None = None, payload: bytes = b"", message: str = "frame") -> StructuredLogEntry:
    return StructuredLogEntry(
        entry_id=uuid4().hex,
        timestamp=timestamp or datetime.now(UTC),
        level=LogLevel.INFO,
        category="transport.message",
        message=message,
        raw_payload=payload,
    )


def test_frame_buffer_survives_184k_inserts_with_bounded_retention() -> None:
    buffer = FrameBuffer(max_frames=50_000)
    entry = _entry()
    for _ in range(184_320):
        buffer.append(entry)

    stats = buffer.stats()
    assert stats.received_total == 184_320
    assert stats.retained_count == 50_000
    assert stats.dropped_count == 134_320
    assert len(buffer.snapshot()) == 50_000
    assert stats.oldest_at is not None


def test_frame_buffer_age_and_byte_limits_are_independent() -> None:
    now = datetime(2026, 11, 28, 12, 0, tzinfo=UTC)
    buffer = FrameBuffer(
        max_frames=100,
        max_age=timedelta(hours=24),
        max_bytes=1024 * 1024,
    )
    buffer.append(_entry(timestamp=now - timedelta(hours=30)), now=now)
    buffer.append(_entry(timestamp=now - timedelta(hours=2)), now=now)
    buffer.append(_entry(timestamp=now, payload=b"x" * 600_000), now=now)
    buffer.append(_entry(timestamp=now, payload=b"y" * 600_000), now=now)

    stats = buffer.stats(now=now)
    assert stats.retained_count == 1
    assert stats.dropped_count == 3
    assert stats.estimated_bytes == estimate_entry_bytes(buffer.snapshot(now=now)[0])


def test_frame_buffer_batches_notification_for_64_frames() -> None:
    buffer = FrameBuffer()
    seen: list[int] = []
    buffer.subscribe(lambda: seen.append(len(seen)))
    buffer.extend(_entry() for _ in range(64))
    assert seen == [0]
    assert buffer.stats().received_total == 64


def test_frame_buffer_clear_preserves_counters() -> None:
    buffer = FrameBuffer(max_frames=10)
    for _ in range(12):
        buffer.append(_entry())
    stats = buffer.stats()
    assert stats.received_total == 12 and stats.dropped_count == 2
    buffer.clear()
    after = buffer.stats()
    assert after.retained_count == 0
    assert after.received_total == 12
    assert after.dropped_count == 2
