from __future__ import annotations

from PySide6.QtWidgets import QLabel

VALID_STATES = {"normal", "empty", "waiting", "processing", "fault"}


class StateChip(QLabel):
    """A small object-lifecycle badge.

    The QSS contract is ``QLabel#StateChip[state="..."]``. Call
    ``set_state`` after changing text so Qt re-resolves the dynamic property.
    """

    def __init__(self, text: str = "LOCAL", state: str = "normal", parent=None) -> None:
        super().__init__(text, parent)
        self.setObjectName("StateChip")
        self.set_state(state, text)

    def set_state(self, state: str, text: str | None = None) -> None:
        state = state if state in VALID_STATES else "normal"
        self.setProperty("state", state)
        if text is not None:
            self.setText(text)
        style = self.style()
        if style is not None:
            style.unpolish(self)
            style.polish(self)
        self.update()
