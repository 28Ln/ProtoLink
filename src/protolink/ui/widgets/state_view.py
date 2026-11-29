from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QVBoxLayout


class StateView(QFrame):
    """A non-decorative empty/waiting/processing surface with one bounded action."""

    def __init__(
        self,
        *,
        kind: str = "empty",
        title: str = "",
        detail: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("StateView")
        self._kind = ""
        self._mark = QLabel()
        self._mark.setObjectName("StateViewMark")
        self._title = QLabel()
        self._title.setObjectName("StateViewTitle")
        self._title.setWordWrap(True)
        self._detail = QLabel()
        self._detail.setObjectName("StateViewDetail")
        self._detail.setWordWrap(True)
        self._action = QPushButton()
        self._action.setObjectName("StateViewAction")
        self._action.hide()
        self._action.clicked.connect(self._on_action)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(6)
        layout.addWidget(self._mark)
        layout.addWidget(self._title)
        layout.addWidget(self._detail)
        layout.addWidget(self._action, 0, Qt.AlignmentFlag.AlignLeft)

        self.set_state(kind, title, detail)

    def set_state(
        self,
        kind: str,
        title: str,
        detail: str,
        *,
        action_text: str | None = None,
        action: Callable[[], None] | None = None,
    ) -> None:
        normalized = kind if kind in {"empty", "waiting", "processing", "fault"} else "empty"
        self._kind = normalized
        self.setProperty("state", normalized)
        self._mark.setText(normalized.upper())
        self._title.setText(title)
        self._detail.setText(detail)
        self._action_callback = action
        if action_text and action is not None:
            self._action.setText(action_text)
            self._action.show()
        else:
            self._action.hide()
        style = self.style()
        style.unpolish(self)
        style.polish(self)

    def _on_action(self) -> None:
        callback = getattr(self, "_action_callback", None)
        if callback is not None:
            callback()
