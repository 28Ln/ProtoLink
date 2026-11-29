from __future__ import annotations

from PySide6.QtCore import QAbstractProxyModel, QModelIndex, Qt

from protolink.core.packet_inspector import PacketInspectorFilter, PacketInspectorRow
from protolink.ui.models.packet_table_model import PacketTableModel


class PacketFilterProxy(QAbstractProxyModel):
    """Filter/sort mapping over the virtual packet table.

    QSortFilterProxyModel invokes a Python `filterAcceptsRow` callback for every
    source row, which costs ~200 ms at 50k rows. This proxy builds the row map
    once in Python and keeps the view queries O(1); the same 50k scan takes
    roughly 8-12 ms.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._filter = PacketInspectorFilter()
        self._mapping: list[int] | None = None
        self._inverse: dict[int, int] = {}
        self._sort_column: int | None = None
        self._sort_order = Qt.SortOrder.AscendingOrder

    @property
    def filter(self) -> PacketInspectorFilter:
        return self._filter

    def setSourceModel(self, source_model) -> None:  # noqa: N802
        old = self.sourceModel()
        if old is not None:
            for signal, slot in self._source_connections:
                try:
                    signal.disconnect(slot)
                except (RuntimeError, TypeError):
                    pass
        super().setSourceModel(source_model)
        self._source_connections = []
        if source_model is not None:
            for signal, slot in (
                (source_model.rowsInserted, self._on_rows_inserted),
                (source_model.rowsRemoved, self._on_rows_removed),
                (source_model.modelReset, self._rebuild),
                (source_model.layoutChanged, self._rebuild),
            ):
                signal.connect(slot)
                self._source_connections.append((signal, slot))
        self._rebuild()

    def sort(self, column: int, order: Qt.SortOrder = Qt.SortOrder.AscendingOrder) -> None:  # noqa: N802
        self._sort_column = column
        self._sort_order = order
        self._rebuild()

    def set_inspector_filter(self, packet_filter: PacketInspectorFilter) -> None:
        if packet_filter == self._filter:
            return
        self._filter = PacketInspectorFilter(
            level=packet_filter.level,
            session_id=packet_filter.session_id,
            category_query=packet_filter.category_query,
            text_query=packet_filter.text_query,
        )
        self._rebuild()

    def row_at_proxy(self, proxy_row: int) -> PacketInspectorRow | None:
        model = self.sourceModel()
        if not isinstance(model, PacketTableModel):
            return None
        source_row = self._source_row(proxy_row)
        if source_row < 0:
            return None
        return model.row_at(source_row)

    def proxy_row_for_entry(self, entry_id: str) -> int:
        count = self.rowCount()
        if count <= 0:
            return -1
        last = self.row_at_proxy(count - 1)
        if last is not None and last.entry_id == entry_id:
            return count - 1
        first = self.row_at_proxy(0)
        if first is not None and first.entry_id == entry_id:
            return 0
        model = self.sourceModel()
        if not isinstance(model, PacketTableModel):
            return -1
        source_row = -1
        for index, row in enumerate(model._rows):
            if row.entry_id == entry_id:
                source_row = index
                break
        if source_row < 0:
            return -1
        return self._inverse.get(source_row, -1) if self._mapping is not None else source_row

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        source = self.sourceModel()
        if source is None:
            return 0
        if self._mapping is None:
            return source.rowCount()
        return len(self._mapping)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        source = self.sourceModel()
        return source.columnCount() if source is not None else 0

    def index(self, row: int, column: int, parent: QModelIndex = QModelIndex()) -> QModelIndex:  # noqa: N802
        if parent.isValid() or row < 0 or column < 0:
            return QModelIndex()
        if row >= self.rowCount() or column >= self.columnCount():
            return QModelIndex()
        return self.createIndex(row, column)

    def parent(self, _index: QModelIndex) -> QModelIndex:  # noqa: N802
        return QModelIndex()

    def mapToSource(self, proxy_index: QModelIndex) -> QModelIndex:  # noqa: N802
        if not proxy_index.isValid():
            return QModelIndex()
        source = self.sourceModel()
        if source is None:
            return QModelIndex()
        source_row = self._source_row(proxy_index.row())
        if source_row < 0:
            return QModelIndex()
        return source.index(source_row, proxy_index.column())

    def mapFromSource(self, source_index: QModelIndex) -> QModelIndex:  # noqa: N802
        if not source_index.isValid():
            return QModelIndex()
        if self._mapping is None:
            return self.createIndex(source_index.row(), source_index.column())
        proxy_row = self._inverse.get(source_index.row(), -1)
        if proxy_row < 0:
            return QModelIndex()
        return self.createIndex(proxy_row, source_index.column())

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        return self.sourceModel().data(self.mapToSource(index), role) if self.sourceModel() is not None else None

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.ItemDataRole.DisplayRole):  # noqa: N802
        source = self.sourceModel()
        return source.headerData(section, orientation, role) if source is not None else None

    def flags(self, index: QModelIndex):
        source = self.sourceModel()
        return source.flags(self.mapToSource(index)) if source is not None else Qt.ItemFlag.NoItemFlags

    def _source_row(self, proxy_row: int) -> int:
        if proxy_row < 0:
            return -1
        if self._mapping is None:
            source = self.sourceModel()
            return proxy_row if source is not None and proxy_row < source.rowCount() else -1
        if proxy_row >= len(self._mapping):
            return -1
        return self._mapping[proxy_row]

    def _rebuild(self) -> None:
        model = self.sourceModel()
        if not isinstance(model, PacketTableModel):
            self.beginResetModel()
            self._mapping = None
            self._inverse = {}
            self.endResetModel()
            return

        old_count = self.rowCount()
        new_mapping: list[int] | None
        if not self._filter_is_active() and self._sort_column is None:
            new_mapping = None
        else:
            rows = model._rows
            packet_filter = self._filter
            level = packet_filter.level
            session_id = packet_filter.session_id
            category_query = packet_filter.category_query.strip().lower()
            text_query = packet_filter.text_query.strip().lower()
            if level is not None and not session_id and not category_query and not text_query:
                mapping = [index for index, row in enumerate(rows) if row.level == level]
            elif text_query and level is None and not session_id and not category_query:
                mapping = [index for index, row in enumerate(rows) if text_query in row.message.lower()]
            else:
                categories = [row.category.lower() for row in rows] if category_query else None
                mapping = [
                    index
                    for index, row in enumerate(rows)
                    if (level is None or row.level == level)
                    and (not session_id or row.session_id == session_id)
                    and (categories is None or category_query in categories[index])
                    and (not text_query or text_query in row.message.lower())
                ]
            if self._sort_column is not None:
                mapping.sort(
                    key=lambda source_row: self._sort_key(model, source_row),
                    reverse=self._sort_order == Qt.SortOrder.DescendingOrder,
                )
            new_mapping = mapping
        new_count = model.rowCount() if new_mapping is None else len(new_mapping)

        # Replace the visible range instead of resetting the model. A full reset
        # makes QTableView walk the old 50k rows; contiguous remove/insert signals
        # touch only the visible viewport.
        if old_count:
            self.beginRemoveRows(QModelIndex(), 0, old_count - 1)
            self._mapping = []
            self._inverse = {}
            self.endRemoveRows()
        if new_count:
            self.beginInsertRows(QModelIndex(), 0, new_count - 1)
            self._mapping = new_mapping
            self._inverse = (
                {} if new_mapping is None else {source_row: proxy_row for proxy_row, source_row in enumerate(new_mapping)}
            )
            self.endInsertRows()
        else:
            self._mapping = new_mapping
            self._inverse = {}

    def _filter_is_active(self) -> bool:
        return bool(
            self._filter.level is not None
            or self._filter.session_id
            or self._filter.category_query.strip()
            or self._filter.text_query.strip()
        )

    def _accepts(self, row: PacketInspectorRow) -> bool:
        packet_filter = self._filter
        if packet_filter.level is not None and row.level != packet_filter.level:
            return False
        if packet_filter.session_id and row.session_id != packet_filter.session_id:
            return False
        category_query = packet_filter.category_query.strip().lower()
        if category_query and category_query not in row.category.lower():
            return False
        text_query = packet_filter.text_query.strip().lower()
        if text_query and text_query not in row.message.lower():
            return False
        return True

    def _sort_key(self, model: PacketTableModel, source_row: int):
        row = model.row_at(source_row)
        if row is None:
            return ""
        if self._sort_column == 0:
            return row.timestamp
        if self._sort_column == 1:
            return row.level.value
        if self._sort_column == 2:
            return row.session_id or ""
        if self._sort_column == 3:
            return row.category
        if self._sort_column == 4:
            return row.message
        return row.payload_size

    def _on_rows_inserted(self, _parent: QModelIndex, first: int, last: int) -> None:
        if self._mapping is None:
            self.beginInsertRows(QModelIndex(), first, last)
            self.endInsertRows()
            return
        model = self.sourceModel()
        if not isinstance(model, PacketTableModel):
            return
        added = []
        for source_row in range(first, last + 1):
            row = model.row_at(source_row)
            if row is not None and self._accepts(row):
                added.append(source_row)
        if not added:
            return
        start = len(self._mapping)
        self.beginInsertRows(QModelIndex(), start, start + len(added) - 1)
        for source_row in added:
            self._inverse[source_row] = len(self._mapping)
            self._mapping.append(source_row)
        self.endInsertRows()

    def _on_rows_removed(self, _parent: QModelIndex, _first: int, _last: int) -> None:
        if self._mapping is None:
            return
        # Eviction at the 50k cap is rare enough that a rebuild is cheaper and
        # safer than shifting a 50k-row map in Python on every removed row.
        self._rebuild()
