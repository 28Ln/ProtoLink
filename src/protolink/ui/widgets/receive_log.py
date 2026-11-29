"""Serial receive view: QTableView over FrameTableModel.

Replaces the old ``QListWidget`` + delegate (which capped at 2000 rows and built a
QListWidgetItem per frame). The table is virtualized: the model mirrors the single
``FrameBuffer`` ring and renders only the rows the view asks for, so 50k frames
scroll without per-frame widgets. A ``QSortFilterProxyModel`` provides view-only
filtering without touching the raw evidence.

Public API (used by ``serial_panel`` and tests) is preserved:
append / set_paused / set_filter / set_mode / set_timestamps / set_auto_scroll /
clear_records / records / record_count / visible_count / inbound_count /
copy_text / export_text / export_jsonl / copy_to_clipboard.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import Mapping
from uuid import uuid4

from PySide6.QtCore import QModelIndex, QSortFilterProxyModel, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QLabel,
    QStackedWidget,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from protolink.core.transport import MessageDirection
from protolink.ui.models.frame_table_model import (
    FILTER_ROLE,
    FRAME_ID_ROLE,
    FrameRecord,
    FrameTableModel,
    frame_from_entry,
)

FRAME_ID_ROLE = FRAME_ID_ROLE
ROW_HEIGHT = 28
MAX_RECORDS = 50_000


@dataclass(frozen=True, slots=True)
class ReceiveRecord:
    """Backward-compatible frame payload accepted by ``ReceiveLogView.append``."""

    timestamp: datetime
    direction: MessageDirection
    payload: bytes
    metadata: Mapping[str, str]
    sequence: int

    @property
    def direction_label(self) -> str:
        return "↑ TX" if self.direction == MessageDirection.OUTBOUND else "↓ RX"

    @property
    def time_text(self) -> str:
        return self.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3]

    @property
    def hex_text(self) -> str:
        return " ".join(f"{byte:02X}" for byte in self.payload)

    @property
    def truncated_hex(self) -> str:
        if len(self.payload) <= 32:
            return self.hex_text
        return self.hex_text[: 32 * 3 - 1] + " …"

    @property
    def text_text(self) -> str:
        decoded = self.payload.decode("utf-8", errors="replace")
        printable = "".join(char if char.isprintable() else "·" for char in decoded)
        return printable if len(printable) <= 56 else printable[:55] + "…"

    def to_frame(self, *, frame_id: str | None = None) -> FrameRecord:
        return FrameRecord(
            frame_id=frame_id or uuid4().hex,
            timestamp=self.timestamp,
            direction=self.direction,
            payload=self.payload,
            summary=self.text_text or "(空帧)",
            checksum=(self.metadata or {}).get("checksum", "—") or "—",
            transaction_id=(self.metadata or {}).get("transaction_id"),
            sequence=self.sequence,
        )


class _FrameFilterProxy(QSortFilterProxyModel):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._needle = ""

    def set_needle(self, needle: str) -> None:
        needle = needle.strip().lower()
        if needle != self._needle:
            self._needle = needle
            self.invalidateFilter()

    def filterAcceptsRow(self, source_row: int, source_parent: QModelIndex) -> bool:  # noqa: N802
        if not self._needle:
            return True
        model = self.sourceModel()
        index = model.index(source_row, 3, source_parent)
        blob = model.data(index, FILTER_ROLE) or ""
        return self._needle in str(blob).lower()


def _direction_of(index) -> MessageDirection | None:
    if index.column() != 1:
        return None
    text = index.data(Qt.ItemDataRole.DisplayRole) or ""
    if "RX" in str(text):
        return MessageDirection.INBOUND
    if "TX" in str(text):
        return MessageDirection.OUTBOUND
    return None


class ReceiveLogView(QWidget):
    """Bounded receive log backed by FrameTableModel + a virtualized QTableView."""

    frame_selected = Signal(str)
    MAX_RECORDS = MAX_RECORDS

    def __init__(self, parent: QWidget | None = None, *, max_records: int | None = None) -> None:
        super().__init__(parent)
        self._max_records = max_records or self.MAX_RECORDS
        self._paused = False
        self._filter = ""
        self.display_mode = "hex"
        self.show_timestamps = True
        self.auto_scroll = True

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.empty_label = QLabel("还没有收到数据。打开串口后，接收帧会出现在这里。")
        self.empty_label.setObjectName("RxEmpty")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)

        from protolink.core.frame_buffer import FrameBuffer

        self.model = FrameTableModel(FrameBuffer(max_frames=self._max_records))
        self.proxy = _FrameFilterProxy(self)
        self.proxy.setSourceModel(self.model)

        self.table = QTableView()
        self.table.setObjectName("RxTable")
        self.table.setModel(self.proxy)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setWordWrap(False)
        self.table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(False)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(ROW_HEIGHT)
        self.table.verticalHeader().setMinimumSectionSize(ROW_HEIGHT)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)   # 时间
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)   # 向
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)   # 长度
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)  # 内容
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)   # 校验
        self.table.setColumnWidth(0, 108)
        self.table.setColumnWidth(1, 40)
        self.table.setColumnWidth(2, 44)
        self.table.setColumnWidth(4, 60)
        self.table.setMinimumHeight(240)

        self.stack.addWidget(self.empty_label)
        self.stack.addWidget(self.table)
        layout.addWidget(self.stack, 1)

        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)

        self._highlight_timer = QTimer(self)
        self._highlight_timer.setSingleShot(True)
        self._highlight_timer.timeout.connect(self._clear_highlight)
        self._highlight_frame_id: str | None = None

    # ------------------------------------------------------------- appending
    def append(self, record) -> None:
        frame = record.to_frame() if isinstance(record, ReceiveRecord) else record
        if not isinstance(frame, FrameRecord):
            return
        # Buffer always receives the frame (evidence preserved); the model only
        # mirrors it when the view is live.
        if self._paused:
            self.model.buffer.append(_frame_entry(frame))
            self._update_empty_state()
            return
        self.model.append(frame)
        self._highlight_frame_id = frame.frame_id
        self._highlight_timer.start(450)
        self._update_empty_state()
        if self.auto_scroll:
            self._scroll_to_bottom()

    def append_batch(self, frames: list) -> None:
        converted = [f.to_frame() if isinstance(f, ReceiveRecord) else f for f in frames]
        converted = [f for f in converted if isinstance(f, FrameRecord)]
        if not converted:
            return
        if self._paused:
            self.model.buffer.extend(_frame_entry(f) for f in converted)
            self._update_empty_state()
            return
        self.model.append_batch(converted)
        self._update_empty_state()
        if self.auto_scroll:
            self._scroll_to_bottom()

    def _scroll_to_bottom(self) -> None:
        bar = self.table.verticalScrollBar()
        bar.setValue(bar.maximum())

    # ------------------------------------------------------------- pause/view
    def set_paused(self, paused: bool) -> None:
        if paused == self._paused:
            return
        self._paused = paused
        if not paused:
            self.model.reload()
            self._scroll_to_bottom()
        self._update_empty_state()

    def is_paused(self) -> bool:
        return self._paused

    def set_filter(self, text: str) -> None:
        self._filter = text.strip().lower()
        self.proxy.set_needle(self._filter)
        self._update_empty_state()

    def set_mode(self, mode: str) -> None:
        if mode not in {"hex", "str", "dual", "both"}:
            mode = "hex"
        mode = "both" if mode == "dual" else mode
        self.display_mode = mode
        self.model.set_mode(mode)

    def set_timestamps(self, enabled: bool) -> None:
        self.show_timestamps = enabled
        self.table.setColumnHidden(0, not enabled)

    def set_auto_scroll(self, enabled: bool) -> None:
        self.auto_scroll = enabled

    def clear_records(self) -> None:
        self.model.buffer.clear()
        self.model.clear()
        self._highlight_frame_id = None
        self._update_empty_state()

    # --------------------------------------------------------------- queries
    def records(self) -> tuple[FrameRecord, ...]:
        return tuple(frame_from_entry(entry) for entry in self.model.buffer.snapshot())

    def record_count(self) -> int:
        return self.model.buffer.stats().retained_count

    def inbound_count(self) -> int:
        return sum(1 for record in self.records() if record.direction == MessageDirection.INBOUND)

    def visible_count(self) -> int:
        return self.proxy.rowCount()

    def stats(self):
        return self.model.stats()

    def downsampling_active(self) -> bool:
        return self.model.downsampling_active

    def dropped_count(self) -> int:
        return self.model.dropped_count

    def selected_frame_id(self) -> str | None:
        selection = self.table.selectionModel()
        if selection is None or not selection.hasSelection():
            return None
        rows = selection.selectedRows()
        if not rows:
            return None
        return rows[0].data(FRAME_ID_ROLE)

    # ---------------------------------------------------------------- export
    def copy_text(self) -> str:
        frame_id = self.selected_frame_id()
        if frame_id is not None:
            frame = self.model.frame_by_id(frame_id)
            if frame is not None:
                return frame.to_line(with_time=self.show_timestamps)
        return "\n".join(record.to_line(with_time=self.show_timestamps) for record in self.records())

    def export_text(self) -> str:
        header = "timestamp\tdirection\tpayload_hex\tbytes\n"
        rows = [
            f"{record.time_text}\t{record.direction.value}\t{record.hex_text}\t{record.length}"
            for record in self.records()
        ]
        return header + "\n".join(rows)

    def export_jsonl(self) -> str:
        return "\n".join(record.to_json() for record in self.records())

    def copy_to_clipboard(self) -> None:
        QGuiApplication.clipboard().setText(self.copy_text())

    # ---------------------------------------------------------------- events
    def _on_selection_changed(self, *_args) -> None:
        frame_id = self.selected_frame_id()
        if frame_id:
            self.frame_selected.emit(frame_id)

    def _update_empty_state(self) -> None:
        if self.proxy.rowCount():
            self.stack.setCurrentWidget(self.table)
            self.empty_label.hide()
            return
        self.stack.setCurrentWidget(self.empty_label)
        self.empty_label.show()
        if self._filter:
            self.empty_label.setText("没有匹配当前查找条件的帧。")
        elif self._paused:
            self.empty_label.setText(
                f"接收已暂停，后台仍保留 {self.record_count()} 帧；继续后恢复显示。"
            )
        elif self.record_count():
            self.empty_label.setText("接收已暂停渲染；继续后从缓冲重建，不会丢帧。")
        else:
            self.empty_label.setText("还没有收到数据。打开串口后，接收帧会出现在这里。")

    def _clear_highlight(self) -> None:
        self._highlight_frame_id = None
        self.table.viewport().update()


def _frame_entry(frame: FrameRecord):
    from protolink.ui.models.frame_table_model import _entry_from_frame

    return _entry_from_frame(frame)
