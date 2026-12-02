"""Set A dashboard widgets: 24h throughput chart and small preview surfaces."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout, QWidget


class MiniBars(QWidget):
    """A small unlabeled bar strip for the rail (last 12 buckets)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("MiniBars")
        self.setMinimumHeight(54)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._values = [0] * 12

    def set_values(self, values: list[int]) -> None:
        values = [max(0, int(value)) for value in values][-12:]
        self._values = [0] * (12 - len(values)) + values
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = self.rect().adjusted(1, 2, -1, -2)
        peak = max(self._values, default=0)
        if peak <= 0:
            painter.setPen(QPen(QColor("#5f6f80")))
            font = QFont(self.font())
            font.setPointSizeF(8.0)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "暂无样本")
            painter.end()
            return
        gap = 3
        width = max(2.0, (rect.width() - gap * 11) / 12.0)
        for index, value in enumerate(self._values):
            height = max(2.0, rect.height() * value / peak)
            bar = QRectF(
                rect.left() + index * (width + gap),
                rect.bottom() - height,
                width,
                height,
            )
            color = QColor("#e0a33e")
            color.setAlpha(220 if value else 55)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(bar, 1.5, 1.5)
        painter.end()


class ThroughputChart(QWidget):
    """A compact 24-bucket bar chart drawn from real inspector timestamps."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ThroughputChart")
        self.setMinimumHeight(86)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._buckets = [0] * 24
        self._peak = 0
        self._total = 0

    def set_buckets(self, buckets: list[int], *, total: int | None = None) -> None:
        self._buckets = [max(0, int(value)) for value in buckets][-24:]
        if len(self._buckets) < 24:
            self._buckets = [0] * (24 - len(self._buckets)) + self._buckets
        self._peak = max(self._buckets, default=0)
        self._total = int(total if total is not None else sum(self._buckets))
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = self.rect().adjusted(2, 2, -2, -2)
        painter.fillRect(rect, QColor("transparent"))

        grid_pen = QPen(QColor(255, 255, 255, 18))
        grid_pen.setWidth(1)
        painter.setPen(grid_pen)
        for ratio in (0.25, 0.5, 0.75, 1.0):
            y = rect.top() + rect.height() * (1.0 - ratio)
            painter.drawLine(rect.left(), int(y), rect.right(), int(y))

        if not self._buckets or self._peak <= 0:
            painter.setPen(QPen(QColor("#5f6f80")))
            font = QFont(self.font())
            font.setPointSizeF(9.0)
            painter.setFont(font)
            painter.drawText(
                rect,
                Qt.AlignmentFlag.AlignCenter,
                "暂无吞吐数据 · 连接链路后按分钟聚合",
            )
            painter.end()
            return

        gap = 3
        bar_width = max(2.0, (rect.width() - gap * 23) / 24.0)
        for index, value in enumerate(self._buckets):
            height = (rect.height() - 2) * (value / self._peak)
            x = rect.left() + index * (bar_width + gap)
            y = rect.bottom() - height
            bar = QRectF(x, y, bar_width, max(1.0, height))
            color = QColor("#e0a33e")
            color.setAlpha(210 if value else 45)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(bar, 2.0, 2.0)

        painter.setPen(QPen(QColor("#5f6f80")))
        font = QFont(self.font())
        font.setPointSizeF(8.0)
        painter.setFont(font)
        painter.drawText(
            QRectF(rect.left(), rect.bottom() - 14, 30, 14),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            "00",
        )
        painter.drawText(
            QRectF(rect.left(), rect.bottom() - 14, rect.width(), 14),
            Qt.AlignmentFlag.AlignCenter,
            "12",
        )
        painter.drawText(
            QRectF(rect.right() - 30, rect.bottom() - 14, 30, 14),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            "24",
        )
        painter.end()


def chart_card(chart: ThroughputChart, *, subtitle: str = "") -> QFrame:
    card = QFrame()
    card.setObjectName("Panel")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(12, 10, 12, 10)
    layout.setSpacing(4)
    title_row = QWidget()
    from PySide6.QtWidgets import QHBoxLayout

    row = QHBoxLayout(title_row)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(8)
    title = QLabel("近 24h 吞吐")
    title.setObjectName("SectionTitle")
    meta = QLabel(subtitle)
    meta.setObjectName("MetaLabel")
    row.addWidget(title)
    row.addStretch(1)
    row.addWidget(meta)
    layout.addWidget(title_row)
    layout.addWidget(chart, 1)
    card.meta_label = meta  # type: ignore[attr-defined]
    return card
