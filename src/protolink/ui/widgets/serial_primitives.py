"""Serial workbench state primitives.

Small, reusable widgets for the serial receive/send surface. Each exposes
``set_data`` / ``update_state`` so a panel never has to stack ad-hoc QLabels, and
each carries both text and a semantic color (state is never color-only).
"""
from __future__ import annotations

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolButton,
    QWidget,
)

TONES = ("info", "warn", "error")


def _repolish(widget: QWidget) -> None:
    style = widget.style()
    if style is not None:
        style.unpolish(widget)
        style.polish(widget)
    widget.update()


class WindowCountChip(QLabel):
    """``窗口 N / 总数`` chip. Shows how many rows are rendered vs total kept."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("RxWindowChip")
        self._rendered = 0
        self._total = 0
        self.set_data(0, 0)

    def set_data(self, rendered: int, total: int) -> None:
        self._rendered = max(0, int(rendered))
        self._total = max(0, int(total))
        self.setText(f"窗口 {self._rendered:,} / {self._total:,}")
        self.setToolTip(
            f"当前渲染 {self._rendered:,} 行；累计保留 {self._total:,} 帧。\n"
            "超过 50,000 帧时只渲染视口，原始证据仍保留 24h / 500MB。"
        )

    def update_state(self, rendered: int, total: int) -> None:
        self.set_data(rendered, total)


class SamplingChip(QLabel):
    """``降采样 1:10`` chip. Hidden until the view exceeds its render budget."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("SamplingChip")
        self._ratio = "1:10"
        self._active = False
        self.set_data(False, "1:10")

    def set_data(self, active: bool, ratio: str = "1:10") -> None:
        self._active = bool(active)
        self._ratio = ratio
        self.setText(f"降采样 {ratio}")
        self.setToolTip(
            f"视图按 {ratio} 降采样显示；原始帧未被丢弃，仍保留 24h / 500MB，可导出完整证据。"
        )
        self.setVisible(self._active)

    def update_state(self, active: bool, ratio: str = "1:10") -> None:
        self.set_data(active, ratio)

    def is_active(self) -> bool:
        return self._active


class InlineNotice(QFrame):
    """Inline info/warn/error notice with an optional action and a close button.

    It never hides a failure: the tone changes the text color and the left rule.
    ``action_clicked`` and ``dismissed`` are observable for tests and panels.
    """

    action_clicked = Signal()
    dismissed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("InlineNotice")
        self._tone = "info"

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 6, 4)
        layout.setSpacing(8)

        self.text_label = QLabel("")
        self.text_label.setObjectName("NoticeText")
        self.text_label.setWordWrap(True)

        self.action_button = QToolButton()
        self.action_button.setObjectName("NoticeAction")
        self.action_button.setVisible(False)
        self.action_button.clicked.connect(self.action_clicked.emit)

        self.close_button = QToolButton()
        self.close_button.setObjectName("NoticeClose")
        self.close_button.setText("×")
        self.close_button.setToolTip("关闭提示")
        self.close_button.clicked.connect(self._on_close)

        layout.addWidget(self.text_label, 1)
        layout.addWidget(self.action_button)
        layout.addWidget(self.close_button)

        self.set_tone("info")

    def set_tone(self, tone: str) -> None:
        tone = tone if tone in TONES else "info"
        self._tone = tone
        self.setProperty("tone", tone)
        self.text_label.setProperty("tone", tone)
        _repolish(self)
        _repolish(self.text_label)

    def tone(self) -> str:
        return self._tone

    def set_data(
        self,
        text: str,
        tone: str = "info",
        *,
        action_text: str | None = None,
    ) -> None:
        self.set_tone(tone)
        self.text_label.setText(text)
        if action_text:
            self.action_button.setText(action_text)
            self.action_button.setVisible(True)
        else:
            self.action_button.setVisible(False)
        self.setVisible(bool(text))

    def update_state(self, text: str, tone: str = "info", *, action_text: str | None = None) -> None:
        self.set_data(text, tone, action_text=action_text)

    def _on_close(self) -> None:
        self.hide()
        self.dismissed.emit()
