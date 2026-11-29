"""Elided single-line label.

Long text (paths, ids) is shortened with an ellipsis to the widget's width,
so it never forces a parent scroll area wider than the viewport. The full text
stays available via tooltip. Used for the dashboard context path where a raw
workspace path previously forced ~34px horizontal overflow at 1280px.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontMetrics
from PySide6.QtWidgets import QLabel, QSizePolicy


class ElidedLabel(QLabel):
    def __init__(self, text: str = "", parent=None) -> None:
        super().__init__(parent)
        self._full_text = text
        self._mode = Qt.TextElideMode.ElideMiddle
        super().setText(text)
        self.setToolTip(text)
        # allow the label to shrink below its text width
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

    def set_full_text(self, text: str) -> None:
        self._full_text = text or ""
        self.setToolTip(self._full_text)
        self._apply_elide()

    def full_text(self) -> str:
        return self._full_text

    def set_elide_mode(self, mode: Qt.TextElideMode) -> None:
        self._mode = mode
        self._apply_elide()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._apply_elide()

    def _apply_elide(self) -> None:
        width = max(0, self.width() - 2)
        metrics = QFontMetrics(self.font())
        elided = metrics.elidedText(self._full_text, self._mode, width)
        super().setText(elided)
