from __future__ import annotations

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from protolink.core.logging import LogLevel
from protolink.core.packet_inspector import PacketInspectorRow, PacketInspectorState
from protolink.ui.text import log_level_text


class PacketTableModel(QAbstractTableModel):
    """All inspector rows; filtering and sorting live in the proxy, not the data source."""

    COLUMNS = ("时间", "级别", "会话", "类别", "消息", "负载")

    def __init__(self, inspector: PacketInspectorState, parent=None) -> None:
        super().__init__(parent)
        self.inspector = inspector
        self._rows: list[PacketInspectorRow] = []
        self.refresh()

    def reload(self) -> None:
        """Rebuild from the inspector after a paused view resumes."""
        self.beginResetModel()
        try:
            self._rows = self.inspector.all_rows()
        finally:
            self.endResetModel()

    def refresh(self) -> None:
        rows = None
        if self._rows and len(self.inspector) == len(self._rows) + 1:
            latest = self.inspector.latest_entry()
            if latest is not None and latest.entry_id != self._rows[-1].entry_id:
                row = self.inspector.row_for_entry(latest)
                self.beginInsertRows(QModelIndex(), len(self._rows), len(self._rows))
                self._rows.append(row)
                self.endInsertRows()
                return
        if self._rows and len(self.inspector) == len(self._rows):
            latest = self.inspector.latest_entry()
            if latest is not None and latest.entry_id != self._rows[-1].entry_id:
                self.beginRemoveRows(QModelIndex(), 0, 0)
                self._rows.pop(0)
                self.endRemoveRows()
                row = self.inspector.row_for_entry(latest)
                self.beginInsertRows(QModelIndex(), len(self._rows), len(self._rows))
                self._rows.append(row)
                self.endInsertRows()
                return
        rows = self.inspector.all_rows()
        old = self._rows
        if not old:
            self.beginResetModel()
            self._rows = rows
            self.endResetModel()
            return

        old_ids = [row.entry_id for row in old]
        new_ids = [row.entry_id for row in rows]
        if len(rows) >= len(old) and new_ids[: len(old_ids)] == old_ids:
            if len(rows) == len(old):
                self._rows = rows
                if rows:
                    top = self.index(0, 0)
                    bottom = self.index(len(rows) - 1, len(self.COLUMNS) - 1)
                    self.dataChanged.emit(top, bottom)
                return
            first = len(old)
            self.beginInsertRows(QModelIndex(), first, len(rows) - 1)
            self._rows = rows
            self.endInsertRows()
            return

        self.beginResetModel()
        self._rows = rows
        self.endResetModel()

    def row_at(self, row: int) -> PacketInspectorRow | None:
        if 0 <= row < len(self._rows):
            return self._rows[row]
        return None

    def entry_id_at(self, row: int) -> str | None:
        row_data = self.row_at(row)
        return row_data.entry_id if row_data is not None else None

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        return len(self._rows)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        return len(self.COLUMNS)

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.ItemDataRole.DisplayRole):  # noqa: N802
        if role != Qt.ItemDataRole.DisplayRole or orientation != Qt.Orientation.Horizontal:
            return None
        if 0 <= section < len(self.COLUMNS):
            return self.COLUMNS[section]
        return None

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        row_data = self.row_at(index.row())
        if row_data is None:
            return None
        column = index.column()

        if role == Qt.ItemDataRole.UserRole:
            return row_data.entry_id
        if role == Qt.ItemDataRole.ToolTipRole:
            return self._full_text(row_data)
        if role == Qt.ItemDataRole.DisplayRole:
            if column == 0:
                return row_data.timestamp.strftime("%H:%M:%S")
            if column == 1:
                return log_level_text(row_data.level)
            if column == 2:
                return row_data.session_id[:8] if row_data.session_id else "-"
            if column == 3:
                return row_data.category
            if column == 4:
                return row_data.message
            if column == 5:
                return f"{row_data.payload_size}B" if row_data.payload_size else "-"
        if role == Qt.ItemDataRole.TextAlignmentRole and column == 5:
            return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return None

    @staticmethod
    def _full_text(row: PacketInspectorRow) -> str:
        session = row.session_id[:8] if row.session_id else "-"
        return (
            f"{row.timestamp.strftime('%H:%M:%S')}  {log_level_text(row.level)}  "
            f"{session}  {row.category}  {row.message}"
        )
