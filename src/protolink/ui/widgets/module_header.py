from __future__ import annotations

from collections.abc import Callable, Iterable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QToolButton, QVBoxLayout, QWidget

from protolink.ui.widgets.state_chip import StateChip


class ModuleHeader(QFrame):
    """Reusable page header: kicker, title, subtitle, state and actions.

    The header deliberately does not read any service. A panel sets its own
    content and owns the action callbacks, which keeps business state out of
    the shell layer.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ModuleHeader")

        root = QHBoxLayout(self)
        root.setContentsMargins(12, 8, 12, 8)
        root.setSpacing(12)

        copy = QVBoxLayout()
        copy.setContentsMargins(0, 0, 0, 0)
        copy.setSpacing(2)

        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(8)

        self.kicker_label = QLabel("")
        self.kicker_label.setObjectName("ModuleKicker")
        self.title_label = QLabel("")
        self.title_label.setObjectName("ModuleHeaderTitle")
        self.state_chip = StateChip("正常", "normal")
        self.state_chip.hide()
        title_row.addWidget(self.kicker_label)
        title_row.addWidget(self.title_label, 1)
        title_row.addWidget(self.state_chip, 0, Qt.AlignmentFlag.AlignVCenter)

        self.subtitle_label = QLabel("")
        self.subtitle_label.setObjectName("ModuleHeaderSubtitle")
        self.subtitle_label.setWordWrap(True)

        copy.addLayout(title_row)
        copy.addWidget(self.subtitle_label)

        self.actions = QHBoxLayout()
        self.actions.setContentsMargins(0, 0, 0, 0)
        self.actions.setSpacing(6)

        root.addLayout(copy, 1)
        root.addLayout(self.actions, 0)

        self._action_buttons: list[QPushButton] = []

    def set_module(self, *, kicker: str, title: str, subtitle: str) -> None:
        self.kicker_label.setText(kicker)
        self.title_label.setText(title)
        self.subtitle_label.setText(subtitle)

    def set_state(self, state: str, text: str | None = None) -> None:
        self.state_chip.set_state(state, text)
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
        button.setObjectName("ModuleAction")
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


class MetricStrip(QFrame):
    """A compact 2–4 metric row. Values stay tabular and units stay small."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("MetricStrip")
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(8)
        self._cells: list[QFrame] = []

    def set_metrics(self, metrics: Iterable[dict[str, str] | tuple[str, str, str, str]]) -> None:
        for cell in self._cells:
            self._layout.removeWidget(cell)
            cell.deleteLater()
        self._cells.clear()

        for metric in metrics:
            if isinstance(metric, dict):
                label = str(metric.get("label", ""))
                value = str(metric.get("value", ""))
                unit = str(metric.get("unit", ""))
                state = str(metric.get("state", "normal"))
            else:
                label, value, unit, state = metric
            cell = self._build_cell(label, value, unit, state)
            self._layout.addWidget(cell, 1)
            self._cells.append(cell)

    def _build_cell(self, label: str, value: str, unit: str, state: str) -> QFrame:
        cell = QFrame()
        cell.setObjectName("MetricCell")
        cell.setProperty("state", state if state in {"normal", "warn", "fault", "processing"} else "normal")
        cell_layout = QVBoxLayout(cell)
        cell_layout.setContentsMargins(10, 7, 10, 7)
        cell_layout.setSpacing(1)

        label_widget = QLabel(label)
        label_widget.setObjectName("MetricStripLabel")
        value_row = QHBoxLayout()
        value_row.setContentsMargins(0, 0, 0, 0)
        value_row.setSpacing(3)
        value_widget = QLabel(value)
        value_widget.setObjectName("MetricStripValue")
        unit_widget = QLabel(unit)
        unit_widget.setObjectName("MetricStripUnit")
        value_row.addWidget(value_widget)
        value_row.addWidget(unit_widget)
        value_row.addStretch(1)

        cell_layout.addWidget(label_widget)
        cell_layout.addLayout(value_row)
        return cell

    def metric_count(self) -> int:
        return len(self._cells)


class FoldPanel(QFrame):
    """Collapsible summary + content block with a 180 ms height animation."""

    def __init__(self, title: str = "状态", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("FoldPanel")
        self._expanded = False
        self._animation = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = QFrame()
        header.setObjectName("FoldHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 4, 8, 4)
        header_layout.setSpacing(6)

        self.toggle_button = QToolButton()
        self.toggle_button.setObjectName("FoldToggle")
        self.toggle_button.setText("▸")
        self.toggle_button.setToolTip("展开或收起")
        self.toggle_button.clicked.connect(self.toggle)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("FoldTitle")
        self.summary_label = QLabel("")
        self.summary_label.setObjectName("FoldSummary")
        self.summary_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.state_chip = StateChip("正常", "normal")
        self.state_chip.hide()

        header_layout.addWidget(self.toggle_button)
        header_layout.addWidget(self.title_label)
        header_layout.addWidget(self.summary_label, 1)
        header_layout.addWidget(self.state_chip)

        self.content = QWidget()
        self.content.setObjectName("FoldContent")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(8, 4, 8, 8)
        self.content_layout.setSpacing(4)
        self.content.setMaximumHeight(0)
        self.content.setVisible(False)

        root.addWidget(header)
        root.addWidget(self.content)

    def set_header(
        self,
        title: str,
        summary: str = "",
        *,
        state: str | None = None,
        state_text: str | None = None,
    ) -> None:
        self.title_label.setText(title)
        self.summary_label.setText(summary)
        if state is None:
            self.state_chip.hide()
        else:
            text = state_text or {
                "normal": "正常",
                "warn": "预警",
                "fault": "异常",
                "processing": "进行中",
                "empty": "空",
            }.get(state, "正常")
            self.state_chip.set_state(state, text)
            self.state_chip.show()

    def set_content(self, widget: QWidget) -> None:
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            old = item.widget()
            if old is not None:
                old.deleteLater()
        self.content_layout.addWidget(widget)

    def toggle(self) -> None:
        self.set_expanded(not self._expanded)

    def set_expanded(self, expanded: bool, *, animate: bool = True) -> None:
        if expanded == self._expanded and self.content.isVisibleTo(self):
            return
        self._expanded = expanded
        self.toggle_button.setText("▾" if expanded else "▸")
        self.content.setVisible(True)
        target = self.content.sizeHint().height() if expanded else 0
        from protolink.ui.motion import duration, is_reduced_motion

        if not animate or is_reduced_motion():
            # reduced motion: jump to the final state, keep the layout width
            self.content.setMaximumHeight(target)
            self.content.setVisible(expanded)
            return
        if self._animation is not None:
            self._animation.stop()
        from PySide6.QtCore import QEasingCurve, QPropertyAnimation

        self._animation = QPropertyAnimation(self.content, b"maximumHeight", self)
        self._animation.setDuration(duration("fold"))
        self._animation.setStartValue(self.content.maximumHeight())
        self._animation.setEndValue(target)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation.finished.connect(lambda: self.content.setVisible(self._expanded))
        self._animation.start()

    def is_expanded(self) -> bool:
        return self._expanded
