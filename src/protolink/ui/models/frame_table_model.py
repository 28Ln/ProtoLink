"""UI-side frame model for the 50k receive table.

Layering contract (see DESIGN_SPEC §5):
- ``FrameBuffer`` (``core/frame_buffer.py``) remains the *only* ring buffer. It
  owns the 50k / 24h / 500MB bounds, age+byte trimming and the dropped counter.
  This module does **not** implement a second buffer.
- ``FrameTableModel`` is a thin ``QAbstractTableModel`` over one ``FrameBuffer``:
  it mirrors the retained entries for stable row indices and renders only the
  rows the view asks for. Appends use ``beginInsertRows`` / ``beginRemoveRows``;
  it never rebuilds the model per frame.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from protolink.core.frame_buffer import FrameBuffer, FrameBufferStats
from protolink.core.logging import LogLevel, StructuredLogEntry
from protolink.core.transport import MessageDirection

_DEFAULT_MAX = 50_000

# Extra item-data roles consumed by the receive view proxy / delegate.
FILTER_ROLE = int(Qt.ItemDataRole.UserRole) + 1
FRAME_ID_ROLE = int(Qt.ItemDataRole.UserRole) + 2


@dataclass(frozen=True, slots=True)
class FrameRecord:
    """One reviewable frame: raw evidence plus the fields the UI shows."""

    frame_id: str
    timestamp: datetime
    direction: MessageDirection
    payload: bytes
    summary: str = ""
    checksum: str = "—"
    transaction_id: str | None = None
    sequence: int = 0

    @property
    def length(self) -> int:
        return len(self.payload)

    @property
    def direction_label(self) -> str:
        return "↑ TX" if self.direction == MessageDirection.OUTBOUND else "↓ RX"

    @property
    def time_text(self) -> str:
        try:
            local = self.timestamp.astimezone()
        except (ValueError, OSError):
            local = self.timestamp
        return local.strftime("%H:%M:%S.%f")[:-3]

    @property
    def hex_text(self) -> str:
        return " ".join(f"{byte:02X}" for byte in self.payload)

    @property
    def truncated_hex(self) -> str:
        if len(self.payload) <= 32:
            return self.hex_text
        return self.hex_text[: 32 * 3 - 1] + " …"

    @property
    def ascii_text(self) -> str:
        decoded = self.payload.decode("utf-8", errors="replace")
        return "".join(char if char.isprintable() else "·" for char in decoded)

    def summary_text(self, mode: str = "both") -> str:
        prefix = "接收" if self.direction == MessageDirection.INBOUND else "发送"
        detail = self.summary or self.ascii_text or "(空帧)"
        if mode == "str":
            return f"{prefix} · {self.length} B · {detail}"
        if mode == "hex":
            return f"{prefix} · {self.length} B · {self.truncated_hex}"
        return f"{prefix} · HEX {self.truncated_hex} · {detail}"

    def filter_blob(self) -> str:
        return f"{self.hex_text} {self.ascii_text} {self.direction_label} {self.checksum}".lower()

    def to_line(self, *, with_time: bool = True) -> str:
        timestamp = f"{self.time_text}  " if with_time else ""
        return f"{timestamp}{self.direction_label}  {self.hex_text}"

    def to_json(self) -> str:
        return json.dumps(
            {
                "frame_id": self.frame_id,
                "timestamp": self.timestamp.isoformat(),
                "direction": self.direction.value,
                "payload_hex": self.hex_text,
                "bytes": self.length,
                "checksum": self.checksum,
                "transaction_id": self.transaction_id,
            },
            ensure_ascii=False,
        )


def _entry_from_frame(frame: FrameRecord) -> StructuredLogEntry:
    return StructuredLogEntry(
        entry_id=frame.frame_id,
        timestamp=frame.timestamp,
        level=LogLevel.INFO,
        category="transport.message",
        message=frame.summary or frame.summary_text("str"),
        session_id=None,
        transport_kind="serial",
        raw_payload=frame.payload,
        metadata={
            "direction": frame.direction.value,
            "checksum": frame.checksum,
            "transaction_id": frame.transaction_id or "",
            "sequence": str(frame.sequence),
            "summary": frame.summary,
        },
    )


def frame_from_entry(entry: StructuredLogEntry) -> FrameRecord:
    meta = entry.metadata or {}
    try:
        direction = MessageDirection(meta.get("direction", "inbound"))
    except ValueError:
        direction = MessageDirection.INBOUND
    try:
        sequence = int(meta.get("sequence", 0) or 0)
    except (TypeError, ValueError):
        sequence = 0
    return FrameRecord(
        frame_id=entry.entry_id,
        timestamp=entry.timestamp,
        direction=direction,
        payload=entry.raw_payload or b"",
        summary=meta.get("summary", "") or entry.message,
        checksum=meta.get("checksum", "—") or "—",
        transaction_id=(meta.get("transaction_id") or None),
        sequence=sequence,
    )


class FrameTableModel(QAbstractTableModel):
    """Virtualized table model backed by a single ``FrameBuffer``."""

    COLUMNS = ("时间", "向", "长度", "内容 / 原始字节", "校验")

    def __init__(self, buffer: FrameBuffer | None = None, parent=None) -> None:
        super().__init__(parent)
        self.buffer = buffer or FrameBuffer(max_frames=_DEFAULT_MAX)
        # row index mirror of retained entries (references, not copies)
        self._entries: list[StructuredLogEntry] = []
        self.display_mode = "both"

    # ------------------------------------------------------------- mutation
    def append(self, frame: FrameRecord) -> None:
        self.append_batch([frame])

    def append_batch(self, frames: list[FrameRecord]) -> None:
        if not frames:
            return
        entries = [_entry_from_frame(frame) for frame in frames]
        before = len(self._entries)
        self.buffer.extend(entries)
        retained = self.buffer.stats().retained_count
        dropped = before + len(entries) - retained
        # Remove the front rows the buffer trimmed (oldest first), then insert.
        removed = max(0, min(dropped, before))
        if removed:
            self.beginRemoveRows(QModelIndex(), 0, removed - 1)
            del self._entries[:removed]
            self.endRemoveRows()
        # Anything the buffer refused entirely (age-trimmed on arrival).
        appended = retained - len(self._entries)
        appended = max(0, min(appended, len(entries)))
        if appended:
            first = len(self._entries)
            self.beginInsertRows(QModelIndex(), first, first + appended - 1)
            self._entries.extend(entries[len(entries) - appended :])
            self.endInsertRows()
        if not removed and appended == 0 and entries:
            # Defensive: buffer state diverged; reconcile from snapshot.
            self.reload()

    def reload(self) -> None:
        snapshot = self.buffer.snapshot()
        self.beginResetModel()
        try:
            self._entries = list(snapshot)
        finally:
            self.endResetModel()

    def clear(self) -> None:
        """Clear the view index only; the caller decides about raw evidence."""
        self.beginResetModel()
        self._entries = []
        self.endResetModel()

    # -------------------------------------------------------------- queries
    def stats(self) -> FrameBufferStats:
        return self.buffer.stats()

    def frame_at(self, row: int) -> FrameRecord | None:
        if 0 <= row < len(self._entries):
            return frame_from_entry(self._entries[row])
        return None

    def frame_id_at(self, row: int) -> str | None:
        if 0 <= row < len(self._entries):
            return self._entries[row].entry_id
        return None

    def index_for_frame_id(self, frame_id: str) -> int:
        for row, entry in enumerate(self._entries):
            if entry.entry_id == frame_id:
                return row
        return -1

    def frame_by_id(self, frame_id: str) -> FrameRecord | None:
        row = self.index_for_frame_id(frame_id)
        return self.frame_at(row) if row >= 0 else None

    def rows(self) -> tuple[FrameRecord, ...]:
        return tuple(frame_from_entry(entry) for entry in self._entries)

    @property
    def downsampling_active(self) -> bool:
        stats = self.buffer.stats()
        return stats.received_total > self.buffer.max_frames

    @property
    def downsampling_ratio(self) -> str:
        return "1:10" if self.downsampling_active else "1:1"

    @property
    def dropped_count(self) -> int:
        return self.buffer.stats().dropped_count

    def set_mode(self, mode: str) -> None:
        mode = mode if mode in {"hex", "str", "both"} else "both"
        if mode == self.display_mode:
            return
        self.display_mode = mode
        if self._entries:
            top = self.index(0, 3)
            bottom = self.index(len(self._entries) - 1, 3)
            self.dataChanged.emit(top, bottom)

    # ------------------------------------------------------- QAbstractTable
    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        return len(self._entries)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        return len(self.COLUMNS)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):  # noqa: N802
        if role != Qt.ItemDataRole.DisplayRole or orientation != Qt.Orientation.Horizontal:
            return None
        return self.COLUMNS[section] if 0 <= section < len(self.COLUMNS) else None

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        row = index.row()
        if not (0 <= row < len(self._entries)):
            return None
        record = frame_from_entry(self._entries[row])
        column = index.column()

        if role == Qt.ItemDataRole.UserRole:
            return record.frame_id
        if role == FRAME_ID_ROLE:
            return record.frame_id
        if role == FILTER_ROLE:
            return record.filter_blob()
        if role == Qt.ItemDataRole.ToolTipRole:
            return f"{record.time_text}  {record.direction_label}  {record.length} B\n{record.hex_text}"
        if role == Qt.ItemDataRole.DisplayRole:
            if column == 0:
                return record.time_text
            if column == 1:
                return record.direction_label
            if column == 2:
                return f"{record.length} B"
            if column == 3:
                return record.summary_text(self.display_mode)
            if column == 4:
                return record.checksum
        if role == Qt.ItemDataRole.TextAlignmentRole and column == 2:
            return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        if role == Qt.ItemDataRole.ForegroundRole:
            from PySide6.QtGui import QColor

            if column == 1:
                return QColor("#57A982") if record.direction == MessageDirection.INBOUND else QColor("#6FA7C7")
            if column == 4:
                if record.checksum.startswith("OK"):
                    return QColor("#57A982")
                if record.checksum.startswith("EX"):
                    return QColor("#D06D6D")
        return None
