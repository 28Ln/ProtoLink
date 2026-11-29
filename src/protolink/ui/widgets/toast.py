from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QTimer, Qt
from PySide6.QtWidgets import QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QWidget


class Toast(QFrame):
    """One non-focus-stealing message at the bottom of the window."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("Toast")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._label = QLabel(self)
        self._label.setObjectName("ToastText")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 7, 12, 7)
        layout.setSpacing(0)
        layout.addWidget(self._label)
        self._effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._effect)
        self._anim = QPropertyAnimation(self._effect, b"opacity", self)
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.finished.connect(self._on_anim_finished)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._dismiss)
        self.hide()

    def show_message(self, text: str, *, tone: str = "ok", duration_ms: int = 1900) -> None:
        self._label.setText(text)
        self.setProperty("tone", tone)
        style = self.style()
        if style is not None:
            style.unpolish(self)
            style.polish(self)
        self.adjustSize()
        if self.parentWidget() is not None:
            parent = self.parentWidget()
            x = max(8, (parent.width() - self.width()) // 2)
            y = max(8, parent.height() - self.height() - 34)
            self.move(QPoint(x, y))
        from protolink.ui.motion import duration as _dur, is_reduced_motion

        if is_reduced_motion():
            self._effect.setOpacity(1.0)
            self.show()
            self.raise_()
            self._timer.start(max(600, duration_ms))
            return
        self.show()
        self.raise_()
        self._anim.stop()
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setDuration(_dur("toast"))
        self._anim.start()
        self._timer.start(max(600, duration_ms))

    def _dismiss(self) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._effect.opacity())
        self._anim.setEndValue(0.0)
        self._anim.start()

    def dismiss(self) -> None:
        self._timer.stop()
        self._dismiss()

    def _on_anim_finished(self) -> None:
        if self._effect.opacity() <= 0.01:
            self.hide()
