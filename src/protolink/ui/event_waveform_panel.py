"""Event waveform page (``event_waveform``).

Composes the shared P7 primitives with :class:`WaveCanvas` and reads only real
evidence:

* events come from :class:`PacketInspectorState` (the same ``StructuredLogEntry``
  stream the packet inspector shows), so a waveform event id equals the packet
  inspector row id and a click can hand the same frame to that page;
* signal samples come from :class:`RegisterMonitorService` plus the real
  :class:`RegisterPoint` metadata;
* when no capture exists the page shows an empty state and labels the axis
  source explicitly (``capture`` / ``replay`` / ``example``). It never renders
  invented data as live.

Gaps and overflow are explicit: the panel exposes :meth:`record_gap` and
:meth:`record_overflow` for the capture layer to report them. The page does not
infer a gap because a link was merely idle.
"""
from __future__ import annotations

import time
from datetime import UTC, datetime

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from protolink.application.register_monitor_service import RegisterMonitorService
from protolink.core.event_waveform import (
    BUFFER_OVERFLOW,
    CAPTURE_GAP,
    DEFAULT_LANES,
    LANE_IDS,
    SOURCE_CAPTURE,
    SOURCE_EXAMPLE,
    SOURCE_LABELS,
    SOURCE_REPLAY,
    SignalSample,
    SignalTrack,
    WaveEvent,
    WaveGap,
    WaveLane,
    WaveWindow,
    build_signal_series,
    build_waveform,
    from_log_entry,
)
from protolink.core.logging import StructuredLogEntry
from protolink.core.packet_inspector import PacketInspectorState
from protolink.core.register_monitor import RegisterPoint
from protolink.ui.wave_canvas import WaveCanvas
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EmptyState,
    EvidenceStrip,
    LinkBar,
    PageHeader,
    RecordTable,
)

SOURCE_TEXT = {
    SOURCE_CAPTURE: "真实采集",
    SOURCE_REPLAY: "回放",
    SOURCE_EXAMPLE: "示例采集",
}

STATE_DEFINITIONS = {
    "empty": (
        "还没有采集源。先在任一条链路开始收发，或导入一份 capture；事件与波形会共用同一份证据。",
        "打开采集源",
        "等待采集源",
    ),
    "loading": (
        "正在从 capture 索引事件；不会用占位波形填充。",
        "取消",
        "正在聚合证据…",
    ),
    "waiting": (
        "采集源已打开，等待第一帧到达；超时不会伪造数据。",
        "取消等待",
        "等待首帧",
    ),
    "error": (
        "波形窗口内事件不连续；缺口已标记，不以插值伪造。",
        "重试",
        "采集不连续",
    ),
    "fault": (
        "环形缓冲已满，旧事件被降采样；已保留最后 24h 的索引与告警。",
        "重试",
        "缓冲溢出",
    ),
}
ERROR_CODE = {"error": CAPTURE_GAP, "fault": BUFFER_OVERFLOW}

EVENT_TABLE_COLUMNS = [
    {"key": "time", "label": "时间", "width": 104},
    {"key": "lane", "label": "轨", "width": 52},
    {"key": "kind", "label": "类型", "width": 52},
    {"key": "severity", "label": "级别", "width": 52},
    {"key": "session", "label": "会话", "width": 116},
    {"key": "label", "label": "事件"},
]

NARROW_HIDE_SESSION_BELOW = 1300


def _format_time(seconds: float) -> str:
    whole = int(max(0.0, seconds))
    millis = int(round((max(0.0, seconds) - whole) * 1000))
    if millis >= 1000:
        whole += 1
        millis -= 1000
    base = datetime.fromtimestamp(whole, tz=UTC).astimezone()
    return f"{base:%H:%M:%S}.{millis:03d}"


def _format_duration(seconds: float) -> str:
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    if seconds < 60:
        return f"{seconds:.1f}s"
    return f"{seconds / 60:.1f}min"


class _WaveContext(QWidget):
    """Right rail: capture state, cursor, legend, evidence retention."""

    lane_toggled = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("WaveContext")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.state_card = QFrame()
        self.state_card.setObjectName("Panel")
        state_layout = QVBoxLayout(self.state_card)
        state_layout.setContentsMargins(12, 10, 12, 10)
        state_layout.setSpacing(3)
        self.state_title = QLabel("采集状态")
        self.state_title.setObjectName("SectionTitle")
        self.state_badge = QLabel("EMPTY")
        self.state_badge.setObjectName("ContextValue")
        self.window_label = QLabel("窗口 60s")
        self.window_label.setObjectName("ContextKey")
        self.error_label = QLabel("错误码 —")
        self.error_label.setObjectName("ContextKey")
        self.gap_label = QLabel("缺口 0")
        self.gap_label.setObjectName("ContextKey")
        self.source_label = QLabel("来源 —")
        self.source_label.setObjectName("ContextKey")
        for widget in (
            self.state_title,
            self.state_badge,
            self.window_label,
            self.error_label,
            self.gap_label,
            self.source_label,
        ):
            state_layout.addWidget(widget)
        layout.addWidget(self.state_card)

        self.cursor_card = QFrame()
        self.cursor_card.setObjectName("Panel")
        cursor_layout = QVBoxLayout(self.cursor_card)
        cursor_layout.setContentsMargins(12, 10, 12, 10)
        cursor_layout.setSpacing(3)
        cursor_title = QLabel("游标")
        cursor_title.setObjectName("SectionTitle")
        self.cursor_time = QLabel("—")
        self.cursor_time.setObjectName("ContextValue")
        self.cursor_event = QLabel("选中 —")
        self.cursor_event.setObjectName("ContextKey")
        self.cursor_session = QLabel("会话 —")
        self.cursor_session.setObjectName("ContextKey")
        self.cursor_delta = QLabel("ΔT —")
        self.cursor_delta.setObjectName("ContextKey")
        for widget in (cursor_title, self.cursor_time, self.cursor_event, self.cursor_session, self.cursor_delta):
            cursor_layout.addWidget(widget)
        layout.addWidget(self.cursor_card)

        self.legend_card = QFrame()
        self.legend_card.setObjectName("Panel")
        legend_layout = QVBoxLayout(self.legend_card)
        legend_layout.setContentsMargins(12, 10, 12, 10)
        legend_layout.setSpacing(3)
        legend_title = QLabel("图例")
        legend_title.setObjectName("SectionTitle")
        legend_layout.addWidget(legend_title)
        self._lane_buttons: dict[str, QPushButton] = {}
        for lane in DEFAULT_LANES:
            button = QPushButton(lane.label)
            button.setObjectName(f"WaveLegend_{lane.id}")
            button.setCheckable(True)
            button.setChecked(lane.visible)
            button.setToolTip(f"显示/隐藏{lane.label}轨")
            button.clicked.connect(lambda _checked, lane_id=lane.id: self.lane_toggled.emit(lane_id))
            legend_layout.addWidget(button)
            self._lane_buttons[lane.id] = button
        layout.addWidget(self.legend_card)

        self.detail = DetailPane()
        self.detail.title_label.setText("选中事件")
        layout.addWidget(self.detail)
        layout.addStretch(1)

    def set_state(self, state: str, error_code: str = "", gap_count: int = 0, source: str = "") -> None:
        badge = {
            "normal": "LIVE",
            "empty": "EMPTY",
            "loading": "LOADING",
            "waiting": "WAITING",
            "error": "ERROR",
            "fault": "FAULT",
        }.get(state, "EMPTY")
        self.state_badge.setText(badge)
        self.error_label.setText(f"错误码 {error_code}" if error_code else "错误码 —")
        self.gap_label.setText(f"缺口 {gap_count}")
        self.source_label.setText(f"来源 {SOURCE_TEXT.get(source, '—') if source else '—'}")

    def set_window(self, span: float) -> None:
        self.window_label.setText(f"窗口 {span:g}s")

    def set_cursor(self, seconds: float | None, wave_event: WaveEvent | None, delta: float | None) -> None:
        self.cursor_time.setText(_format_time(seconds) if seconds is not None else "—")
        if wave_event is None:
            self.cursor_event.setText("选中 —")
            self.cursor_session.setText("会话 —")
        else:
            self.cursor_event.setText(f"选中 {wave_event.kind} · {wave_event.severity}")
            self.cursor_session.setText(f"会话 {wave_event.session_id or '—'}")
        self.cursor_delta.setText(f"ΔT {_format_duration(delta)}" if delta is not None else "ΔT —")

    def sync_lane(self, lane_id: str, visible: bool) -> None:
        button = self._lane_buttons.get(lane_id)
        if button is not None:
            button.setChecked(visible)
            button.setText(DEFAULT_LANES[LANE_IDS.index(lane_id)].label)

    def show_detail(self, wave_event: WaveEvent, frame_text: str) -> None:
        self.detail.set_detail(
            title="选中事件",
            badge=f"{wave_event.kind} · {wave_event.severity}",
            raw=frame_text,
            pairs={
                "会话": wave_event.session_id or "—",
                "时间": _format_time(wave_event.t_monotonic),
                "轨": wave_event.lane,
                "证据": wave_event.payload_digest or "—",
            },
        )

    def show_expired(self, wave_event: WaveEvent) -> None:
        self.detail.set_detail(
            title="证据已过期",
            badge="EXPIRED",
            raw="",
            pairs={
                "会话": wave_event.session_id or "—",
                "时间": _format_time(wave_event.t_monotonic),
                "原因": "对应原始帧已被缓冲回收",
                "下一步": "去报文台 / 导出证据",
            },
        )


class EventWaveformPanel(QWidget):
    """W · 共享能力: 事件波形."""

    proposal_note = "提案 · 新增能力"

    def __init__(
        self,
        inspector: PacketInspectorState,
        register_monitor_service: RegisterMonitorService | None = None,
    ) -> None:
        super().__init__()
        self.inspector = inspector
        self.register_monitor_service = register_monitor_service

        self._window = WaveWindow(0.0, 60.0, 0.0)
        self._source = SOURCE_CAPTURE
        self._mode = "event"
        self._state = "normal"
        self._state_is_operator = False
        self._lanes: dict[str, bool] = {lane.id: lane.visible for lane in DEFAULT_LANES}
        self._gaps: list[WaveGap] = []
        self._gaps_enabled: dict[str, bool] = {CAPTURE_GAP: True, BUFFER_OVERFLOW: True}
        self._selected_event_id: str | None = None
        self._user_navigated = False
        self._waveform_rows: list[dict] = []
        self._signal_samples_cache: list[SignalSample] = []
        # signal samples use the same axis as events: seconds since _t0_utc
        self._signal_now = self._default_signal_time
        self._narrow_columns: bool | None = None
        self._t0_monotonic = time.monotonic()
        self._t0_utc = datetime.now(UTC)

        self._build_ui()
        self._unsubscribe_inspector = self.inspector.subscribe(self.refresh)
        self.refresh()

    # ------------------------------------------------------------------ build
    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        page = QWidget()
        page.setObjectName("WavePage")
        root = QVBoxLayout(page)
        root.setContentsMargins(16, 10, 16, 12)
        root.setSpacing(8)

        self.header = PageHeader()
        self.header.set_page(
            eyebrow="CAPABILITY · EVENT WAVEFORM",
            title="事件波形",
            subtitle="把离散事件与寄存器采样放回同一条时间轴：先看因果，再下钻到帧。",
        )
        self.header.set_state("normal", "")
        self.proposal_chip = QLabel(self.proposal_note)
        self.proposal_chip.setObjectName("WaveProposalChip")
        self.proposal_chip.setToolTip("共享能力新增提案；生产接入前不视为已交付功能")
        self.header.actions.addWidget(self.proposal_chip)
        help_button = self.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.pause_action = self.header.add_action("暂停", tooltip="暂停/恢复实时跟随", callback=self.toggle_live)
        self.header.add_action("导出波形", tooltip="导出当前窗口证据", callback=self._export)
        root.addWidget(self.header)

        self.link_bar = LinkBar()
        root.addWidget(self.link_bar)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("WaveTabs")
        self.tabs.currentChanged.connect(self._on_tab_changed)
        root.addWidget(self.tabs, 1)
        self.overview_tab = QWidget()
        self.signal_tab = QWidget()
        self.table_tab = QWidget()
        self.tabs.addTab(self.overview_tab, "事件波形")
        self.tabs.addTab(self.signal_tab, "信号波形")
        self.tabs.addTab(self.table_tab, "事件表")

        self._build_overview_tab()
        self._build_signal_tab()
        self._build_table_tab()

        self.evidence = EvidenceStrip()
        root.addWidget(self.evidence)

        self.state_view = EmptyState()
        self.state_view.hide()
        root.addWidget(self.state_view, 1)

        outer.addWidget(page)

        self.context_widget = _WaveContext()
        self.context_widget.lane_toggled.connect(self.toggle_lane)
        self.context_widget.detail.copy_requested.connect(lambda _text: None)

    def _build_overview_tab(self) -> None:
        layout = QVBoxLayout(self.overview_tab)
        layout.setContentsMargins(0, 6, 0, 0)
        layout.setSpacing(8)

        toolbar = QWidget()
        toolbar.setObjectName("WaveToolbar")
        bar = QHBoxLayout(toolbar)
        bar.setContentsMargins(0, 0, 0, 0)
        bar.setSpacing(6)

        self.mode_event_button = QPushButton("事件轨")
        self.mode_signal_button = QPushButton("信号波形")
        for button in (self.mode_event_button, self.mode_signal_button):
            button.setCheckable(True)
        self.mode_event_button.setChecked(True)
        self.mode_event_button.clicked.connect(lambda: self._set_mode("event"))
        self.mode_signal_button.clicked.connect(lambda: self.tabs.setCurrentIndex(1))
        bar.addWidget(self.mode_event_button)
        bar.addWidget(self.mode_signal_button)

        self.window_combo = QComboBox()
        for value, text in ((1, "1s"), (10, "10s"), (60, "60s"), (300, "5min")):
            self.window_combo.addItem(text, value)
        self.window_combo.setCurrentIndex(2)
        self.window_combo.currentIndexChanged.connect(self._on_window_changed)
        bar.addWidget(self.window_combo)

        for text, tip, factor in (("＋", "放大", 1.25), ("－", "缩小", 0.8)):
            button = QPushButton(text)
            button.setToolTip(tip)
            button.setFixedWidth(30)
            button.clicked.connect(lambda _checked=False, f=factor: self._zoom(f))
            bar.addWidget(button)
        fit_button = QPushButton("Fit")
        fit_button.setToolTip("适配全部已采证据")
        fit_button.clicked.connect(self.fit)
        bar.addWidget(fit_button)

        self.live_button = QPushButton("实时")
        self.live_button.setCheckable(True)
        self.live_button.clicked.connect(self.toggle_live)
        bar.addWidget(self.live_button)
        bar.addStretch(1)
        self.cursor_label = QLabel("游标 —")
        self.cursor_label.setObjectName("WaveCursorLabel")
        bar.addWidget(self.cursor_label)
        layout.addWidget(toolbar)

        card = QFrame()
        card.setObjectName("Panel")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(1, 1, 1, 1)
        card_layout.setSpacing(0)
        self.canvas = WaveCanvas()
        self.canvas.cursorMoved.connect(self._on_cursor_moved)
        self.canvas.eventActivated.connect(self._on_event_activated)
        self.canvas.windowRequested.connect(self._on_window_requested)
        card_layout.addWidget(self.canvas, 1)

        legend = QWidget()
        legend.setObjectName("WaveLegend")
        legend_row = QHBoxLayout(legend)
        legend_row.setContentsMargins(6, 2, 6, 4)
        legend_row.setSpacing(10)
        self._legend_labels: dict[str, QLabel] = {}
        for lane in DEFAULT_LANES:
            label = QLabel(f"■ {lane.label}")
            label.setObjectName(f"WaveLegendLabel_{lane.id}")
            legend_row.addWidget(label)
            self._legend_labels[lane.id] = label
        self.legend_row_widget = legend
        self.legend_note = QLabel("颜色 + 文字双编码 · 不只用颜色")
        self.legend_note.setObjectName("WaveLegendNote")
        legend_row.addStretch(1)
        legend_row.addWidget(self.legend_note)
        card_layout.addWidget(legend)

        self.detail_note = QLabel("")
        self.detail_note.setObjectName("WaveDetailNote")
        self.detail_note.setWordWrap(True)
        card_layout.addWidget(self.detail_note)
        layout.addWidget(card, 1)

        self.note_label = QLabel("")
        self.note_label.setObjectName("WaveProvNote")
        self.note_label.setWordWrap(True)
        layout.addWidget(self.note_label)

    def _build_signal_tab(self) -> None:
        layout = QVBoxLayout(self.signal_tab)
        layout.setContentsMargins(0, 6, 0, 0)
        layout.setSpacing(8)
        legend = QLabel("阈值线 · 采样 1:1 · 单位/缩放/字节序来自寄存器点位定义")
        legend.setObjectName("WaveLegendNote")
        layout.addWidget(legend)
        self.signal_canvas = WaveCanvas()
        self.signal_canvas.set_mode("signal")
        layout.addWidget(self.signal_canvas, 1)
        self.signal_note = QLabel(
            "寄存器采样需先有已连接链路与点位定义；没有采样时显示空态，不绘制占位曲线。"
        )
        self.signal_note.setObjectName("WaveProvNote")
        self.signal_note.setWordWrap(True)
        layout.addWidget(self.signal_note)

    def _build_table_tab(self) -> None:
        layout = QVBoxLayout(self.table_tab)
        layout.setContentsMargins(0, 6, 0, 0)
        layout.setSpacing(8)
        self.event_table = RecordTable()
        self.event_table.set_columns(EVENT_TABLE_COLUMNS)
        self.event_table.table.setObjectName("WaveEventTable")
        self.event_table.record_selected.connect(self._on_table_row_selected)
        layout.addWidget(self.event_table, 1)

        stats = QWidget()
        stats_layout = QGridLayout(stats)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setHorizontalSpacing(8)
        self.total_label = QLabel("事件 0")
        self.total_label.setObjectName("WaveStat")
        self.error_count_label = QLabel("错误 0")
        self.error_count_label.setObjectName("WaveStat")
        self.coverage_label = QLabel("覆盖 —")
        self.coverage_label.setObjectName("WaveStat")
        for index, label in enumerate((self.total_label, self.error_count_label, self.coverage_label)):
            stats_layout.addWidget(label, 0, index)
            stats_layout.setColumnStretch(index, 1)
        layout.addWidget(stats)

    # ---------------------------------------------------------------- actions
    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def toggle_live(self) -> None:
        self._window = WaveWindow(
            self._window.start,
            self._window.end,
            self._window.cursor,
            not self._window.live,
        )
        self.refresh()

    def _set_mode(self, mode: str) -> None:
        self._mode = "signal" if mode == "signal" else "event"
        button = getattr(self, "mode_event_button", None)
        if button is not None:
            button.setChecked(self._mode == "event")
        canvas = getattr(self, "canvas", None)
        if canvas is not None:
            canvas.set_mode(self._mode)

    def fit(self) -> None:
        self._user_navigated = True
        extent = self._capture_extent()
        self._window = self._window.fit(extent)
        self.refresh()

    def _zoom(self, factor: float) -> None:
        self._user_navigated = True
        self._window = self._window.zoom_at(self._window.cursor, factor)
        self.refresh()

    def _on_window_changed(self) -> None:
        self._user_navigated = True
        span = float(self.window_combo.currentData() or 60)
        center = (self._window.start + self._window.end) / 2
        start = center - span / 2
        self._window = WaveWindow(start, start + span, self._window.cursor, self._window.live)
        self.refresh()

    def _on_window_requested(self, start: float, end: float) -> None:
        self._user_navigated = True
        self._window = WaveWindow(start, end, self._window.cursor, False)
        self._sync_window_combo()
        self.refresh()

    def _sync_window_combo(self) -> None:
        span = self._window.span
        best_index = 2
        best_delta = float("inf")
        for index in range(self.window_combo.count()):
            value = float(self.window_combo.itemData(index))
            delta = abs(value - span)
            if delta < best_delta:
                best_delta = delta
                best_index = index
        if self.window_combo.currentIndex() != best_index:
            self.window_combo.blockSignals(True)
            self.window_combo.setCurrentIndex(best_index)
            self.window_combo.blockSignals(False)

    def toggle_lane(self, lane_id: str) -> None:
        if lane_id not in self._lanes:
            return
        self._lanes[lane_id] = not self._lanes[lane_id]
        self.context_widget.sync_lane(lane_id, self._lanes[lane_id])
        self.refresh()

    def _export(self) -> None:
        window = self.window()
        opener = getattr(window, "open_export_dialog", None)
        if callable(opener):
            opener("waveform")
            return
        if hasattr(window, "toast"):
            window.toast.show_message("当前窗口不支持导出对话框", tone="error")

    def window_snapshot_for_export(self) -> dict[str, object]:
        """Machine-readable window facts the export dialog can cite."""
        events = self._current_events()
        visible = [event for event in events if self._window.contains(event.t_monotonic)]
        return {
            "page": "event_waveform",
            "source": self._source,
            "window": [self._window.start, self._window.end],
            "cursor": self._window.cursor,
            "events": len(visible),
            "lane_ids": [lane_id for lane_id, on in self._lanes.items() if on],
            "gaps": [{"start": gap.start, "end": gap.end, "code": gap.code} for gap in self._gaps],
        }

    def _on_tab_changed(self, index: int) -> None:
        self._set_mode("signal" if index == 1 else ("event" if index == 0 else self._mode))
        canvas = getattr(self, "canvas", None)
        if canvas is not None:
            canvas.setVisible(index == 0)
        signal_canvas = getattr(self, "signal_canvas", None)
        if index == 1 and signal_canvas is not None:
            signal_canvas.set_signals(self._build_signals())

    def _on_cursor_moved(self, t: float) -> None:
        self._window = self._window.with_cursor(t)
        self._update_cursor_labels()

    def _on_event_activated(self, event_id: str) -> None:
        self._selected_event_id = event_id
        self.canvas.set_selected(event_id)
        self._update_selection()

    def _on_table_row_selected(self, row: dict) -> None:
        event_id = row.get("event_id")
        if event_id:
            self._on_event_activated(str(event_id))

    def _update_selection(self) -> None:
        """Sync the selected event to the canvas, table and right rail."""
        selected = self._selected_event()
        canvas = getattr(self, "canvas", None)
        if canvas is not None:
            canvas.set_selected(self._selected_event_id)
        if selected is None:
            if self._selected_event_id is not None:
                self.context_widget.set_cursor(None, None, None)
                self.context_widget.detail.set_detail(
                    title="证据已过期",
                    badge="EXPIRED",
                    raw="",
                    pairs={
                        "事件": self._selected_event_id,
                        "原因": "对应原始帧已被缓冲回收",
                        "下一步": "去报文台 / 导出证据",
                    },
                )
                return
            self.context_widget.set_cursor(None, None, None)
            self.context_widget.detail.set_detail(
                title="选中事件", badge="", raw="", pairs={"状态": "当前窗口没有可选中事件"}
            )
            return
        self._window = self._window.with_cursor(selected.t_monotonic)
        self.canvas.set_waveform(build_waveform(
            self._current_events(),
            window=self._window,
            lanes=self._visible_lanes(),
            gaps=self._gaps_for_source(self._source_entries()),
        ))
        delta = abs(selected.t_monotonic - self._window.cursor)
        self.context_widget.set_cursor(self._window.cursor, selected, delta)
        frame_text = self._frame_text(selected)
        if frame_text is None:
            self.context_widget.show_expired(selected)
        else:
            self.context_widget.show_detail(selected, frame_text)
        self.cursor_label.setText(f"游标 {_format_time(self._window.cursor)}")
        # mirror the selection into the table without re-entering refresh
        if self.event_table.model.columnCount():
            self.event_table.set_rows(self._waveform_rows, empty_title="当前窗口没有事件")

    # ------------------------------------------------------------- data glue
    def _source_entries(self) -> list[StructuredLogEntry]:
        return self.inspector.visible_entries()

    def _entry_to_event(self, entry: StructuredLogEntry) -> WaveEvent:
        t_monotonic = self._monotonic_for(entry)
        return from_log_entry(entry, t_monotonic=t_monotonic, source=self._source)

    def _monotonic_for(self, entry: StructuredLogEntry) -> float:
        stamp = entry.timestamp
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=UTC)
        return (stamp - self._t0_utc).total_seconds()

    def _default_signal_time(self) -> float:
        entries = self.inspector.visible_entries() if self.inspector is not None else []
        if entries:
            return max(self._monotonic_for(entry) for entry in entries)
        return (datetime.now(UTC) - self._t0_utc).total_seconds()

    def _capture_extent(self) -> tuple[float, float] | None:
        entries = self._source_entries()
        if not entries:
            return None
        times = [self._monotonic_for(entry) for entry in entries]
        return (min(times), max(times))

    def _visible_lanes(self) -> tuple[WaveLane, ...]:
        return tuple(
            WaveLane(lane.id, lane.label, lane.color_token, self._lanes.get(lane.id, lane.visible), lane.kind)
            for lane in DEFAULT_LANES
        )

    def _gaps_for_source(self, entries: list[StructuredLogEntry]) -> tuple[WaveGap, ...]:
        if self._source == SOURCE_EXAMPLE:
            # Example data has no capture source, so nothing is marked as a gap.
            return ()
        return tuple(gap for gap in self._gaps if self._gaps_enabled.get(gap.code, True))

    def _build_signals(self):
        samples = list(self._signal_samples_cache)
        tracks = self._signal_tracks()
        return build_signal_series(samples, window=self._window, tracks=tracks)

    def _signal_tracks(self) -> tuple[SignalTrack, ...]:
        """Tracks come from real data only.

        Names and units are taken from the samples' own ``RegisterPoint``
        metadata; when a register monitor is attached, its defined point names
        are included too (so an idle point still shows an empty track rather
        than vanishing). No threshold is invented — the product has no
        per-point threshold field yet.
        """
        tokens = ("accent", "blue", "green", "violet")
        ordered: list[str] = []
        units: dict[str, str] = {}
        for sample in self._signal_samples_cache:
            if sample.signal_id and sample.signal_id not in units:
                ordered.append(sample.signal_id)
                units[sample.signal_id] = sample.unit
        if self.register_monitor_service is not None:
            for name in self.register_monitor_service.snapshot.point_names:
                if name not in units:
                    ordered.append(name)
                    units[name] = ""
        tracks: list[SignalTrack] = []
        for index, name in enumerate(ordered[:8]):
            tracks.append(
                SignalTrack(
                    id=name,
                    label=name,
                    unit=units.get(name, ""),
                    color_token=tokens[index % len(tokens)],
                )
            )
        return tuple(tracks)

    # ------------------------------------------------------------ public API
    def record_gap(self, start: float, end: float, code: str = CAPTURE_GAP) -> None:
        """Report a real capture gap; the page never invents one."""
        if start <= end:
            self._gaps.append(WaveGap(start, end, code))
            self.refresh()

    def record_overflow(self, start: float, end: float) -> None:
        self.record_gap(start, end, BUFFER_OVERFLOW)
        self.set_state("fault")

    def add_signal_sample(
        self,
        point: RegisterPoint,
        value: float,
        t_monotonic: float | None = None,
    ) -> None:
        """Append a real decoded register sample on the event axis."""
        from protolink.core.event_waveform import from_register_sample

        seconds = self._signal_now() if t_monotonic is None else float(t_monotonic)
        self._signal_samples_cache.append(
            from_register_sample(point, value, t_monotonic=seconds, source=self._source)
        )
        self._signal_samples_cache = self._signal_samples_cache[-20_000:]
        self.signal_canvas.set_signals(self._build_signals())

    def set_source(self, source: str) -> None:
        if source not in SOURCE_LABELS:
            raise ValueError(f"unknown source: {source}")
        self._source = source
        self.refresh()

    def set_state(self, state: str) -> None:
        self._state = state if state in STATE_DEFINITIONS or state == "normal" else "normal"
        self._state_is_operator = state != "empty"
        self.refresh()

    # ---------------------------------------------------------------- refresh
    def refresh(self) -> None:
        entries = self._source_entries()

        if self._state == "normal" and not entries:
            self._state = "empty"
            self._state_is_operator = False
        elif self._state == "empty" and entries and not getattr(self, "_state_is_operator", False):
            self._state = "normal"

        if entries and (self._window.live or not self._user_navigated):
            latest = max(self._monotonic_for(entry) for entry in entries)
            span = self._window.span
            self._window = WaveWindow(
                latest - span,
                latest,
                self._window.cursor if self._window.live else latest,
                self._window.live,
            )

        events = [self._entry_to_event(entry) for entry in entries]
        waveform = build_waveform(
            events,
            window=self._window,
            lanes=self._visible_lanes(),
            gaps=self._gaps_for_source(entries),
        )

        if self._selected_event_id is None and waveform.events:
            self._selected_event_id = waveform.events[0].event_id
        if self._selected_event_id is not None and not any(
            event.event_id == self._selected_event_id for event in waveform.events
        ):
            self._selected_event_id = waveform.events[0].event_id if waveform.events else None

        self.canvas.set_waveform(waveform)
        self.canvas.set_selected(self._selected_event_id)
        self.canvas.set_mode("event")

        self._waveform_rows = [self._row_for(event) for event in waveform.events]
        self.event_table.set_rows(
            self._waveform_rows,
            empty_title="当前窗口没有事件",
            empty_detail="移动窗口或缩放后可重新查看；没有事件时不伪造标记。",
        )
        self._apply_state_view()
        self._update_header(waveform)
        self._update_rail(waveform)
        self._update_evidence(waveform)
        self._update_legend()
        self._update_cursor_labels()
        self._update_stats(waveform)
        self.signal_canvas.set_signals(self._build_signals())
        self._apply_narrow_columns()

    def _apply_state_view(self) -> None:
        definitions = STATE_DEFINITIONS.get(self._state)
        if definitions is None:
            self.state_view.hide()
            self.tabs.show()
            self.link_bar.show()
            return
        text, action_text, title = definitions
        code = ERROR_CODE.get(self._state, "")
        detail = f"[{code}] {text}" if code else text
        self.state_view.set_state(self._state, title, detail, primary_text=action_text, primary=self._retry)
        self.state_view.show()
        self.tabs.hide()
        self.link_bar.show()

    def _retry(self) -> None:
        if self._state == "empty":
            window = self.window()
            if hasattr(window, "_select_module_by_key"):
                window._select_module_by_key("serial_studio")
            return
        if self._state in {"error", "fault"}:
            self._gaps.clear()
            self._gaps_enabled = {CAPTURE_GAP: True, BUFFER_OVERFLOW: True}
            self.set_state("normal")
            return
        self.set_state("normal")

    def _update_header(self, waveform) -> None:
        chip_state = "fault" if self._state == "error" else self._state
        state_text = {
            "normal": "实时" if waveform.window.live else "已暂停",
            "empty": "待建立",
            "loading": "聚合中",
            "waiting": "等待首帧",
            "error": "采集不连续",
            "fault": "缓冲溢出",
        }.get(self._state, "")
        self.header.set_state(chip_state if chip_state != "normal" else "normal", state_text)
        self.header.state_chip.setToolTip(self.proposal_note)
        total = waveform.total_input
        self.link_bar.set_link(
            "normal" if self._state == "normal" else self._state,
            "共享证据" if self._state == "normal" else {
                "empty": "尚未建立证据 · 0 条",
                "loading": "正在聚合证据…",
                "waiting": "等待首帧",
                "error": "采集缺口",
                "fault": "缓冲溢出",
            }.get(self._state, "共享证据"),
            endpoint=f"{total:,} 事件",
            params=f"{waveform.window.span:g}s 窗口",
            metrics=f"来源 {SOURCE_TEXT.get(self._source, '—')}",
        )
        self.live_button.setChecked(waveform.window.live)
        self.pause_action.setText("恢复" if waveform.window.live else "暂停")
        self.cursor_label.setText(f"游标 {_format_time(waveform.window.cursor)}")
        note = (
            f"当前来源：{SOURCE_TEXT.get(self._source, '—')}；"
            "降采样只改变绘制密度，不补点、不改写原始字节。"
        )
        self.note_label.setText(note)
        if self._state in {"error", "fault"}:
            code = ERROR_CODE.get(self._state, "")
            self.note_label.setText(f"[{code}] " + STATE_DEFINITIONS[self._state][0])

    def _update_rail(self, waveform) -> None:
        self.context_widget.set_window(waveform.window.span)
        gap_count = len(self._gaps)
        error_code = ERROR_CODE.get(self._state, "")
        self.context_widget.set_state(self._state, error_code, gap_count, self._source)
        selected = self._selected_event()
        delta = None
        if selected is not None and waveform.events:
            delta = abs(selected.t_monotonic - waveform.window.cursor)
        self.context_widget.set_cursor(
            waveform.window.cursor if self._state != "empty" else None,
            selected,
            delta,
        )
        if selected is not None:
            frame_text = self._frame_text(selected)
            if frame_text is None:
                self.context_widget.show_expired(selected)
            else:
                self.context_widget.show_detail(selected, frame_text)
        else:
            self.context_widget.detail.set_detail(
                title="选中事件",
                badge="",
                raw="",
                pairs={"状态": "当前窗口没有可选中事件"},
            )
        self.detail_note.setText(
            "波形、事件表与报文台共用同一份证据：点击标记或事件行，帧摘要会同步到右栏。"
        )
        self._apply_compact_stack()

    def _update_evidence(self, waveform) -> None:
        sampling = f"1:{waveform.sample_ratio}" if waveform.downsampled else ""
        self.evidence.set_evidence(
            total=waveform.total_input,
            rendered=len(waveform.events),
            sampling=sampling,
            retention="证据保留 24h / 500MB",
            errors=1 if self._state in {"error", "fault"} else 0,
            note=f"来源 {SOURCE_TEXT.get(self._source, '—')} · 原始字节不改写",
        )

    def _update_legend(self) -> None:
        for lane in DEFAULT_LANES:
            visible = self._lanes.get(lane.id, True)
            label = self._legend_labels.get(lane.id)
            if label is not None:
                label.setText(("■ " if visible else "□ ") + lane.label)
                label.setProperty("visible", visible)
                label.style().unpolish(label)
                label.style().polish(label)

    def _update_stats(self, waveform) -> None:
        self.total_label.setText(f"事件 {len(waveform.events):,}")
        error_count = sum(1 for event in waveform.events if event.severity in {"err", "warn"})
        self.error_count_label.setText(f"错误 {error_count}")
        if waveform.events:
            first = waveform.events[0].t_monotonic
            last = waveform.events[-1].t_monotonic
            self.coverage_label.setText(f"覆盖 {_format_duration(max(0.0, last - first))}")
        else:
            self.coverage_label.setText("覆盖 —")

    def _apply_narrow_columns(self) -> None:
        narrow = self.width() < NARROW_HIDE_SESSION_BELOW
        columns = list(EVENT_TABLE_COLUMNS)
        if narrow:
            columns = [column for column in columns if column["key"] != "session"]
        self.event_table.set_columns(columns)
        self.event_table.set_rows(self._waveform_rows, empty_title="当前窗口没有事件")
        self._narrow_columns = narrow

    # ------------------------------------------------------------- selection
    def _selected_event(self) -> WaveEvent | None:
        if self._selected_event_id is None:
            return None
        for event in self._current_events():
            if event.event_id == self._selected_event_id:
                return event
        return None

    def _current_events(self) -> list[WaveEvent]:
        return [self._entry_to_event(entry) for entry in self._source_entries()]

    def _frame_text(self, wave_event: WaveEvent) -> str | None:
        """Resolve the frame from the packet inspector; None means expired."""
        if not wave_event.frame_ref:
            return None
        for candidate in self.inspector.all_entries():
            if candidate.entry_id == wave_event.frame_ref:
                return self.inspector.render_payload(candidate)
        return None

    def _row_for(self, wave_event: WaveEvent) -> dict:
        return {
            "event_id": wave_event.event_id,
            "time": _format_time(wave_event.t_monotonic),
            "lane": wave_event.lane,
            "kind": wave_event.kind,
            "severity": wave_event.severity,
            "session": wave_event.session_id or "—",
            "label": wave_event.label,
        }

    def _update_cursor_labels(self) -> None:
        window = self._window
        selected = self._selected_event()
        delta = None
        if selected is not None:
            delta = abs(selected.t_monotonic - window.cursor)
        if hasattr(self, "cursor_label"):
            self.cursor_label.setText(f"游标 {_format_time(window.cursor)}")
        self.context_widget.set_cursor(
            window.cursor if self._state != "empty" else None,
            selected,
            delta,
        )

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        if hasattr(self, "event_table"):
            self._apply_narrow_columns()
        self._apply_compact_stack()

    def _apply_compact_stack(self) -> None:
        """Keep the legend, note and evidence reachable at 1180-1280."""
        compact = self.width() < NARROW_HIDE_SESSION_BELOW
        canvas = getattr(self, "canvas", None)
        if canvas is not None:
            canvas.setMinimumHeight(140 if compact else 180)
        note = getattr(self, "detail_note", None)
        if note is not None:
            note.setVisible(not compact and bool(note.text()))
        prov = getattr(self, "note_label", None)
        if prov is not None:
            prov.setVisible(not compact)
        # at narrow widths the right rail already carries the lane toggles, so
        # the in-card legend row is redundant and costs vertical space
        legend_row = getattr(self, "legend_row_widget", None)
        if legend_row is not None:
            legend_row.setVisible(not compact)

    # ------------------------------------------------------------- test hooks
    def window_state(self) -> tuple[float, float, float]:
        return (self._window.start, self._window.end, self._window.cursor)

    def selected_event_id(self) -> str | None:
        return self._selected_event_id

    def lanes_state(self) -> dict[str, bool]:
        return dict(self._lanes)

    def state_name(self) -> str:
        return self._state

    def __del__(self) -> None:  # pragma: no cover - defensive
        unsubscribe = getattr(self, "_unsubscribe_inspector", None)
        if unsubscribe is not None:
            try:
                unsubscribe()
            except Exception:
                pass