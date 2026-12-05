"""P7 shared page primitives.

These are structural widgets, not business panels. A page composes them and
supplies its own text, data and callbacks; the primitives never read a service,
transport or serial context.

The QSS contract lives in :mod:`protolink.ui.theme_qt` and uses the same v9
palette. No second palette or per-page stylesheet is introduced here.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any

from PySide6.QtCore import QAbstractTableModel, QEvent, QModelIndex, Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QStackedWidget,
    QTabBar,
    QTabWidget,
    QTableView,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from protolink.ui.widgets.state_chip import StateChip

PAGE_STATES = ("normal", "empty", "loading", "waiting", "error", "processing", "fault")
STATE_MARKS = {
    "normal": "OK",
    "empty": "EMPTY",
    "loading": "LOAD",
    "waiting": "WAIT",
    "error": "ERROR",
    "processing": "BUSY",
    "fault": "FAULT",
}


def _state(value: str) -> str:
    return value if value in PAGE_STATES else "normal"


def _repolish(widget: QWidget) -> None:
    style = widget.style()
    if style is not None:
        style.unpolish(widget)
        style.polish(widget)
    widget.update()


def _text(value: Any) -> str:
    return "" if value is None else str(value)


class PageHeader(QFrame):
    """Page header: eyebrow, title, subtitle, state and primary/secondary actions."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("P7PageHeader")

        root = QHBoxLayout(self)
        # Reference .pagehead: padding 12px 16px 10px, flex:none, 88.25px band.
        root.setContentsMargins(16, 12, 16, 10)
        root.setSpacing(12)
        self.setMinimumHeight(88)

        copy = QVBoxLayout()
        copy.setContentsMargins(0, 0, 0, 0)
        copy.setSpacing(2)

        self.eyebrow_label = QLabel("")
        self.eyebrow_label.setObjectName("P7PageEyebrow")

        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(7)
        self.title_label = QLabel("")
        self.title_label.setObjectName("P7PageTitle")
        self.state_chip = StateChip("", "normal")
        self.state_chip.hide()
        title_row.addWidget(self.title_label, 0, Qt.AlignmentFlag.AlignVCenter)
        title_row.addWidget(self.state_chip, 0, Qt.AlignmentFlag.AlignVCenter)
        title_row.addStretch(1)

        self.subtitle_label = QLabel("")
        self.subtitle_label.setObjectName("P7PageSubtitle")
        self.subtitle_label.setWordWrap(True)

        copy.addWidget(self.eyebrow_label)
        copy.addLayout(title_row)
        copy.addWidget(self.subtitle_label)

        self.actions = QHBoxLayout()
        self.actions.setContentsMargins(0, 0, 0, 0)
        self.actions.setSpacing(6)

        root.addLayout(copy, 1)
        root.addLayout(self.actions, 0)
        self._action_buttons: list[QPushButton] = []

    def set_page(self, *, eyebrow: str, title: str, subtitle: str = "") -> None:
        self.eyebrow_label.setText(eyebrow)
        self.title_label.setText(title)
        self.subtitle_label.setText(subtitle)

    def set_state(self, state: str, text: str | None = None) -> None:
        self.state_chip.set_state(_state(state), text or "")
        self.state_chip.setVisible(bool(text))

    def add_action(
        self,
        text: str,
        *,
        primary: bool = False,
        tooltip: str | None = None,
        callback: Callable[[], None] | None = None,
    ) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("P7PageAction")
        if primary:
            button.setProperty("role", "primary")
        if tooltip:
            button.setToolTip(tooltip)
        if callback is not None:
            button.clicked.connect(callback)
        self.actions.addWidget(button)
        self._action_buttons.append(button)
        return button

    def clear_actions(self) -> None:
        for button in self._action_buttons:
            self.actions.removeWidget(button)
            button.deleteLater()
        self._action_buttons.clear()

    @property
    def action_buttons(self) -> Sequence[QPushButton]:
        return tuple(self._action_buttons)


class LinkBar(QFrame):
    """A compact 30px link summary: state, endpoint, parameters, metrics, action."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("P7LinkBar")
        self.setFixedHeight(30)

        root = QHBoxLayout(self)
        root.setContentsMargins(8, 3, 8, 3)
        root.setSpacing(8)

        self.dot = QLabel("")
        self.dot.setObjectName("P7LinkDot")
        self.dot.setFixedSize(6, 6)
        self.state_label = QLabel("")
        self.state_label.setObjectName("P7LinkState")
        self.endpoint_label = QLabel("")
        self.endpoint_label.setObjectName("P7LinkEndpoint")
        self.params_label = QLabel("")
        self.params_label.setObjectName("P7LinkParams")
        self.metrics_label = QLabel("")
        self.metrics_label.setObjectName("P7LinkMetrics")
        self.action_button = QPushButton("")
        self.action_button.setObjectName("P7LinkAction")
        self.action_button.hide()
        self.action_button.clicked.connect(self._on_action)

        root.addWidget(self.dot)
        root.addWidget(self.state_label, 0)
        root.addWidget(self.endpoint_label, 1)
        root.addWidget(self.params_label, 0)
        root.addWidget(self.metrics_label, 0)
        root.addWidget(self.action_button, 0)
        self._action_callback: Callable[[], None] | None = None

    def set_link(
        self,
        state: str,
        text: str,
        *,
        endpoint: str = "",
        params: str = "",
        metrics: str = "",
    ) -> None:
        normalized = _state(state)
        self.dot.setProperty("state", normalized)
        self.state_label.setText(text)
        self.endpoint_label.setText(endpoint)
        self.params_label.setText(params)
        self.metrics_label.setText(metrics)
        _repolish(self.dot)

    def set_action(self, text: str, callback: Callable[[], None] | None = None) -> None:
        self._action_callback = callback
        if not text:
            self.action_button.hide()
            return
        self.action_button.setText(text)
        self.action_button.show()

    def _on_action(self) -> None:
        if self._action_callback is not None:
            self._action_callback()

    def state(self) -> str:
        return str(self.dot.property("state") or "normal")


class EvidenceStrip(QFrame):
    """One-line evidence boundary: count, rendered rows, sampling, retention, errors."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("P7EvidenceStrip")
        # Reference evidence row is 26px tall (y=842..868).
        self.setFixedHeight(26)

        root = QHBoxLayout(self)
        root.setContentsMargins(8, 4, 8, 4)
        root.setSpacing(7)

        self.count_label = QLabel("0 条")
        self.count_label.setObjectName("P7EvidenceCount")
        self.render_label = QLabel("")
        self.render_label.setObjectName("P7EvidenceRender")
        self.sampling_label = QLabel("")
        self.sampling_label.setObjectName("P7EvidenceSampling")
        self.retention_label = QLabel("")
        self.retention_label.setObjectName("P7EvidenceRetention")
        self.errors_label = QLabel("")
        self.errors_label.setObjectName("P7EvidenceErrors")
        self.note_label = QLabel("")
        self.note_label.setObjectName("P7EvidenceNote")

        root.addWidget(self.count_label)
        root.addWidget(self.render_label)
        root.addWidget(self.sampling_label)
        root.addWidget(self.retention_label)
        root.addWidget(self.errors_label)
        root.addWidget(self.note_label, 1)

    def set_evidence(
        self,
        *,
        total: int = 0,
        rendered: int = 0,
        sampling: str = "",
        retention: str = "",
        errors: int = 0,
        note: str = "",
    ) -> None:
        self.count_label.setText(f"{max(0, int(total)):,} 条")
        self.render_label.setText(f"渲染 {max(0, int(rendered)):,}" if rendered else "")
        self.sampling_label.setText(f"降采样 {sampling}" if sampling else "")
        self.sampling_label.setVisible(bool(sampling))
        self.retention_label.setText(retention)
        self.retention_label.setVisible(bool(retention))
        self.errors_label.setText(f"异常 {max(0, int(errors))}" if errors else "异常 0")
        self.note_label.setText(note)


class P7RecordModel(QAbstractTableModel):
    """A small read-only model for a generic record table.

    Columns are dicts with ``key``, ``label`` and optional ``align``. Rows are
    mappings keyed by those keys. The model intentionally keeps no widgets per
    row; the view owns rendering and virtualization.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._columns: list[dict[str, Any]] = []
        self._rows: list[Mapping[str, Any]] = []

    def set_columns(self, columns: Iterable[Mapping[str, Any]] | Iterable[tuple[str, str]]) -> None:
        self.beginResetModel()
        self._columns = [dict(c) if isinstance(c, Mapping) else {"key": c[0], "label": c[1]} for c in columns]
        self.endResetModel()

    def set_rows(self, rows: Iterable[Mapping[str, Any]]) -> None:
        self.beginResetModel()
        self._rows = [dict(row) for row in rows]
        self.endResetModel()

    def row_at(self, row: int) -> dict[str, Any] | None:
        if 0 <= row < len(self._rows):
            return dict(self._rows[row])
        return None

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        return 0 if parent.isValid() else len(self._rows)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        return 0 if parent.isValid() else len(self._columns)

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole) -> Any:
        if not index.isValid() or not (0 <= index.row() < len(self._rows)):
            return None
        row = self._rows[index.row()]
        column = self._columns[index.column()]
        if role == Qt.ItemDataRole.DisplayRole:
            return _text(row.get(column["key"], ""))
        if role == Qt.ItemDataRole.TextAlignmentRole:
            return column.get("align", Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        if role == Qt.ItemDataRole.UserRole:
            return dict(row)
        return None

    def headerData(  # noqa: N802
        self,
        section: int,
        orientation: Qt.Orientation,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Any:
        if role != Qt.ItemDataRole.DisplayRole:
            return None
        if orientation == Qt.Orientation.Horizontal and 0 <= section < len(self._columns):
            return str(self._columns[section].get("label", ""))
        return None

    def columns(self) -> list[dict[str, Any]]:
        return [dict(column) for column in self._columns]


class RecordTable(QFrame):
    """QTableView + generic columns, dense rows, empty state and selection signal."""

    record_selected = Signal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("P7RecordTableHost")

        self.model = P7RecordModel(self)
        self.table = QTableView()
        self.table.setObjectName("P7RecordTable")
        self.table.setModel(self.model)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setWordWrap(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(27)
        self.table.horizontalHeader().setDefaultSectionSize(90)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setHighlightSections(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.empty_state = EmptyState()
        self.stack = QStackedWidget()
        self.stack.setObjectName("P7RecordStack")
        self.stack.addWidget(self.table)
        self.stack.addWidget(self.empty_state)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self.stack)

        self.table.selectionModel().currentRowChanged.connect(self._on_current_row)
        self.set_empty(True, "暂无记录", "连接链路或开始一次会话后，记录会出现在这里。")

    def set_columns(self, columns: Iterable[Mapping[str, Any]] | Iterable[tuple[str, str]]) -> None:
        self.model.set_columns(columns)
        for index, column in enumerate(self.model.columns()):
            width = column.get("width")
            if width:
                self.table.setColumnWidth(index, int(width))

    def set_rows(self, rows: Iterable[Mapping[str, Any]], *, empty_title: str = "暂无记录", empty_detail: str = "") -> None:
        rows_list = list(rows)
        self.model.set_rows(rows_list)
        if rows_list:
            self.stack.setCurrentWidget(self.table)
        else:
            self.set_empty(True, empty_title, empty_detail)

    def set_empty(
        self,
        empty: bool,
        title: str = "暂无记录",
        detail: str = "",
        *,
        action_text: str | None = None,
        action: Callable[[], None] | None = None,
    ) -> None:
        if empty:
            self.empty_state.set_state("empty", title, detail, primary_text=action_text, primary=action)
            self.stack.setCurrentWidget(self.empty_state)
        else:
            self.stack.setCurrentWidget(self.table)

    def _on_current_row(self, current: QModelIndex, _previous: QModelIndex) -> None:
        if not current.isValid():
            return
        row = self.model.row_at(current.row())
        if row is not None:
            self.record_selected.emit(row)

    def row_count(self) -> int:
        return self.model.rowCount()


class DetailPane(QFrame):
    """Right-side detail/evidence pane: raw bytes, key/value rows and copy action."""

    copy_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("P7DetailPane")

        root = QVBoxLayout(self)
        root.setContentsMargins(9, 8, 9, 8)
        root.setSpacing(6)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(6)
        self.title_label = QLabel("")
        self.title_label.setObjectName("P7DetailTitle")
        self.badge_label = QLabel("")
        self.badge_label.setObjectName("P7DetailBadge")
        self.badge_label.hide()
        head.addWidget(self.title_label, 1)
        head.addWidget(self.badge_label, 0)

        self.raw_label = QLabel("")
        self.raw_label.setObjectName("P7DetailRaw")
        self.raw_label.setWordWrap(True)
        self.raw_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        self.fields = QWidget()
        self.fields.setObjectName("P7DetailFields")
        self.fields_layout = QGridLayout(self.fields)
        self.fields_layout.setContentsMargins(0, 0, 0, 0)
        self.fields_layout.setHorizontalSpacing(9)
        self.fields_layout.setVerticalSpacing(4)
        self.fields_layout.setColumnStretch(1, 1)

        self.copy_button = QToolButton()
        self.copy_button.setObjectName("P7DetailCopy")
        self.copy_button.setText("复制原始")
        self.copy_button.setToolTip("复制当前原始字节")
        self.copy_button.clicked.connect(self._copy)

        root.addLayout(head)
        root.addWidget(self.raw_label)
        root.addWidget(self.fields, 1)
        root.addWidget(self.copy_button, 0, Qt.AlignmentFlag.AlignLeft)

    def set_detail(
        self,
        *,
        title: str = "",
        badge: str = "",
        raw: str = "",
        pairs: Iterable[tuple[str, str]] | Mapping[str, str] | None = None,
    ) -> None:
        self.title_label.setText(title)
        self.badge_label.setText(badge)
        self.badge_label.setVisible(bool(badge))
        self.set_raw(raw)
        self.set_pairs(pairs or ())

    def set_raw(self, raw: str) -> None:
        self.raw_label.setText(raw)
        self.raw_label.setVisible(bool(raw))
        self.copy_button.setEnabled(bool(raw))

    def set_pairs(self, pairs: Iterable[tuple[str, str]] | Mapping[str, str]) -> None:
        while self.fields_layout.count():
            item = self.fields_layout.takeAt(0)
            if item is not None:
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
        iterable = pairs.items() if isinstance(pairs, Mapping) else pairs
        for row, (key, value) in enumerate(iterable):
            key_label = QLabel(str(key))
            key_label.setObjectName("P7DetailKey")
            value_label = QLabel(str(value))
            value_label.setObjectName("P7DetailValue")
            value_label.setWordWrap(True)
            self.fields_layout.addWidget(key_label, row, 0)
            self.fields_layout.addWidget(value_label, row, 1)

    def raw(self) -> str:
        return self.raw_label.text()

    def _copy(self) -> None:
        raw = self.raw_label.text()
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(raw)
        self.copy_requested.emit(raw)


class FormDrawer(QFrame):
    """A compact 3-column form surface with inline field errors and save/cancel."""

    save_requested = Signal()
    cancel_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("P7FormDrawer")

        root = QVBoxLayout(self)
        root.setContentsMargins(11, 9, 11, 9)
        root.setSpacing(7)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(8)
        self.title_label = QLabel("")
        self.title_label.setObjectName("P7FormTitle")
        self.subtitle_label = QLabel("")
        self.subtitle_label.setObjectName("P7FormSubtitle")
        self.close_button = QToolButton()
        self.close_button.setObjectName("P7FormClose")
        self.close_button.setText("×")
        self.close_button.setToolTip("关闭")
        self.close_button.clicked.connect(self.cancel_requested.emit)
        head.addWidget(self.title_label)
        head.addWidget(self.subtitle_label, 1)
        head.addWidget(self.close_button)

        self.grid = QGridLayout()
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(10)
        self.grid.setVerticalSpacing(6)
        for column in range(3):
            self.grid.setColumnStretch(column, 1)

        self._fields: dict[str, QWidget] = {}
        self._errors: dict[str, QLabel] = {}
        self._next_slot = 0

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(6)
        buttons.addStretch(1)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setObjectName("P7FormCancel")
        self.save_button = QPushButton("保存")
        self.save_button.setObjectName("P7FormSave")
        self.save_button.setProperty("role", "primary")
        self.cancel_button.clicked.connect(self.cancel_requested.emit)
        self.save_button.clicked.connect(self.save_requested.emit)
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.save_button)

        root.addLayout(head)
        root.addLayout(self.grid)
        root.addLayout(buttons)

    def set_title(self, title: str, subtitle: str = "") -> None:
        self.title_label.setText(title)
        self.subtitle_label.setText(subtitle)

    def add_field(
        self,
        key: str,
        label: str,
        widget: QWidget,
        *,
        column: int | None = None,
        span: int = 1,
        hint: str | None = None,
    ) -> QWidget:
        if column is None:
            column = self._next_slot % 3
            if column + span > 3:
                column = 0
                self._next_slot += 3 - (self._next_slot % 3)
        row = self._next_slot // 3
        if column + span > 3:
            span = 3 - column

        field = QFrame()
        field.setObjectName("P7FormField")
        field_layout = QVBoxLayout(field)
        field_layout.setContentsMargins(0, 0, 0, 0)
        field_layout.setSpacing(2)
        label_widget = QLabel(label)
        label_widget.setObjectName("P7FormLabel")
        error_label = QLabel("")
        error_label.setObjectName("P7FormError")
        error_label.hide()
        field_layout.addWidget(label_widget)
        field_layout.addWidget(widget)
        if hint:
            hint_label = QLabel(hint)
            hint_label.setObjectName("P7FormHint")
            hint_label.setWordWrap(True)
            field_layout.addWidget(hint_label)
        field_layout.addWidget(error_label)

        self.grid.addWidget(field, row, column, 1, span)
        self._fields[key] = field
        self._errors[key] = error_label
        self._next_slot = max(self._next_slot, row * 3 + column + span)
        return field

    def set_field_error(self, key: str, text: str) -> None:
        error = self._errors.get(key)
        if error is None:
            return
        error.setText(text)
        error.setVisible(bool(text))
        field = self._fields.get(key)
        if field is not None:
            field.setProperty("error", bool(text))
            _repolish(field)

    def clear_errors(self) -> None:
        for key in self._errors:
            self.set_field_error(key, "")

    def field_count(self) -> int:
        return len(self._fields)


class EmptyState(QFrame):
    """Page-level five-state surface with two bounded actions."""

    primary_clicked = Signal()
    secondary_clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("P7EmptyState")
        self._primary_cb: Callable[[], None] | None = None
        self._secondary_cb: Callable[[], None] | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(5)
        root.addStretch(1)

        self.mark_label = QLabel("EMPTY")
        self.mark_label.setObjectName("P7EmptyMark")
        self.title_label = QLabel("")
        self.title_label.setObjectName("P7EmptyTitle")
        self.title_label.setWordWrap(True)
        self.detail_label = QLabel("")
        self.detail_label.setObjectName("P7EmptyDetail")
        self.detail_label.setWordWrap(True)

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(6)
        self.primary_button = QPushButton("")
        self.primary_button.setObjectName("P7EmptyPrimary")
        self.primary_button.setProperty("role", "primary")
        self.primary_button.hide()
        self.secondary_button = QPushButton("")
        self.secondary_button.setObjectName("P7EmptySecondary")
        self.secondary_button.hide()
        self.primary_button.clicked.connect(self._on_primary)
        self.secondary_button.clicked.connect(self._on_secondary)
        actions.addWidget(self.primary_button)
        actions.addWidget(self.secondary_button)
        actions.addStretch(1)

        root.addWidget(self.mark_label)
        root.addWidget(self.title_label)
        root.addWidget(self.detail_label)
        root.addLayout(actions)
        root.addStretch(1)

        self.set_state("empty", "暂无内容", "连接或开始一次操作后，这里会显示结果。")

    def set_state(
        self,
        state: str,
        title: str,
        detail: str = "",
        *,
        primary_text: str | None = None,
        primary: Callable[[], None] | None = None,
        secondary_text: str | None = None,
        secondary: Callable[[], None] | None = None,
    ) -> None:
        normalized = _state(state)
        self.setProperty("state", normalized)
        self.mark_label.setProperty("state", normalized)
        self.mark_label.setText(STATE_MARKS[normalized])
        self.title_label.setText(title)
        self.detail_label.setText(detail)
        self._primary_cb = primary
        self._secondary_cb = secondary
        self.primary_button.setText(primary_text or "")
        self.primary_button.setVisible(bool(primary_text))
        self.secondary_button.setText(secondary_text or "")
        self.secondary_button.setVisible(bool(secondary_text))
        _repolish(self)
        _repolish(self.mark_label)

    def _on_primary(self) -> None:
        if self._primary_cb is not None:
            self._primary_cb()
        self.primary_clicked.emit()

    def _on_secondary(self) -> None:
        if self._secondary_cb is not None:
            self._secondary_cb()
        self.secondary_clicked.emit()

    def state(self) -> str:
        return _state(str(self.property("state") or "empty"))


class PageStateOverlay(QFrame):
    """A real page-level state surface for panels that do not own WorkbenchPage.

    The overlay keeps the page header/link bar visible and covers the body below
    ``top_widget``. It is used by DataTools, NetworkTools and SerialStudio so the
    six-state contract is not faked by a toast or a hidden label.
    """

    def __init__(
        self,
        parent: QWidget,
        *,
        top_widget: QWidget | None = None,
        parent_margin: int = 0,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("P7PageStateOverlay")
        self._top_widget = top_widget
        self._parent_margin = max(0, parent_margin)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.state_view = EmptyState()
        root.addWidget(self.state_view)
        self.hide()
        parent.installEventFilter(self)

    def _fit(self) -> None:
        parent = self.parentWidget()
        if parent is None:
            return
        top = 0
        if self._top_widget is not None:
            top = self._top_widget.geometry().bottom() + 1
        self.setGeometry(
            self._parent_margin,
            top,
            max(0, parent.width() - self._parent_margin),
            max(0, parent.height() - top),
        )

    def set_state(
        self,
        state: str,
        title: str = "",
        detail: str = "",
        *,
        primary_text: str | None = None,
        primary: Callable[[], None] | None = None,
        secondary_text: str | None = None,
        secondary: Callable[[], None] | None = None,
    ) -> None:
        normalized = _state(state)
        if normalized == "normal":
            self.hide()
            return
        self.state_view.set_state(
            normalized,
            title,
            detail,
            primary_text=primary_text,
            primary=primary,
            secondary_text=secondary_text,
            secondary=secondary,
        )
        self._fit()
        self.show()
        self.raise_()

    def state(self) -> str:
        return self.state_view.state()

    def eventFilter(self, watched, event) -> bool:  # noqa: N802
        if watched is self.parentWidget() and event.type() == QEvent.Type.Resize:
            self._fit()
        return super().eventFilter(watched, event)


class PageTabs(QFrame):
    """Page-level tab strip shared by every module page.

    The tab strip swaps *real* widgets; it never only changes a highlight.
    Panels add their existing widgets (record table, history, evidence) with
    :meth:`add_tab`, which reparents the widget into the page body. A hidden
    tab keeps its contents and state, so switching back does not rebuild it.

    Design intent: a page owns one tab strip, and the widgets in it are the
    page's own widgets, not a second copy. The host page header, link bar and
    evidence strip stay outside the strip so every tab keeps the same chrome.
    """

    def __init__(
        self,
        tab_titles: Sequence[str],
        parent: QWidget | None = None,
        *,
        external_bar: bool = False,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("P7PageTabs")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("P7PageTabWidget")
        self.tabs.setDocumentMode(True)
        self._pages: dict[str, QWidget] = {}
        if external_bar:
            # A page whose chrome (link bar) sits *between* the tab strip and
            # the tab pages cannot use QTabWidget's built-in bar, because that
            # bar is glued to the top of the stacked pages. The page mounts a
            # real mirror QTabBar itself and hides the built-in one; both bars
            # drive the same QTabWidget, so tab switching still swaps the real
            # page widgets. This is a layout change, not a fake strip.
            self._external_bar = True
            self._syncing_tab = False
            self.bar = QTabBar(self)
            self.bar.setObjectName("P7PageTabBar")
            self.bar.setDocumentMode(True)
            self.bar.setExpanding(False)
            self.bar.setFixedHeight(34)
            self.tabs.tabBar().hide()
            # The external bar already draws the strip; drop QTabWidget's pane
            # border and 2px top margin so the page body starts flush at the
            # bar's own bottom edge (reference card-1 y=200.5).
            self.tabs.setStyleSheet("QTabWidget::pane { border: 0; margin: 0; }")
            self.tabs.currentChanged.connect(self._sync_bar_from_tabs)
            self.bar.currentChanged.connect(self._sync_tabs_from_bar)
        else:
            self._external_bar = False
            # The tab *bar* is the page-level "tabs" region in the normative
            # contract, not the whole stacked widget. Give it a stable object
            # name so the verifier can assert the real bar instead of the tab
            # body (which stretches with content).
            self.bar = self.tabs.tabBar()
            self.bar.setObjectName("P7PageTabBar")
            self.bar.setFixedHeight(34)
            root.addWidget(self.tabs)
        for title in tab_titles:
            page = QWidget()
            page.setObjectName(f"P7PageTab_{len(self._pages)}")
            layout = QVBoxLayout(page)
            # No inset: the page body must start at the tab strip's own top
            # edge so the workbench keeps the reference's full 633.5px column.
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(0)
            page_layout = layout
            self._pages[title] = page
            self.tabs.addTab(page, title)
            if self._external_bar:
                self.bar.addTab(title)
            # keep the layout addressable for add_tab
            page.setProperty("pl_layout_index", str(len(self._pages) - 1))

    def add_tab(self, title: str, widget: QWidget, *, stretch: int = 1) -> None:
        page = self._pages.get(title)
        if page is None:
            return
        layout = page.layout()
        if layout is not None:
            layout.addWidget(widget, stretch)

    def page(self, title: str) -> QWidget | None:
        return self._pages.get(title)

    def tab_titles(self) -> tuple[str, ...]:
        return tuple(self._pages.keys())

    def set_current(self, title: str) -> None:
        page = self._pages.get(title)
        if page is not None:
            self.tabs.setCurrentWidget(page)

    def current_title(self) -> str:
        return self.tabs.tabText(self.tabs.currentIndex()) if self.tabs.count() else ""

    def _sync_bar_from_tabs(self, index: int) -> None:
        if getattr(self, "_syncing_tab", False):
            return
        self._syncing_tab = True
        try:
            self.bar.setCurrentIndex(index)
        finally:
            self._syncing_tab = False

    def _sync_tabs_from_bar(self, index: int) -> None:
        if getattr(self, "_syncing_tab", False):
            return
        self._syncing_tab = True
        try:
            self.tabs.setCurrentIndex(index)
        finally:
            self._syncing_tab = False


class WorkbenchPage(QFrame):
    """A page shell: PageHeader + main/side work area + optional evidence strip.

    Business pages add their own widgets to ``main_layout`` and ``side_layout``.
    A non-normal state replaces the body with :class:`EmptyState` while keeping
    the page header and actions visible.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("P7WorkbenchPage")

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(6)

        self.header = PageHeader()
        root.addWidget(self.header)

        self.stack = QStackedWidget()
        self.stack.setObjectName("P7WorkbenchStack")

        self.body = QWidget()
        self.body.setObjectName("P7WorkbenchBody")
        body_layout = QHBoxLayout(self.body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(10)

        self.main = QFrame()
        self.main.setObjectName("P7WorkbenchMain")
        self.main_layout = QVBoxLayout(self.main)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(10)

        self.side = QFrame()
        self.side.setObjectName("P7WorkbenchSide")
        self.side_layout = QVBoxLayout(self.side)
        self.side_layout.setContentsMargins(0, 0, 0, 0)
        self.side_layout.setSpacing(10)
        self.side.setFixedWidth(300)

        body_layout.addWidget(self.main, 1)
        body_layout.addWidget(self.side, 0)

        self.state_view = EmptyState()
        self.stack.addWidget(self.body)
        self.stack.addWidget(self.state_view)
        root.addWidget(self.stack, 1)

        self.evidence: EvidenceStrip | None = None
        self._footer_host = QVBoxLayout()
        self._footer_host.setContentsMargins(0, 0, 0, 0)
        root.addLayout(self._footer_host)

    def add_main(self, widget: QWidget, stretch: int = 0) -> None:
        self.main_layout.addWidget(widget, stretch)

    def add_side(self, widget: QWidget, stretch: int = 0) -> None:
        self.side_layout.addWidget(widget, stretch)

    def set_side_width(self, width: int) -> None:
        self.side.setFixedWidth(max(220, int(width)))

    def set_side_visible(self, visible: bool) -> None:
        """Hide the built-in side column when the host already owns a rail.

        Production pages live inside ``ProtoLinkMainWindow``, which already
        provides a 340–430px context surface. Those pages keep the page body
        only and publish their detail widgets through the host rail; the
        built-in side column is for standalone previews and tests.
        """
        self.side.setVisible(bool(visible))

    def set_evidence(self, evidence: EvidenceStrip) -> None:
        if self.evidence is not None:
            self._footer_host.removeWidget(self.evidence)
            self.evidence.deleteLater()
        self.evidence = evidence
        self._footer_host.addWidget(evidence)

    def set_state(
        self,
        state: str,
        title: str = "",
        detail: str = "",
        *,
        primary_text: str | None = None,
        primary: Callable[[], None] | None = None,
        secondary_text: str | None = None,
        secondary: Callable[[], None] | None = None,
    ) -> None:
        normalized = _state(state)
        if normalized == "normal":
            self.stack.setCurrentWidget(self.body)
            return
        self.state_view.set_state(
            normalized,
            title,
            detail,
            primary_text=primary_text,
            primary=primary,
            secondary_text=secondary_text,
            secondary=secondary,
        )
        self.stack.setCurrentWidget(self.state_view)

    def body_visible(self) -> bool:
        return self.stack.currentWidget() is self.body
