"""Event waveform canvas — a QPainter widget, not a web engine.

Draws the :mod:`protolink.core.event_waveform` model in two modes:

* ``event``  — four digital lanes (link / error / rule / script) with one mark
  per event, aggregating to density bands when the zoom level makes events
  overlap a pixel.
* ``signal`` — analog register traces with a threshold line, decimated data
  and per-bucket spike preservation done in the data layer.

Rules honoured here:

* Gaps render as hatched holes; nothing is ever interpolated across them.
* Hit-testing has a 6px radius so a keyboard/mouse user does not have to aim.
* At most ``pixel_budget`` density bands are painted per frame, so 100k events
  never mean 100k paint calls.
* ``prefers-reduced-motion`` (project ``ui.motion`` flag) drops the cursor
  animation; the static frame is still complete.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QMouseEvent,
    QPaintEvent,
    QPainter,
    QPen,
    QPolygonF,
    QWheelEvent,
)
from PySide6.QtWidgets import QToolTip, QWidget

from protolink.core.event_waveform import (
    Severity,
    SignalBuild,
    SignalSeries,
    WaveEvent,
    WaveGap,
    WaveLane,
    WaveWindow,
    Waveform,
)
from protolink.ui.motion import is_reduced_motion
from protolink.ui.theme_qt import Palette, palette_for

HIT_RADIUS_PX = 6.0
MARK_WIDTH = 5
MARK_HEIGHT = 18
DENSITY_WIDTH = 3
AXIS_MARGIN_LEFT = 82
AXIS_MARGIN_RIGHT = 24
AXIS_MARGIN_TOP = 34
AXIS_MARGIN_BOTTOM = 34

_SEVERITY_TOKEN = {
    Severity.INFO.value: "blue",
    Severity.WARN.value: "warn",
    Severity.RULE.value: "accent",
    Severity.ERR.value: "red",
}

_LANE_TOKEN = {
    "link": "blue",
    "error": "red",
    "rule": "accent",
    "script": "green",
}


def _theme_name() -> str:
    try:
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance()
        manager = getattr(app, "_protolink_theme_manager", None) if app is not None else None
        return str(getattr(manager, "theme", "dark"))
    except Exception:
        return "dark"


def _color(palette: Palette, token: str) -> QColor:
    raw = {
        "blue": palette.blue,
        "green": palette.green,
        "red": palette.red,
        "warn": palette.warn,
        "accent": palette.accent,
        "accent_hi": palette.accent_hi,
        "violet": palette.accent,
        "text": palette.text,
        "muted": palette.muted,
        "dim": palette.dim,
        "line": palette.line,
        "surface": palette.surface,
        "surface2": palette.surface2,
    }.get(token, palette.text)
    return QColor(raw)


class WaveCanvas(QWidget):
    """Dual-mode waveform surface. Holds no business data of its own."""

    cursorMoved = Signal(float)          # absolute time under the pointer
    eventActivated = Signal(str)         # event_id clicked / entered
    windowRequested = Signal(float, float)  # start, end after a wheel pan/zoom

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("WaveCanvas")
        self.setMinimumHeight(180)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.mode = "event"
        self.waveform: Waveform | None = None
        self.signals: SignalBuild | None = None
        self.selected_event_id: str | None = None
        self.hover_time: float | None = None
        self._reduced = False

        font = QFont()
        font.setPixelSize(9)
        self.setFont(font)

    # ---------------------------------------------------------------- inputs
    def set_mode(self, mode: str) -> None:
        mode = "signal" if mode == "signal" else "event"
        if mode != self.mode:
            self.mode = mode
            self.update()

    def set_waveform(self, waveform: Waveform | None) -> None:
        self.waveform = waveform
        self.update()

    def set_signals(self, signals: SignalBuild | None) -> None:
        self.signals = signals
        self.update()

    def set_selected(self, event_id: str | None) -> None:
        self.selected_event_id = event_id
        self.update()

    def set_reduced_motion(self, reduced: bool) -> None:
        self._reduced = bool(reduced)
        self.update()

    # ------------------------------------------------------------- geometry
    def _plot_rect(self) -> QRectF:
        return QRectF(
            AXIS_MARGIN_LEFT,
            AXIS_MARGIN_TOP,
            max(1.0, self.width() - AXIS_MARGIN_LEFT - AXIS_MARGIN_RIGHT),
            max(1.0, self.height() - AXIS_MARGIN_TOP - AXIS_MARGIN_BOTTOM),
        )

    def _window(self) -> WaveWindow | None:
        if self.mode == "signal":
            return self.signals.window if self.signals is not None else None
        return self.waveform.window if self.waveform is not None else None

    def _x_for(self, t: float, window: WaveWindow, rect: QRectF) -> float:
        if window.span <= 0:
            return rect.left()
        fraction = (t - window.start) / window.span
        return rect.left() + min(max(fraction, 0.0), 1.0) * rect.width()

    def _t_for(self, x: float, window: WaveWindow, rect: QRectF) -> float:
        if rect.width() <= 0:
            return window.start
        fraction = min(max((x - rect.left()) / rect.width(), 0.0), 1.0)
        return window.start + fraction * window.span

    def _lane_rows(self, count: int, rect: QRectF) -> list[float]:
        """Center-y of each lane, evenly spaced inside the plot rect."""
        count = max(1, count)
        step = rect.height() / count
        return [rect.top() + (index + 0.5) * step for index in range(count)]

    # ---------------------------------------------------------------- paint
    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        palette = palette_for(_theme_name())

        painter.fillRect(self.rect(), QColor(palette.surface2))
        rect = self._plot_rect()
        window = self._window()
        if window is None:
            self._paint_placeholder(painter, palette, rect)
            painter.end()
            return

        self._paint_grid(painter, palette, rect, window)
        if self.mode == "signal":
            self._paint_signals(painter, palette, rect, window)
        else:
            self._paint_events(painter, palette, rect, window)
        self._paint_gaps(painter, palette, rect, window)
        self._paint_cursor(painter, palette, rect, window)
        painter.end()

    def _paint_placeholder(self, painter: QPainter, palette: Palette, rect: QRectF) -> None:
        painter.setPen(QPen(QColor(palette.dim), 1))
        font = QFont(self.font())
        font.setPixelSize(11)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "等待采集源 · 没有可绘制的事件")

    def _paint_grid(self, painter: QPainter, palette: Palette, rect: QRectF, window: WaveWindow) -> None:
        grid_pen = QPen(QColor(palette.line), 1, Qt.PenStyle.DotLine)
        painter.setPen(grid_pen)
        for index in range(7):
            x = rect.left() + rect.width() * index / 6
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            label = self._axis_label(window.span * index / 6)
            painter.setPen(QPen(QColor(palette.dim), 1))
            painter.drawText(QRectF(x - 24, rect.bottom() + 4, 48, 14), Qt.AlignmentFlag.AlignCenter, label)
            painter.setPen(grid_pen)
        for index in range(5):
            y = rect.top() + rect.height() * index / 4
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
        axis_pen = QPen(QColor(palette.muted), 1)
        painter.setPen(axis_pen)
        painter.drawLine(QPointF(rect.left(), rect.bottom()), QPointF(rect.right(), rect.bottom()))
        painter.drawLine(QPointF(rect.left(), rect.top()), QPointF(rect.left(), rect.bottom()))

    @staticmethod
    def _axis_label(seconds: float) -> str:
        if seconds < 60:
            return f"{seconds:.0f}s"
        return f"{seconds / 60:.0f}m"

    # ---- event mode
    def _paint_events(self, painter: QPainter, palette: Palette, rect: QRectF, window: WaveWindow) -> None:
        waveform = self.waveform
        if waveform is None:
            return
        lanes = self._visible_digital_lanes(waveform.lanes)
        rows = self._lane_rows(len(lanes), rect)
        row_by_lane = {lane.id: rows[index] for index, lane in enumerate(lanes)}

        label_font = QFont(self.font())
        label_font.setPixelSize(10)
        painter.setFont(label_font)
        for lane in lanes:
            y = row_by_lane[lane.id]
            painter.setPen(QPen(QColor(palette.muted), 1))
            painter.drawText(QRectF(4, y - 8, AXIS_MARGIN_LEFT - 10, 16), Qt.AlignmentFlag.AlignVCenter, lane.label)
            painter.setPen(QPen(QColor(palette.line), 1))
            painter.drawLine(QPointF(rect.left(), y + 12), QPointF(rect.right(), y + 12))

        if not waveform.downsampled:
            for wave_event in waveform.events:
                y = row_by_lane.get(wave_event.lane)
                if y is None:
                    continue
                self._paint_event_mark(painter, palette, rect, window, wave_event, y)
        else:
            for bucket in waveform.density:
                # density is lane-agnostic; draw it as a band on every visible lane
                for lane in lanes:
                    y = row_by_lane[lane.id]
                    self._paint_density_bucket(painter, palette, rect, window, bucket.start, bucket.end, bucket.count, y)

    def _paint_event_mark(
        self,
        painter: QPainter,
        palette: Palette,
        rect: QRectF,
        window: WaveWindow,
        wave_event: WaveEvent,
        y: float,
    ) -> None:
        x = self._x_for(wave_event.t_monotonic, window, rect)
        if x < rect.left() - MARK_WIDTH or x > rect.right() + MARK_WIDTH:
            return
        color = _color(palette, _SEVERITY_TOKEN.get(wave_event.severity, "blue"))
        selected = wave_event.event_id == self.selected_event_id
        painter.setPen(QPen(QColor(palette.text) if selected else QColor(palette.surface), 1.6 if selected else 1.0))
        painter.setBrush(QBrush(color))
        painter.drawRoundedRect(
            QRectF(x - MARK_WIDTH / 2, y - MARK_HEIGHT / 2 + 4, MARK_WIDTH, MARK_HEIGHT),
            1.0,
            1.0,
        )

    def _paint_density_bucket(
        self,
        painter: QPainter,
        palette: Palette,
        rect: QRectF,
        window: WaveWindow,
        start: float,
        end: float,
        count: int,
        y: float,
    ) -> None:
        x0 = self._x_for(start, window, rect)
        x1 = self._x_for(end, window, rect)
        width = max(1.0, x1 - x0)
        height = min(18.0, 4.0 + math.log2(1 + count) * 2.0)
        painter.setPen(Qt.PenStyle.NoPen)
        color = QColor(palette.blue)
        color.setAlpha(170)
        painter.setBrush(QBrush(color))
        painter.drawRect(QRectF(x0, y - height / 2 + 4, width, height))

    # ---- signal mode
    def _paint_signals(self, painter: QPainter, palette: Palette, rect: QRectF, window: WaveWindow) -> None:
        build = self.signals
        if build is None:
            return
        series_list = [series for series in build.series]
        rows = self._lane_rows(max(1, len(series_list)), rect)
        label_font = QFont(self.font())
        label_font.setPixelSize(10)
        painter.setFont(label_font)

        for index, series in enumerate(series_list):
            center = rows[index]
            band_height = rect.height() / max(1, len(series_list))
            painter.setPen(QPen(QColor(palette.muted), 1))
            painter.drawText(QRectF(4, center - 8, AXIS_MARGIN_LEFT - 10, 14), Qt.AlignmentFlag.AlignVCenter, series.label)
            if series.unit:
                painter.setPen(QPen(QColor(palette.dim), 1))
                painter.drawText(QRectF(4, center + 4, AXIS_MARGIN_LEFT - 10, 12), Qt.AlignmentFlag.AlignVCenter, series.unit)
            self._paint_series(painter, palette, rect, window, series, center, band_height)

    def _paint_series(
        self,
        painter: QPainter,
        palette: Palette,
        rect: QRectF,
        window: WaveWindow,
        series: SignalSeries,
        center: float,
        band_height: float,
    ) -> None:
        if series.empty:
            painter.setPen(QPen(QColor(palette.dim), 1, Qt.PenStyle.DashLine))
            painter.drawLine(
                QPointF(rect.left(), center),
                QPointF(rect.right(), center),
            )
            return
        low = series.min_value if series.min_value is not None else 0.0
        high = series.max_value if series.max_value is not None else 1.0
        spread = (high - low) or 1.0
        usable = max(8.0, band_height * 0.6)
        top = center - usable / 2

        def y_for(value: float) -> float:
            return top + usable - ((value - low) / spread) * usable

        polygon = QPolygonF()
        for t, value in series.points:
            polygon.append(QPointF(self._x_for(t, window, rect), y_for(value)))
        color = _color(palette, series.color_token)
        painter.setPen(QPen(color, 1.6))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if len(polygon) >= 2:
            painter.drawPolyline(polygon)
        else:
            painter.setBrush(QBrush(color))
            painter.drawEllipse(polygon.at(0), 1.6, 1.6) if polygon.size() else None

        if series.threshold is not None and low - spread <= series.threshold <= high + spread:
            threshold_y = y_for(series.threshold)
            dash = QPen(QColor(palette.red), 1)
            dash.setStyle(Qt.PenStyle.DashLine)
            painter.setPen(dash)
            painter.drawLine(QPointF(rect.left(), threshold_y), QPointF(rect.right(), threshold_y))

    # ---- gaps + cursor
    def _paint_gaps(self, painter: QPainter, palette: Palette, rect: QRectF, window: WaveWindow) -> None:
        gaps: tuple[WaveGap, ...] = ()
        if self.mode == "event" and self.waveform is not None:
            gaps = self.waveform.gaps
        if not gaps:
            return
        for gap in gaps:
            x0 = self._x_for(gap.start, window, rect)
            x1 = self._x_for(gap.end, window, rect)
            width = max(1.0, x1 - x0)
            painter.fillRect(QRectF(x0, rect.top(), width, rect.height()), QColor(palette.bad_soft))
            painter.setPen(QPen(QColor(palette.red), 1, Qt.PenStyle.DotLine))
            painter.drawRect(QRectF(x0, rect.top(), width, rect.height()))
            painter.setPen(QPen(QColor(palette.red), 1))
            painter.drawText(
                QRectF(x0 + 3, rect.top() + 2, max(40, width - 6), 12),
                Qt.AlignmentFlag.AlignLeft,
                gap.code,
            )

    def _paint_cursor(self, painter: QPainter, palette: Palette, rect: QRectF, window: WaveWindow) -> None:
        x = self._x_for(window.cursor, window, rect)
        band = QRectF(x - 6, rect.top(), 12, rect.height())
        band_color = QColor(palette.accent)
        band_color.setAlpha(26)
        painter.fillRect(band, band_color)
        pen = QPen(QColor(palette.accent_hi), 1.2)
        pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(palette.accent_hi)))
        painter.drawEllipse(QPointF(x, rect.top()), 3.0, 3.0)

    # ---------------------------------------------------------------- input
    def _visible_digital_lanes(self, lanes: tuple[WaveLane, ...]) -> list[WaveLane]:
        visible = [lane for lane in lanes if lane.visible]
        return visible

    def _event_at(self, x: float, y: float) -> WaveEvent | None:
        waveform = self.waveform
        window = self._window()
        if waveform is None or window is None or self.mode != "event":
            return None
        rect = self._plot_rect()
        lanes = self._visible_digital_lanes(waveform.lanes)
        rows = self._lane_rows(len(lanes), rect)
        row_by_lane = {lane.id: rows[index] for index, lane in enumerate(lanes)}
        tolerance = HIT_RADIUS_PX / rect.width() * window.span if rect.width() > 0 else 0.0
        t = self._t_for(x, window, rect)
        best: WaveEvent | None = None
        best_distance = HIT_RADIUS_PX
        for wave_event in waveform.events:
            lane_y = row_by_lane.get(wave_event.lane)
            if lane_y is None:
                continue
            if abs(lane_y + 4 - y) > MARK_HEIGHT:
                continue
            dx = abs(self._x_for(wave_event.t_monotonic, window, rect) - x)
            if dx <= best_distance and abs(wave_event.t_monotonic - t) <= max(tolerance, 1e-9):
                best = wave_event
                best_distance = dx
        return best

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        window = self._window()
        if window is None:
            return
        rect = self._plot_rect()
        position = event.position()
        t = self._t_for(position.x(), window, rect)
        self.hover_time = t
        self.cursorMoved.emit(t)
        hit = self._event_at(position.x(), position.y())
        if hit is not None:
            QToolTip.showText(
                event.globalPosition().toPoint(),
                f"{hit.label}\n{hit.session_id} · {hit.kind} · {hit.severity}",
                self,
            )
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        else:
            QToolTip.hideText()
            self.setCursor(Qt.CursorShape.CrossCursor)
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() != Qt.MouseButton.LeftButton:
            return
        window = self._window()
        if window is None:
            return
        rect = self._plot_rect()
        hit = self._event_at(event.position().x(), event.position().y())
        if hit is not None:
            self.eventActivated.emit(hit.event_id)
        else:
            self.cursorMoved.emit(self._t_for(event.position().x(), window, rect))

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802
        window = self._window()
        if window is None:
            return
        rect = self._plot_rect()
        anchor = self._t_for(event.position().x(), window, rect)
        delta = event.angleDelta().y()
        factor = 1.2 if delta > 0 else 1 / 1.2
        span = max(0.1, min(300.0, window.span / factor))
        fraction = 0.0 if window.span <= 0 else (anchor - window.start) / window.span
        start = anchor - fraction * span
        self.windowRequested.emit(start, start + span)

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(760, 240)

    def keyboard_events(self) -> list[str]:
        if self.waveform is None:
            return []
        return [event.event_id for event in self.waveform.events]

    def keyPressEvent(self, event) -> None:  # noqa: N802
        if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right) and self.waveform is not None:
            events = self.waveform.events
            if not events:
                return
            ids = [item.event_id for item in events]
            try:
                index = ids.index(self.selected_event_id) if self.selected_event_id else -1
            except ValueError:
                index = -1
            step = 1 if event.key() == Qt.Key.Key_Right else -1
            index = min(max(index + step, 0), len(ids) - 1)
            self.eventActivated.emit(ids[index])
            event.accept()
            return
        super().keyPressEvent(event)