from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
)


@dataclass(frozen=True, slots=True)
class PaletteCommand:
    title: str
    detail: str
    keywords: str
    run: Callable[[], None]


class CommandPalette(QFrame):
    """A keyboard accelerator over real actions; every command remains reachable in the UI."""

    def __init__(self, parent, commands_provider: Callable[[], list[PaletteCommand]]) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("CommandPalette")
        self._parent = parent
        self._provider = commands_provider
        self._commands: list[PaletteCommand] = []
        self.setFixedWidth(540)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        eyebrow = QLabel("COMMAND PALETTE · CTRL+K")
        eyebrow.setObjectName("CommandEyebrow")
        self.input = QLineEdit()
        self.input.setObjectName("CommandInput")
        self.input.setPlaceholderText("输入模块、主题、帮助或交接…")
        self.input.textChanged.connect(self._refresh)
        self.input.returnPressed.connect(self._activate_current)
        self.input.installEventFilter(self)

        self.list = QListWidget()
        self.list.setObjectName("CommandList")
        self.list.setUniformItemSizes(True)
        self.list.itemClicked.connect(self._activate_item)
        self.list.itemActivated.connect(self._activate_item)

        layout.addWidget(eyebrow)
        layout.addWidget(self.input)
        layout.addWidget(self.list, 1)

        self._empty = QLabel("没有匹配命令。命令面板只是加速器，左侧模块仍可直接切换。")
        self._empty.setObjectName("MetaLabel")
        self._empty.setWordWrap(True)
        self._empty.hide()
        layout.addWidget(self._empty)

    def open_near_parent(self) -> None:
        self._commands = self._provider()
        self._refresh(self.input.text())
        width = min(540, max(360, self._parent.width() - 80))
        self.setFixedWidth(width)
        self.adjustSize()
        center = self._parent.rect().center()
        pos = self._parent.mapToGlobal(center)
        self.move(pos.x() - self.width() // 2, max(64, pos.y() - 220))
        self.show()
        self.raise_()
        self.input.setFocus()
        self.input.selectAll()

    def _refresh(self, query: str) -> None:
        needle = query.strip().casefold()
        self.list.clear()
        visible = [
            command
            for command in self._commands
            if not needle or needle in f"{command.title} {command.detail} {command.keywords}".casefold()
        ]
        for command in visible:
            item = QListWidgetItem(f"{command.title}\n{command.detail}")
            item.setData(Qt.ItemDataRole.UserRole, command)
            item.setToolTip(command.detail)
            self.list.addItem(item)
        self._empty.setVisible(not visible)
        if visible:
            self.list.setCurrentRow(0)

    def _activate_current(self) -> None:
        item = self.list.currentItem()
        if item is not None:
            self._activate_item(item)

    def _activate_item(self, item: QListWidgetItem) -> None:
        command = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(command, PaletteCommand):
            return
        self.hide()
        command.run()

    def eventFilter(self, watched, event) -> bool:  # noqa: N802
        if watched is self.input and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Down:
                self.list.setFocus()
                self.list.setCurrentRow(min(1, self.list.count() - 1))
                return True
            if event.key() == Qt.Key.Key_Escape:
                self.hide()
                return True
        return super().eventFilter(watched, event)

    def keyPressEvent(self, event) -> None:  # noqa: N802
        if event.key() == Qt.Key.Key_Escape:
            self.hide()
            event.accept()
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.list.hasFocus():
            self._activate_current()
            event.accept()
            return
        super().keyPressEvent(event)
