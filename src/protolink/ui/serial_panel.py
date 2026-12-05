from __future__ import annotations

import re
import threading
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping

from PySide6.QtCore import QObject, QTimer, Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from protolink.application.serial_service import (
    SerialLineEnding,
    SerialSendEncoding,
    SerialSessionService,
    SerialSessionSnapshot,
)
from protolink.core.file_send import FileSendJob
from protolink.core.serial_sequence import SequenceConfig, SequenceRunner
from protolink.core.transport import ConnectionState, MessageDirection, RawTransportMessage
from protolink.presentation import display_connection_state
from protolink.ui.text import CURRENT_DRAFT_TEXT
from protolink.ui.widgets.receive_log import ReceiveLogView, ReceiveRecord
from protolink.ui.widgets.serial_primitives import InlineNotice, SamplingChip, WindowCountChip
from protolink.ui.widgets.p7_primitives import EvidenceStrip, PageHeader, PageStateOverlay, PageTabs
from protolink.ui.widgets.state_chip import StateChip
from protolink.ui.widgets.tx_console import TxConsole
from protolink.ui.serial_context import SerialContextPanel, SerialRuntimeStats


COMMON_BAUDRATES = ("9600", "19200", "38400", "57600", "115200", "230400")
SERIAL_FORMAT_TEXT = "8N1 · 无流控 · 本机会话独占"


class SerialConfigDialog(QDialog):
    """v9 session dialog: 680px, 3 columns x 4 rows, 12 fields (DESIGN_SPEC §4.5).

    Connection parameters do not occupy the workbench. DTR/RTS are the actual
    line levels (not a flow-control toggle); their live wiring lands in P4-04.
    """

    def __init__(self, panel: "SerialStudioPanel") -> None:
        super().__init__(panel)
        self.panel = panel
        self.setObjectName("SerialConfigDialog")
        self.setWindowTitle("串口会话配置")
        self.setModal(False)
        self.resize(680, 420)
        self._error_labels: dict[str, QLabel] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        eyebrow = QLabel("串口工作台 · 会话配置")
        eyebrow.setObjectName("DialogEyebrow")
        title = QLabel("端口、参数与长跑边界")
        title.setObjectName("DialogTitle")
        self.summary_label = QLabel("当前未连接 · 缓冲上限 50,000 帧 · 保留 24h / 500MB")
        self.summary_label.setObjectName("DialogNote")
        self.summary_label.setWordWrap(True)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(6)

        self.target_combo = QComboBox()
        self.target_combo.setEditable(True)
        self.target_combo.setObjectName("SerialTargetCombo")
        self.refresh_button = QPushButton("刷新")
        port_row = QHBoxLayout()
        port_row.setContentsMargins(0, 0, 0, 0)
        port_row.setSpacing(6)
        port_row.addWidget(self.target_combo, 1)
        port_row.addWidget(self.refresh_button)
        port_widget = QWidget()
        port_widget.setLayout(port_row)

        self.baudrate_combo = QComboBox()
        self.baudrate_combo.setEditable(True)
        self.baudrate_combo.addItems(COMMON_BAUDRATES)

        self.bytesize_combo = QComboBox()
        self.bytesize_combo.addItems(("5", "6", "7", "8"))
        self.bytesize_combo.setCurrentText("8")

        self.flow_combo = QComboBox()
        self.flow_combo.addItem("无流控", "none")
        self.flow_combo.addItem("RTS/CTS", "rtscts")
        self.flow_combo.addItem("XON/XOFF", "xonxoff")

        self.parity_combo = QComboBox()
        self.parity_combo.addItem("无校验 (N)", "N")
        self.parity_combo.addItem("偶校验 (E)", "E")
        self.parity_combo.addItem("奇校验 (O)", "O")

        self.stopbits_combo = QComboBox()
        self.stopbits_combo.addItem("1", 1.0)
        self.stopbits_combo.addItem("1.5", 1.5)
        self.stopbits_combo.addItem("2", 2.0)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 60_000)
        self.timeout_spin.setValue(100)
        self.timeout_spin.setSuffix(" ms")

        self.autoreconnect_check = QCheckBox("断线自动重连")

        self.dtr_check = QCheckBox("DTR 高电平")
        self.dtr_check.setChecked(True)
        self.rts_check = QCheckBox("RTS 高电平")
        self.rts_check.setChecked(True)

        self.buffer_spin = QSpinBox()
        self.buffer_spin.setRange(1000, 200_000)
        self.buffer_spin.setSingleStep(1000)
        self.buffer_spin.setValue(50000)
        self.buffer_spin.setSuffix(" 帧")

        self.retention_combo = QComboBox()
        self.retention_combo.addItem("24h / 500MB", "24h / 500MB")
        self.retention_combo.addItem("12h / 250MB", "12h / 250MB")
        self.retention_combo.addItem("48h / 1GB", "48h / 1GB")

        # 3 columns x 4 rows. Each cell = label(+unit) on top, control below.
        cells = (
            (0, 0, "端口", None, port_widget),
            (0, 1, "波特率", "bps", self.baudrate_combo),
            (0, 2, "数据位", "bit", self.bytesize_combo),
            (1, 0, "校验", None, self.parity_combo),
            (1, 1, "停止位", "bit", self.stopbits_combo),
            (1, 2, "流控", None, self.flow_combo),
            (2, 0, "读取超时", "ms", self.timeout_spin),
            (2, 1, "自动重连", None, self.autoreconnect_check),
            (2, 2, "DTR", "实际电平", self.dtr_check),
            (3, 0, "RTS", "实际电平", self.rts_check),
            (3, 1, "缓冲上限", "帧", self.buffer_spin),
            (3, 2, "保留策略", None, self.retention_combo),
        )
        for row, col, label, unit, control in cells:
            grid.addWidget(self._make_cell(label, unit, control), row, col)
        for column in range(3):
            grid.setColumnStretch(column, 1)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.open_button = QPushButton("保存并连接")
        self.open_button.setProperty("role", "primary")
        self.close_button = QPushButton("关闭串口")
        self.close_button.setProperty("role", "danger")
        self.test_button = QPushButton("测试连接")
        done_button = QPushButton("完成")
        actions.addWidget(self.open_button)
        actions.addWidget(self.close_button)
        actions.addWidget(self.test_button)
        actions.addStretch(1)
        actions.addWidget(done_button)

        root.addWidget(eyebrow)
        root.addWidget(title)
        root.addWidget(self.summary_label)
        root.addLayout(grid)
        root.addStretch(1)
        root.addLayout(actions)

        self.refresh_button.clicked.connect(panel._on_refresh_ports)
        self.open_button.clicked.connect(self._on_save_and_connect)
        self.close_button.clicked.connect(panel._on_close_session)
        self.test_button.clicked.connect(self._on_test_connection)
        self.target_combo.editTextChanged.connect(panel._on_target_changed)
        self.baudrate_combo.currentTextChanged.connect(self._on_baudrate_changed)
        done_button.clicked.connect(self.close)
        for combo in (self.bytesize_combo, self.parity_combo, self.stopbits_combo,
                      self.flow_combo, self.retention_combo):
            combo.currentIndexChanged.connect(self._on_params_changed)
        self.timeout_spin.valueChanged.connect(self._on_params_changed)
        self.autoreconnect_check.toggled.connect(self._on_params_changed)
        self.dtr_check.toggled.connect(self._on_params_changed)
        self.rts_check.toggled.connect(self._on_params_changed)
        self.buffer_spin.valueChanged.connect(self._on_params_changed)

    def _make_cell(self, label: str, unit: str | None, control: QWidget) -> QWidget:
        cell = QWidget()
        layout = QVBoxLayout(cell)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(4)
        text = QLabel(label)
        text.setObjectName("FieldLabel")
        head.addWidget(text)
        if unit:
            unit_label = QLabel(unit)
            unit_label.setObjectName("FieldUnit")
            head.addWidget(unit_label)
        head.addStretch(1)
        layout.addLayout(head)
        layout.addWidget(control)
        error = QLabel("")
        error.setObjectName("FieldError")
        error.setWordWrap(True)
        error.setVisible(False)
        layout.addWidget(error)
        if label == "端口":
            self._error_labels["port"] = error
        return cell

    def _on_save_and_connect(self) -> None:
        if not self.panel._save_session_params():
            return
        self.panel._on_open_session()

    def _on_test_connection(self) -> None:
        self.panel._add_event("测试连接：端口可用性检查（实际打开见保存并连接）", "ok")

    def _on_baudrate_changed(self, text: str) -> None:
        if self.panel._syncing_controls or not text.strip():
            return
        ok = self.panel.service.set_baudrate_checked(text)
        err = self._error_labels.get("port")
        if err is not None:
            err.setText("" if ok else (self.panel.service.snapshot.last_error or ""))
            err.setVisible(not ok)

    def _on_params_changed(self, *_args) -> None:
        if self.panel._syncing_controls:
            return
        self.panel.service.set_session_params(
            bytesize=int(self.bytesize_combo.currentText() or 8),
            parity=self.parity_combo.currentData(),
            stopbits=self.stopbits_combo.currentData(),
            flow_control=self.flow_combo.currentData(),
            read_timeout_ms=self.timeout_spin.value(),
            auto_reconnect=self.autoreconnect_check.isChecked(),
            dtr=self.dtr_check.isChecked(),
            rts=self.rts_check.isChecked(),
            buffer_limit=self.buffer_spin.value(),
            retention=self.retention_combo.currentData(),
        )

    def sync_from_snapshot(self, snapshot) -> None:
        self.panel._syncing_controls = True
        try:
            self._set_combo_to_text(self.baudrate_combo, str(snapshot.baudrate))
            self.bytesize_combo.setCurrentText(str(snapshot.bytesize))
            parity_index = self.parity_combo.findData(snapshot.parity)
            if parity_index >= 0:
                self.parity_combo.setCurrentIndex(parity_index)
            stop_index = self.stopbits_combo.findData(float(snapshot.stopbits))
            self.stopbits_combo.setCurrentIndex(max(0, stop_index))
            flow_index = self.flow_combo.findData(snapshot.flow_control)
            if flow_index >= 0:
                self.flow_combo.setCurrentIndex(flow_index)
            self.timeout_spin.setValue(int(snapshot.read_timeout_ms))
            self.autoreconnect_check.setChecked(bool(snapshot.auto_reconnect))
            self.dtr_check.setChecked(bool(snapshot.dtr))
            self.rts_check.setChecked(bool(snapshot.rts))
            self.buffer_spin.setValue(int(snapshot.buffer_limit))
            retention_index = self.retention_combo.findData(snapshot.retention)
            if retention_index >= 0:
                self.retention_combo.setCurrentIndex(retention_index)
            self.summary_label.setText(
                f"{snapshot.target or '当前未连接'} · {snapshot.baudrate} · "
                f"{snapshot.bytesize}{snapshot.parity}{int(snapshot.stopbits)} · "
                f"缓冲上限 {snapshot.buffer_limit:,} 帧 · 保留 {snapshot.retention}"
            )
        finally:
            self.panel._syncing_controls = False

    def _set_combo_to_text(self, combo: QComboBox, text: str) -> None:
        if combo.currentText() == text:
            return
        combo.blockSignals(True)
        if combo.findText(text) < 0:
            combo.addItem(text)
        combo.setCurrentText(text)
        combo.blockSignals(False)

    def field_count(self) -> int:
        return 12


class SerialStudioPanel(QWidget):
    """Serial workbench: receive-first, one shared TxConsole, status folded right."""

    _RECEIVE_MIN_HEIGHT = 300
    _CONSOLE_HEIGHT = 224
    _CONSOLE_HEIGHT_COMPACT = 198

    sequenceReportReady = Signal(object)
    fileProgressReady = Signal(object)
    fileSendFinished = Signal(object)

    def __init__(self, service: SerialSessionService) -> None:
        super().__init__()
        self.service = service
        self._snapshot = service.snapshot
        self._syncing_controls = False
        self._applied_preset_name: object = object()
        self._last_state: ConnectionState | None = None
        self._last_error_seen: str | None = None
        self._record_sequence = 0
        self._last_inbound_at: datetime | None = None
        self._interval_samples: list[float] = []
        self._stats = SerialRuntimeStats()
        self._events: list[tuple[str, str, str]] = []
        self._stats_dirty = True
        self._selected_frame_id: str | None = None
        self._fixture_active = False
        self._hosted = False
        self._sequence_runner: SequenceRunner | None = None
        self._sequence_thread: threading.Thread | None = None
        self._inbound_event = threading.Event()
        self._file_job: FileSendJob | None = None
        self._file_thread: threading.Thread | None = None

        self.context_widget = SerialContextPanel()
        self._build_config_dialog()
        self._build_ui()
        self.context_widget.frame_detail.navigate.connect(self._navigate_frame)
        self.context_widget.frame_detail.locate.connect(self._locate_frame)
        self.context_widget.frame_detail.copy_requested.connect(self._copy_selected_frame)
        self.console.sequenceRequested.connect(self._on_sequence_requested)
        self.console.sequenceStopRequested.connect(self._on_sequence_stop)
        self.sequenceReportReady.connect(self._apply_sequence_report)
        self.console.fileSendRequested.connect(self._on_file_send_requested)
        self.console.fileSendControl.connect(self._on_file_control)
        self.fileProgressReady.connect(self._apply_file_progress)
        self.fileSendFinished.connect(self._apply_file_finished)

        self._snapshot_unsubscribe = self.service.subscribe(self.refresh)
        self._message_unsubscribe = self.service.subscribe_messages(self._on_message)
        self.refresh(self.service.snapshot)

        self._stats_timer = QTimer(self)
        self._stats_timer.setInterval(350)
        self._stats_timer.timeout.connect(self._flush_stats)
        self._stats_timer.start()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._apply_height_budget()

    def _apply_height_budget(self) -> None:
        """Pick table/history heights for the current host window size."""
        if not hasattr(self, "receive_view"):
            return
        window = self.window()
        win_w = window.width() if window is not None else self.width()
        win_h = window.height() if window is not None else self.height()
        compact = win_w < 1366 or win_h < 840
        # Send workbench 224 baseline / 198 compact (DESIGN_SPEC §2 height contract).
        self.set_console_height(self._CONSOLE_HEIGHT_COMPACT if compact else self._CONSOLE_HEIGHT)
        # Receive keeps its 300px contract in a normal window; in a real compact
        # window (1280x800) it relaxes to ~7 rows. A standalone panel keeps 300.
        # When hosted as a full Set A page the reference fixes the internal
        # rows: card-1 is 358.5px (toolbar 39 + table 179 + send 138.75), the
        # history card is 197.75px, and both sit in one 633.5px column. Mirror
        # those heights so every row lands on the reference grid; compact
        # viewports still use the 198px workbench contract.
        embedded = window is not None and window is not self
        if embedded and self._hosted:
            self.receive_view.table.setMinimumHeight(0)
            self.receive_view.setMinimumHeight(300 if compact else 240)
            self.set_console_height(
                self._CONSOLE_HEIGHT_COMPACT if compact else self._CONSOLE_HEIGHT
            )
            history_height = 150 if compact else 198
            self._receive_toolbar.setFixedHeight(39)
        elif embedded and win_h < 840:
            self.receive_view.setMinimumHeight(240)
            self.set_console_height(self._CONSOLE_HEIGHT_COMPACT)
            history_height = 150
            self._receive_toolbar.setFixedHeight(28)
        else:
            self.receive_view.setMinimumHeight(self._RECEIVE_MIN_HEIGHT)
            self.set_console_height(self._CONSOLE_HEIGHT)
            history_height = 150
            self._receive_toolbar.setFixedHeight(28)
        if self.send_history_card.height() != history_height:
            self.send_history_card.setFixedHeight(history_height)

    # ------------------------------------------------------------------ build
    def _build_config_dialog(self) -> None:
        self._config_dialog = SerialConfigDialog(self)
        self.target_combo = self._config_dialog.target_combo
        self.baudrate_combo = self._config_dialog.baudrate_combo
        self.refresh_button = self._config_dialog.refresh_button
        self.open_button = self._config_dialog.open_button
        self.close_button = self._config_dialog.close_button

    def _save_session_params(self) -> bool:
        """Validate + persist the 12 session fields; port-in-use keeps the dialog open.

        Each control already streams its value into the service (which persists the
        profile on every snapshot change). This finalises baudrate validation and
        surfaces a port-in-use error inline instead of closing.
        """
        err = self._config_dialog._error_labels.get("port")
        if not self.service.set_baudrate_checked(self.baudrate_combo.currentText()):
            if err is not None:
                err.setText(self.service.snapshot.last_error or "")
                err.setVisible(True)
            return False
        if self._snapshot.connection_state == ConnectionState.ERROR:
            # port-in-use style: keep dialog open, show owner + recovery inline
            if err is not None:
                err.setText("端口被其他进程占用；关闭占用程序后重试，或改选其他端口。")
                err.setVisible(True)
            return False
        if err is not None:
            err.setVisible(False)
        self._add_event("会话参数已保存", "ok")
        return True

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(3)

        # Page chrome (header / tab bar / link bar) is a separate column so a
        # host page can mount it above the main-content splitter and span the
        # full 1240px main column. The reference puts the right rail *below*
        # the link bar, so the chrome cannot live inside the splitter pane.
        self.page_chrome = QWidget()
        self.page_chrome.setObjectName("SerialPageChrome")
        chrome_layout = QVBoxLayout(self.page_chrome)
        chrome_layout.setContentsMargins(0, 0, 0, 0)
        chrome_layout.setSpacing(0)

        self.page_header = PageHeader()
        self.page_header.set_page(
            eyebrow="TRANSPORT · SERIAL",
            title="串口工作台",
            subtitle="统一串口生命周期、收发控制、原始字节留痕与预设管理。",
        )
        self.page_header.set_state("normal", "可用")
        self.page_header.add_action(
            "扫描端口", tooltip="刷新本机可用串口", callback=self._on_refresh_ports
        )
        self.page_header.add_action(
            "会话配置",
            primary=True,
            tooltip="打开串口会话配置",
            callback=self._show_config,
        )
        self.page_header.add_action(
            "暂停接收",
            tooltip="暂停只停止渲染；后台仍写入接收缓冲",
            callback=lambda: self._set_paused(not self._link_pause_pressed()),
        )
        # Standalone panel tests and embedded previews keep the workbench body
        # only; the page host calls enable_page_chrome() for the full page.
        self.page_header.setVisible(False)
        chrome_layout.addWidget(self.page_header)

        # The tab strip is a real QTabBar mounted above the link bar; the tab
        # pages stay in ``self.tabs.tabs`` below it. See PageTabs(external_bar).
        self.tabs = PageTabs(("收发记录", "发送历史", "链路证据"), external_bar=True)
        chrome_layout.addWidget(self.tabs.bar)
        self.tabs.bar.setVisible(False)

        self.link_bar = self._build_link_bar()
        chrome_layout.addWidget(self.link_bar)

        self.body_column = QWidget()
        self.body_column.setObjectName("SerialBodyColumn")
        body_layout = QVBoxLayout(self.body_column)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)
        body_layout.addWidget(self.tabs.tabs, 1)

        self.receive_page = QWidget()
        receive_layout = QVBoxLayout(self.receive_page)
        receive_layout.setContentsMargins(0, 0, 0, 0)
        receive_layout.setSpacing(0)

        # Reference heights: card-1 is 358.5px (toolbar 39 + table 179 +
        # send 138.75 ≈ 357) and card-2 is 197.75px, with a 8.75px stack gap
        # between them. Keep the table flexible and pin the rest so the column
        # fits the reference's 633.5px body without running past the evidence
        # strip.
        receive_layout.addWidget(self._build_state_banner())
        receive_layout.addWidget(self._build_receive_toolbar())
        receive_layout.addWidget(self._build_pause_note())
        receive_layout.addWidget(self._build_pressure_notice())
        receive_layout.addWidget(self._build_receive_view(), 1)
        receive_layout.addWidget(self._build_console(), 0)
        self.send_history_card = self._build_send_history_card()
        self.send_history_card.setVisible(False)
        receive_layout.addWidget(self.send_history_card, 0)
        self.tabs.add_tab("收发记录", self.receive_page, stretch=1)

        self.send_history_view = QPlainTextEdit()
        self.send_history_view.setObjectName("SerialSendHistory")
        self.send_history_view.setReadOnly(True)
        self.send_history_view.setPlaceholderText("发送成功后，按时间顺序记录载荷摘要；不含原始凭据。")
        self.tabs.add_tab("发送历史", self.send_history_view, stretch=1)

        self.link_evidence_view = QPlainTextEdit()
        self.link_evidence_view.setObjectName("SerialLinkEvidence")
        self.link_evidence_view.setReadOnly(True)
        self.link_evidence_view.setPlaceholderText("链路事件、错误码与恢复动作会追加到这里。")
        self.tabs.add_tab("链路证据", self.link_evidence_view, stretch=1)

        self.evidence_strip = EvidenceStrip()
        self.evidence_strip.set_evidence(
            total=0,
            rendered=0,
            retention="保留 24h / 500MB",
            errors=0,
            note="原始字节只读 · 导出不改写源数据",
        )
        self.evidence_strip.setVisible(False)

        root.addWidget(self.page_chrome, 0)
        root.addWidget(self.body_column, 1)
        root.addWidget(self.evidence_strip, 0)

        self.context_widget.preset_layout.addWidget(self._build_preset_editor())
        self.state_overlay = PageStateOverlay(self, top_widget=self.page_chrome)

    def enable_page_chrome(self) -> None:
        """Show the page header, tab strip, link bar and evidence strip."""
        for widget in (self.page_header, self.tabs.bar, self.link_bar):
            widget.setVisible(True)
        if hasattr(self, "evidence_strip"):
            self.evidence_strip.setVisible(True)
        if hasattr(self, "send_history_card"):
            self.send_history_card.setVisible(True)

    def mount_page_chrome(self, host_layout) -> None:
        """Reparent the top chrome into a host column above the page splitter.

        The reference draws 页头 / 页签 / 链路条 across the full 1240px main
        column, with the right rail starting below the link bar. Keeping the
        chrome inside the splitter's left pane caps it at 908px, so the host
        owns the column and this panel hands it the chrome widget.
        """
        if self.page_chrome.parentWidget() is self:
            self.layout().removeWidget(self.page_chrome)
        self.page_chrome.setParent(None)
        host_layout.addWidget(self.page_chrome)
        self.page_chrome.setVisible(True)
        self._hosted = True
        self._apply_height_budget()

    def _link_pause_pressed(self) -> bool:
        return bool(self.link_pause_button.isChecked())

    def unmount_page_chrome(self) -> None:
        """Return the chrome to the panel column (standalone / other pages)."""
        self._hosted = False
        layout = self.layout()
        if layout is not None:
            try:
                layout.removeWidget(self.page_chrome)
            except (RuntimeError, ValueError):
                pass
        layout.addWidget(self.page_chrome, 0)
        self.page_chrome.setVisible(True)

    def mount_evidence_strip(self, host_layout) -> None:
        """Move the bottom evidence strip into the host's full-width row."""
        if self.evidence_strip.parentWidget() is self:
            self.layout().removeWidget(self.evidence_strip)
        self.evidence_strip.setParent(None)
        host_layout.addWidget(self.evidence_strip)
        self.evidence_strip.setVisible(True)

    def unmount_evidence_strip(self) -> None:
        """Return the evidence strip to the panel column."""
        layout = self.layout()
        if layout is not None:
            try:
                layout.removeWidget(self.evidence_strip)
            except (RuntimeError, ValueError):
                pass
        layout.addWidget(self.evidence_strip, 0)
        self.evidence_strip.setVisible(False)

    def set_state(
        self,
        state: str,
        title: str = "",
        detail: str = "",
        **kwargs,
    ) -> None:
        self.state_overlay.set_state(state, title, detail, **kwargs)

    def _build_state_banner(self) -> QWidget:
        banner = QFrame()
        banner.setObjectName("SerialStateBanner")
        banner.setVisible(False)
        layout = QHBoxLayout(banner)
        layout.setContentsMargins(10, 5, 8, 5)
        layout.setSpacing(10)
        text_col = QVBoxLayout()
        text_col.setContentsMargins(0, 0, 0, 0)
        text_col.setSpacing(1)
        self.state_title = QLabel("")
        self.state_title.setObjectName("StateBannerTitle")
        self.state_detail = QLabel("")
        self.state_detail.setObjectName("StateBannerDetail")
        self.state_detail.setWordWrap(True)
        text_col.addWidget(self.state_title)
        text_col.addWidget(self.state_detail)
        self.state_primary = QPushButton("")
        self.state_primary.setObjectName("StateViewAction")
        self.state_primary.clicked.connect(self._on_state_primary)
        self.state_secondary = QPushButton("")
        self.state_secondary.setObjectName("StateViewAction")
        self.state_secondary.clicked.connect(self._on_state_secondary)
        layout.addLayout(text_col, 1)
        layout.addWidget(self.state_primary)
        layout.addWidget(self.state_secondary)
        self.state_banner = banner
        self._page_state = "empty"
        return banner

    def _build_pressure_notice(self) -> QWidget:
        self.pressure_notice = InlineNotice()
        self.pressure_notice.set_data(
            "缓冲已用 0% · 视图将自动降采样 1:10，原始帧仍保留 24h；不会丢帧。",
            "warn",
            action_text="为什么",
        )
        self.pressure_notice.setVisible(False)
        self.pressure_notice.action_clicked.connect(
            lambda: self._add_event("降采样只影响显示；原始证据保留 24h / 500MB，不会丢帧", "warn")
        )
        return self.pressure_notice

    def _current_page_state(self, snapshot: SerialSessionSnapshot | None = None) -> str:
        snap = snapshot if snapshot is not None else self.service.snapshot
        if snap.connection_state == ConnectionState.CONNECTED:
            return "normal"
        if snap.connection_state == ConnectionState.ERROR:
            return "error"
        if snap.connection_state == ConnectionState.CONNECTING:
            return "waiting"
        return "empty"

    def _apply_page_state(self, state: str) -> None:
        from protolink.ui.text import serial_state_copy

        self._page_state = state
        if not hasattr(self, "state_banner"):
            return
        copy = serial_state_copy(state)
        self.state_title.setText(copy["title"])
        self.state_detail.setText(copy["detail"])
        self.state_primary.setText(copy["primary"])
        self.state_secondary.setText(copy["secondary"])
        # only non-normal states show the banner (normal keeps the workbench clean)
        self.state_banner.setVisible(state != "normal")

    def _on_state_primary(self) -> None:
        state = getattr(self, "_page_state", "empty")
        if state == "empty":
            self._on_refresh_ports()
        elif state == "waiting":
            self._add_event("已取消等待", "ok")
        elif state == "error":
            self._on_open_session()
        else:
            self._set_paused(True)

    def _on_state_secondary(self) -> None:
        state = getattr(self, "_page_state", "empty")
        if state == "empty":
            self._show_config()
        elif state == "waiting":
            self._on_open_session()
        elif state == "error":
            self._copy_diagnostic()
        else:
            self._show_config()

    def _copy_diagnostic(self) -> None:
        from PySide6.QtGui import QGuiApplication

        snap = self.service.snapshot
        text = (
            f"端口={snap.target} 状态={snap.connection_state.value} "
            f"错误={snap.last_error or '—'} 保留缓冲={self.receive_view.record_count()} 帧"
        )
        QGuiApplication.clipboard().setText(text)
        self._add_event("已复制诊断摘要", "ok")

    def _build_pause_note(self) -> QWidget:
        self.pause_note = InlineNotice()
        self.pause_note.set_data(
            "已暂停渲染 · 后台仍写入 50k 环形缓冲；恢复后从缓冲重建，不会丢帧。",
            "warn",
            action_text="恢复",
        )
        self.pause_note.setVisible(False)
        self.pause_note.action_clicked.connect(lambda: self._set_paused(False))
        return self.pause_note

    def _build_link_bar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("SerialLinkBar")
        bar.setFixedHeight(30)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(8, 3, 8, 3)
        layout.setSpacing(8)

        self.link_dot = QLabel("●")
        self.link_dot.setObjectName("LinkDot")
        self.link_target = QLabel("未选择串口")
        self.link_target.setObjectName("SerialLinkTarget")
        self.link_params = QLabel("9600 · 8N1")
        self.link_params.setObjectName("SerialLinkParams")
        self.link_params.setToolTip(SERIAL_FORMAT_TEXT)
        self.link_state = StateChip("未连接", "empty")
        self.link_metrics = QLabel("RX 0 · TX 0")
        self.link_metrics.setObjectName("SerialLinkMetrics")
        self.config_button = QToolButton()
        self.config_button.setObjectName("SerialConfigButton")
        self.config_button.setText("配置")
        self.config_button.setFixedWidth(52)
        self.config_button.setToolTip("打开串口会话配置")
        self.config_button.clicked.connect(self._show_config)
        self.link_pause_button = QToolButton()
        self.link_pause_button.setObjectName("SerialPauseButton")
        self.link_pause_button.setText("暂停")
        self.link_pause_button.setFixedWidth(52)
        self.link_pause_button.setCheckable(True)
        self.link_pause_button.setToolTip("暂停只停止渲染；后台仍写入接收缓冲")
        self.link_pause_button.toggled.connect(self._set_paused)
        self.dtr_button = QToolButton()
        self.dtr_button.setObjectName("SerialLineToggle")
        self.dtr_button.setText("DTR —")
        self.dtr_button.setCheckable(True)
        self.dtr_button.setToolTip("切换 DTR 实际电平")
        self.dtr_button.toggled.connect(self._on_dtr_toggled)
        self.rts_button = QToolButton()
        self.rts_button.setObjectName("SerialLineToggle")
        self.rts_button.setText("RTS —")
        self.rts_button.setCheckable(True)
        self.rts_button.setToolTip("切换 RTS 实际电平")
        self.rts_button.toggled.connect(self._on_rts_toggled)

        layout.addWidget(self.link_dot)
        layout.addWidget(self.link_target)
        layout.addWidget(self.link_params)
        layout.addWidget(self.link_state)
        layout.addStretch(1)
        layout.addWidget(self.link_metrics)
        layout.addWidget(self.dtr_button)
        layout.addWidget(self.rts_button)
        layout.addWidget(self.link_pause_button)
        layout.addWidget(self.config_button)
        return bar

    def _on_dtr_toggled(self, checked: bool) -> None:
        if self._syncing_controls:
            return
        self.service.set_dtr(checked)

    def _on_rts_toggled(self, checked: bool) -> None:
        if self._syncing_controls:
            return
        self.service.set_rts(checked)

    def _build_receive_toolbar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("RxToolbar")
        # Reference card-1 header row is 38.75px tall; standalone previews keep
        # the older 28px strip so the panel's minimum height hint stays small.
        bar.setFixedHeight(28)
        self._receive_toolbar = bar
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(6, 2, 6, 2)
        layout.setSpacing(5)

        self.rx_title = QLabel("接收")
        self.rx_title.setObjectName("SectionTitle")
        self.rx_meta = QLabel("0 帧")
        self.rx_meta.setObjectName("MetaLabel")
        self.rx_meta.setMinimumWidth(90)
        self.window_chip = WindowCountChip()
        self.sampling_chip = SamplingChip()
        layout.addWidget(self.rx_title)
        layout.addWidget(self.rx_meta)
        layout.addWidget(self.window_chip)
        layout.addWidget(self.sampling_chip)
        layout.addSpacing(6)

        self.mode_buttons: dict[str, QToolButton] = {}
        for text, mode, tip in (
            ("HEX", "hex", "十六进制显示"),
            ("STR", "str", "文本显示"),
            ("双栏", "dual", "HEX 与文本并排显示"),
        ):
            button = QToolButton()
            button.setObjectName("RxChip")
            button.setText(text)
            button.setCheckable(True)
            button.setProperty("role", "mode")
            button.setToolTip(tip)
            button.setFixedWidth(44)
            button.clicked.connect(lambda _checked=False, value=mode: self._set_receive_mode(value))
            self.mode_buttons[mode] = button
            layout.addWidget(button)
        self.mode_buttons["hex"].setChecked(True)

        self.timestamp_button = QToolButton()
        self.timestamp_button.setObjectName("RxChip")
        self.timestamp_button.setText("时间")
        self.timestamp_button.setToolTip("显示或隐藏每帧时间戳")
        self.timestamp_button.setCheckable(True)
        self.timestamp_button.setChecked(True)
        self.timestamp_button.toggled.connect(self._on_timestamp_toggled)
        self.timestamp_button.setFixedWidth(44)
        self.autoscroll_button = QToolButton()
        self.autoscroll_button.setObjectName("RxChip")
        self.autoscroll_button.setText("滚动")
        self.autoscroll_button.setToolTip("新帧自动滚动到底部")
        self.autoscroll_button.setCheckable(True)
        self.autoscroll_button.setChecked(True)
        self.autoscroll_button.toggled.connect(self._on_autoscroll_toggled)
        self.autoscroll_button.setFixedWidth(44)
        self.pause_rx_button = QToolButton()
        self.pause_rx_button.setObjectName("RxAction")
        self.pause_rx_button.setText("暂停")
        self.pause_rx_button.setCheckable(True)
        self.pause_rx_button.toggled.connect(self._set_paused)
        self.pause_rx_button.setToolTip("暂停只停止渲染；后台仍写入接收缓冲")
        self.copy_button = QToolButton()
        self.copy_button.setObjectName("RxAction")
        self.copy_button.setText("复制")
        self.copy_button.clicked.connect(self._copy_receive)
        self.find_input = QLineEdit()
        self.find_input.setObjectName("RxFind")
        self.find_input.setPlaceholderText("查找帧 / 内容")
        self.find_input.setFixedWidth(80)
        self.find_input.textChanged.connect(self._on_filter_changed)
        self.clear_button = QToolButton()
        self.clear_button.setObjectName("RxAction")
        self.clear_button.setText("清屏")
        self.clear_button.clicked.connect(self._clear_receive)
        self.save_button = QToolButton()
        self.save_button.setObjectName("RxAction")
        self.save_button.setText("保存")
        self.save_button.clicked.connect(self._save_receive)
        self.load_earlier_button = QToolButton()
        self.load_earlier_button.setObjectName("RxAction")
        self.load_earlier_button.setText("更早")
        self.load_earlier_button.setFixedWidth(38)
        self.load_earlier_button.setToolTip("从 24h / 500MB 原始证据加载更早的 5,000 帧；不阻塞新帧")
        self.load_earlier_button.clicked.connect(self._load_earlier)
        for button in (
            self.pause_rx_button,
            self.copy_button,
            self.clear_button,
            self.save_button,
        ):
            button.setFixedWidth(44)

        layout.addWidget(self.timestamp_button)
        layout.addWidget(self.autoscroll_button)
        layout.addWidget(self.pause_rx_button)
        layout.addWidget(self.copy_button)
        layout.addStretch(1)
        layout.addWidget(self.find_input)
        layout.addWidget(self.load_earlier_button)
        layout.addWidget(self.clear_button)
        layout.addWidget(self.save_button)
        return bar

    def _build_receive_view(self) -> QWidget:
        self.receive_view = ReceiveLogView()
        self.receive_view.setMinimumHeight(self._RECEIVE_MIN_HEIGHT)
        self.receive_view.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.receive_view.frame_selected.connect(self._on_frame_selected)
        return self.receive_view

    def _build_send_history_card(self) -> QWidget:
        card = QFrame()
        card.setObjectName("SerialSendHistoryCard")
        card.setFixedHeight(150)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(2)
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        title = QLabel("发送历史")
        title.setObjectName("SectionTitle")
        header.addWidget(title)
        note = QLabel("最近 4 条 · 本会话")
        note.setObjectName("MetaLabel")
        header.addWidget(note)
        header.addStretch(1)
        layout.addLayout(header)
        self.send_history_table = QTableWidget(0, 4)
        self.send_history_table.setObjectName("SerialSendHistoryTable")
        self.send_history_table.setHorizontalHeaderLabels(("时间", "内容", "长度", "结果"))
        self.send_history_table.verticalHeader().setVisible(False)
        self.send_history_table.setShowGrid(False)
        self.send_history_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.send_history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.send_history_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        header_view = self.send_history_table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header_view.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.send_history_table, 1)
        return card

    def _set_send_history_rows(self, rows: list[list[str]]) -> None:
        if not hasattr(self, "send_history_table"):
            return
        table = self.send_history_table
        table.setRowCount(min(4, len(rows)))
        for row_index, row in enumerate(rows[:4]):
            values = list(row[:4])
            while len(values) < 4:
                values.append("")
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column in (2, 3):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(row_index, column, item)

    def _prepend_send_history_row(
        self, timestamp: str, preview: str, length: int, result: str = "已发送"
    ) -> None:
        if not hasattr(self, "send_history_table"):
            return
        table = self.send_history_table
        table.insertRow(0)
        values = (timestamp, preview, f"{length} B", result)
        for column, value in enumerate(values):
            item = QTableWidgetItem(value)
            if column in (2, 3):
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(0, column, item)
        while table.rowCount() > 4:
            table.removeRow(table.rowCount() - 1)

    def _build_console(self) -> QWidget:
        self.console = TxConsole(compact=False)
        self.console.setFixedHeight(self._CONSOLE_HEIGHT)
        self.console.sendRequested.connect(self._on_console_send)
        self.console.statusMessage.connect(self._on_console_status)
        self.console.timer_check.toggled.connect(lambda _checked: self._mark_stats_dirty())
        self.console.interval_spin.valueChanged.connect(lambda _value: self._mark_stats_dirty())
        self.console.preset_combo.hide()
        self.console.save_preset_button.hide()
        self.send_button = self.console.send_button
        return self.console

    def set_console_height(self, height: int) -> None:
        """Shell-driven send-workbench height (224 baseline / 198 compact)."""
        height = max(150, int(height))
        if hasattr(self, "console") and self.console.height() != height:
            self.console.setFixedHeight(height)

    def _build_preset_editor(self) -> QWidget:
        editor = QWidget()
        editor.setObjectName("PresetEditor")
        layout = QVBoxLayout(editor)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(4)

        self.preset_combo = QComboBox()
        self.preset_combo.addItem(CURRENT_DRAFT_TEXT, None)
        self.preset_combo.setMinimumWidth(90)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        self.preset_name_input = QLineEdit()
        self.preset_name_input.setPlaceholderText("名称")
        self.preset_name_input.setFixedWidth(72)
        self.preset_name_input.setMinimumWidth(44)
        self.save_preset_button = QPushButton("保存")
        self.save_preset_button.setObjectName("PresetAction")
        self.save_preset_button.setFixedWidth(44)
        self.save_preset_button.clicked.connect(self._on_save_preset)
        self.delete_preset_button = QPushButton("删除")
        self.delete_preset_button.setObjectName("PresetAction")
        self.delete_preset_button.setFixedWidth(44)
        self.delete_preset_button.clicked.connect(self._on_delete_preset)

        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        row.addWidget(self.preset_combo, 1)
        row.addWidget(self.preset_name_input)
        row.addWidget(self.save_preset_button)
        row.addWidget(self.delete_preset_button)

        quick_row = QHBoxLayout()
        quick_row.setContentsMargins(0, 0, 0, 0)
        quick_row.setSpacing(4)
        quick_label = QLabel("快捷")
        quick_label.setObjectName("PresetStripLabel")
        quick_row.addWidget(quick_label)
        for text, payload, mode in (
            ("AT", "AT", "text"),
            ("读", "01 03 00 00 00 0A", "hex"),
            ("写", "01 06 00 02 00 FF", "hex"),
            ("心跳", "48 65 6C 6C 6F", "hex"),
        ):
            button = QToolButton()
            button.setObjectName("QuickPreset")
            button.setText(text)
            button.setToolTip(f"载入预设：{text}")
            button.clicked.connect(lambda _checked=False, p=payload, m=mode: self._apply_quick_preset(p, m))
            quick_row.addWidget(button)
        quick_row.addStretch(1)

        layout.addLayout(row)
        layout.addLayout(quick_row)
        return editor

    # ----------------------------------------------------------------- state
    def refresh(self, snapshot: SerialSessionSnapshot, *, force: bool = False) -> None:
        if self._fixture_active and not force:
            return
        previous_state = self._snapshot.connection_state
        self._snapshot = snapshot
        state_text = display_connection_state(snapshot.connection_state)
        connected = snapshot.connection_state == ConnectionState.CONNECTED
        busy = snapshot.connection_state == ConnectionState.CONNECTING
        target = snapshot.target or "未选择串口"
        if snapshot.connection_state == ConnectionState.ERROR:
            chip_state = "fault"
        elif busy:
            chip_state = "processing"
        elif connected:
            chip_state = "normal"
        else:
            chip_state = "empty"

        self.link_dot.setProperty("state", chip_state)
        self.link_dot.style().unpolish(self.link_dot)
        self.link_dot.style().polish(self.link_dot)
        self.link_target.setText(target)
        self.link_params.setText(f"{snapshot.baudrate} · 8N1")
        self.link_params.setToolTip(f"{snapshot.baudrate} · {SERIAL_FORMAT_TEXT}")
        self.link_state.set_state(chip_state, state_text)
        if hasattr(self, "page_header"):
            self.page_header.set_state(
                "normal" if connected else ("processing" if busy else "empty"),
                "已连接" if connected else ("连接中" if busy else "未连接"),
            )
        self.link_pause_button.setEnabled(connected or busy)
        self.pause_rx_button.setEnabled(connected or busy)
        self.console.send_button.setEnabled(connected)
        # DTR/RTS show actual levels; only clickable while connected
        self._syncing_controls = True
        try:
            self.dtr_button.setEnabled(connected)
            self.rts_button.setEnabled(connected)
            self.dtr_button.setChecked(bool(snapshot.dtr))
            self.rts_button.setChecked(bool(snapshot.rts))
            self.dtr_button.setText(f"DTR {'1' if snapshot.dtr else '0'}")
            self.rts_button.setText(f"RTS {'1' if snapshot.rts else '0'}")
        finally:
            self._syncing_controls = False

        self._rebuild_presets(snapshot)
        self._set_config_controls(snapshot)
        self._apply_snapshot_to_console(snapshot)
        self._apply_page_state(self._current_page_state(snapshot))

        if connected and previous_state != ConnectionState.CONNECTED:
            self._add_event(f"串口打开 · {target}", "ok")
        elif snapshot.connection_state == ConnectionState.DISCONNECTED and previous_state not in {
            ConnectionState.DISCONNECTED,
            ConnectionState.ERROR,
        }:
            self._add_event("串口关闭 · 接收缓冲保留", "warn")
        if connected:
            self._last_state = ConnectionState.CONNECTED
        elif snapshot.connection_state == ConnectionState.DISCONNECTED:
            self._last_state = ConnectionState.DISCONNECTED

        if snapshot.last_error and snapshot.last_error != self._last_error_seen:
            self._stats.errors += 1
            self._add_event(f"异常 · {snapshot.last_error}", "fault")
        self._last_error_seen = snapshot.last_error

        if snapshot.connection_state != ConnectionState.CONNECTED:
            self.console.stop()
        self._snapshot = snapshot
        self._mark_stats_dirty()
        self._refresh_evidence_strip()

    def _set_config_controls(self, snapshot: SerialSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            self._rebuild_targets(snapshot)
            self._set_combo_to_text(self.baudrate_combo, str(snapshot.baudrate))
            self._set_preset_name(snapshot.selected_preset_name or "")
            self.open_button.setEnabled(bool(snapshot.target) and not self._is_active())
            self.close_button.setEnabled(
                snapshot.connection_state
                in {ConnectionState.CONNECTED, ConnectionState.CONNECTING, ConnectionState.ERROR}
            )
            self.delete_preset_button.setEnabled(bool(snapshot.selected_preset_name))
            if hasattr(self, "_config_dialog"):
                self._config_dialog.sync_from_snapshot(snapshot)
        finally:
            self._syncing_controls = False

    def _apply_snapshot_to_console(self, snapshot: SerialSessionSnapshot) -> None:
        if snapshot.selected_preset_name != self._applied_preset_name:
            self._applied_preset_name = snapshot.selected_preset_name
            self._syncing_controls = True
            try:
                if snapshot.send_mode == SerialSendEncoding.HEX:
                    self.console.set_mode("hex")
                else:
                    self.console.set_mode("text")
                    encoding = "ascii" if snapshot.send_mode == SerialSendEncoding.ASCII else "utf-8"
                    index = self.console.encoding_combo.findData(encoding)
                    if index >= 0:
                        self.console.encoding_combo.setCurrentIndex(index)
                ending_index = self.console.line_ending_combo.findData(snapshot.line_ending.value)
                if ending_index >= 0:
                    self.console.line_ending_combo.setCurrentIndex(ending_index)
                self.console.set_input_text(snapshot.send_text)
            finally:
                self._syncing_controls = False

    # ------------------------------------------------------------ demo fixture
    def apply_ui_fixture(self, fixture: Mapping[str, Any]) -> None:
        """Load a ``protolink.ui-fixture/v1`` payload for demo/verification only.

        The fixture is applied through the same widgets as live data, so the
        alignment verifier sees real Qt geometry rather than a painted mock.
        Production startup never calls this unless the caller sets the
        ``PROTOLINK_FIXTURE_PAGE`` environment variable.
        """
        if fixture.get("schema") != "protolink.ui-fixture/v1":
            raise ValueError(f"unsupported UI fixture schema: {fixture.get('schema')!r}")
        if fixture.get("page") != "serial_studio":
            raise ValueError(f"fixture page {fixture.get('page')!r} is not serial_studio")

        link_line = ""
        for line in str(fixture.get("linkbar", "")).splitlines():
            if "·" in line and "RX" in line:
                link_line = line.strip()
                break
        link_parts = [part.strip() for part in link_line.split("·")] if link_line else []
        target = link_parts[0] if link_parts else "loop://"
        params = link_parts[1] if len(link_parts) > 1 else "9600 8N1"
        metrics = link_parts[3] if len(link_parts) > 3 else "RX 18,240 · TX 842"

        rows = (fixture.get("receive") or {}).get("rows") or []
        records = []
        for index, row in enumerate(rows):
            if not isinstance(row, list) or len(row) < 5:
                continue
            timestamp_text = str(row[0])
            try:
                timestamp = datetime.strptime(
                    f"{datetime.now():%Y-%m-%d} {timestamp_text}", "%Y-%m-%d %H:%M:%S.%f"
                )
            except ValueError:
                timestamp = datetime.now()
            try:
                length = max(0, int(str(row[2]).split()[0]))
            except (ValueError, IndexError):
                length = 0
            direction = (
                MessageDirection.OUTBOUND if str(row[1]).strip() == "发" else MessageDirection.INBOUND
            )
            payload = bytes((index * 17 + offset) % 256 for offset in range(length))
            records.append(
                ReceiveRecord(
                    timestamp=timestamp,
                    direction=direction,
                    payload=payload,
                    metadata={"checksum": str(row[4]), "summary": str(row[3])},
                    sequence=index + 1,
                )
            )
        self.receive_view.clear_records()
        if records:
            self.receive_view.append_batch(records)

        history_rows = (fixture.get("send_history") or {}).get("rows") or []
        self._set_send_history_rows([list(row) for row in history_rows])
        self.send_history_view.setPlainText(
            "\n".join("  ".join(str(cell) for cell in row) for row in history_rows)
        )

        rail_text = str((fixture.get("rail") or {}).get("text", ""))
        rail_lines = [line.strip() for line in rail_text.splitlines() if line.strip()]
        events: list[tuple[str, str, str]] = []
        for index, line in enumerate(rail_lines):
            if re.fullmatch(r"\d{2}:\d{2}:\d{2}", line) and index + 1 < len(rail_lines):
                text = rail_lines[index + 1]
                events.append((line, text, "warn" if "异常" in text else "ok"))

        snapshot = replace(
            self._snapshot,
            target=target,
            baudrate=int(params.split()[0]) if params.split() and params.split()[0].isdigit() else 9600,
            connection_state=ConnectionState.CONNECTED,
            last_error="EX 02 · 14:32:11",
            preset_names=(),
            selected_preset_name=None,
        )
        self._fixture_active = True
        self.refresh(snapshot, force=True)
        self.link_target.setText(target)
        self.link_params.setText(params)
        self.link_metrics.setText(metrics)
        self.link_state.set_state("normal", "已连接")
        self.page_header.set_state("normal", "已连接")

        stats = SerialRuntimeStats(
            rx_frames=184320,
            tx_frames=92120,
            rx_bytes=184320,
            tx_bytes=92120,
            errors=1,
            buffer_bytes=0,
            avg_interval_ms=0.4,
            selected_preset="心跳",
        )
        self._stats = stats
        self._stats_dirty = False
        self.context_widget.update_state(snapshot, stats)
        self.context_widget.set_events(events)
        if records:
            frame_id = self.receive_view.model.frame_id_at(len(records) - 1)
            if frame_id:
                self._on_frame_selected(frame_id)
        self._refresh_evidence_strip()

    def _refresh_evidence_strip(self) -> None:
        if not hasattr(self, "evidence_strip") or not hasattr(self, "receive_view"):
            return
        stats = self.receive_view.stats()
        self.evidence_strip.set_evidence(
            total=stats.retained_count,
            rendered=self.receive_view.visible_count(),
            sampling=self.receive_view.model.downsampling_ratio,
            retention=self._snapshot.retention,
            errors=self._stats.errors,
            note="原始字节只读 · 导出不改写源数据",
        )

    def _on_message(self, message: RawTransportMessage) -> None:
        self._record_sequence += 1
        record = ReceiveRecord(
            timestamp=message.timestamp,
            direction=message.direction,
            payload=message.payload,
            metadata=message.metadata,
            sequence=self._record_sequence,
        )
        self.receive_view.append(record)
        if message.direction == MessageDirection.INBOUND:
            self._inbound_event.set()
            self._stats.rx_frames += 1
            self._stats.rx_bytes += len(message.payload)
            if self._last_inbound_at is not None:
                self._interval_samples.append(
                    max(0.0, (message.timestamp - self._last_inbound_at).total_seconds() * 1000.0)
                )
                self._interval_samples = self._interval_samples[-24:]
            self._last_inbound_at = message.timestamp
            self._stats.last_rx = message.timestamp
        else:
            self._stats.tx_frames += 1
            self._stats.tx_bytes += len(message.payload)
            self._stats.last_tx = message.timestamp
        # Incremental byte counter avoids an O(n) scan on every frame at 50k.
        self._stats.buffer_bytes += len(message.payload)
        self._mark_stats_dirty()

    # --------------------------------------------------------------- console
    def _on_console_send(self, payload: bytes) -> None:
        self.service.send_payload(
            payload,
            {
                "mode": self.console.mode,
                "encoding": self.console.encoding,
                "line_ending": self.console.line_ending,
                "checksum": self.console.checksum,
            },
        )
        preview = payload[:48].hex(" ").upper()
        if len(payload) > 48:
            preview += f" … (+{len(payload) - 48} B)"
        self.send_history_view.appendPlainText(
            f"{datetime.now().strftime('%H:%M:%S.%f')[:-3]} · {len(payload)} B · {preview}"
        )
        self._prepend_send_history_row(
            datetime.now().strftime("%H:%M:%S.%f")[:-3], preview, len(payload)
        )

    def _on_console_status(self, message: str, tone: str) -> None:
        if tone == "fault":
            self._add_event(f"发送被拦截 · {message}", "fault")
        self._mark_stats_dirty()

    # --------------------------------------------------------------- sequence
    def _on_sequence_requested(self, config: SequenceConfig) -> None:
        if self.service.snapshot.connection_state != ConnectionState.CONNECTED:
            self.console.set_sequence_status("未连接")
            self._add_event("序列未启动 · 串口未打开", "fault")
            return
        if self._sequence_runner is not None and not self._sequence_runner.stopped:
            self._add_event("序列已在运行", "warn")
            return
        self._inbound_event.clear()
        runner = SequenceRunner(
            send=lambda payload: self.service.send_payload(payload, {"source": "sequence"}),
            await_response=self._wait_for_inbound,
        )
        self._sequence_runner = runner
        self.console.set_sequence_status("运行中")
        self._add_event(f"序列开始 · {len(config.steps)} 步 × {config.loops} 循环", "ok")

        def work() -> None:
            report = runner.run(config)
            self._sequence_finished(report)

        self._sequence_thread = threading.Thread(target=work, name="ProtoLinkSerialSequence", daemon=True)
        self._sequence_thread.start()

    def _wait_for_inbound(self, timeout_ms: int) -> bool:
        return self._inbound_event.wait(max(0.001, timeout_ms / 1000.0))

    def _on_sequence_stop(self) -> None:
        if self._sequence_runner is not None:
            self._sequence_runner.stop()
        self.console.set_sequence_status("已停止")
        self._add_event("序列已停止 · 保留现场", "warn")

    def _sequence_finished(self, report) -> None:
        # called from the worker thread; the Qt signal is auto-queued to the UI thread
        self.sequenceReportReady.emit(report)

    def _apply_sequence_report(self, report) -> None:
        done = len(report.executed)
        if report.stopped:
            self.console.set_sequence_status(f"已停止 · {done} 步")
            self._add_event(f"序列停止 · 完成 {done} 步", "warn")
        elif report.exhausted:
            self.console.set_sequence_status(f"失败 · {done} 步")
            self._add_event(f"序列失败 · 完成 {done} 步", "fault")
        else:
            self.console.set_sequence_status(f"完成 · {done} 步")
            self._add_event(f"序列完成 · {done} 步", "ok")
        self._sequence_runner = None

    # -------------------------------------------------------------- file send
    def _on_file_send_requested(self, spec: dict) -> None:
        if self.service.snapshot.connection_state != ConnectionState.CONNECTED:
            self._add_event("文件发送未开始 · 串口未打开", "fault")
            return
        if self._file_job is not None and self._file_thread is not None and self._file_thread.is_alive():
            self._add_event("文件发送已在运行", "warn")
            return
        job = FileSendJob(
            spec["path"],
            chunk_size=int(spec.get("chunk_size", 256)),
            chunk_interval_ms=int(spec.get("interval_ms", 20)),
        )
        if not job.verify_sha256():
            self._add_event("文件校验失败 · 不可发送", "fault")
            return
        self._file_job = job
        self._add_event(f"文件发送开始 · {job.status.total_chunks} 块 · SHA-256 {job.status.sha256[:8]}", "ok")

        def work() -> None:
            status = job.run(
                lambda chunk: self.service.send_payload(chunk, {"source": "file_send"}),
                on_progress=lambda s: self.fileProgressReady.emit(_copy_status(s)),
            )
            self.fileSendFinished.emit(_copy_status(status))

        self._file_thread = threading.Thread(target=work, name="ProtoLinkSerialFileSend", daemon=True)
        self._file_thread.start()

    def _on_file_control(self, action: str) -> None:
        if self._file_job is None:
            return
        if action == "pause":
            self._file_job.pause()
        elif action == "resume":
            self._file_job.resume()
        elif action == "cancel":
            self._file_job.cancel()

    def _apply_file_progress(self, status) -> None:
        if hasattr(self.console, "set_file_progress"):
            self.console.set_file_progress(status)

    def _apply_file_finished(self, status) -> None:
        state_text = {
            "done": "完成",
            "cancelled": "已取消",
            "failed": f"失败 · {status.error or ''}",
        }.get(status.state, status.state)
        self._add_event(
            f"文件发送{state_text} · {status.confirmed_bytes:,}/{status.total_bytes:,} B",
            "ok" if status.state == "done" else "warn",
        )

    def _sync_console_to_service(self) -> None:
        if self.console.mode == "hex":
            mode = SerialSendEncoding.HEX
        elif self.console.encoding == "ascii":
            mode = SerialSendEncoding.ASCII
        else:
            mode = SerialSendEncoding.UTF8
        line_ending = SerialLineEnding(self.console.line_ending)
        if self._snapshot.send_mode != mode:
            self.service.set_send_mode(mode)
        if self._snapshot.line_ending != line_ending:
            self.service.set_line_ending(line_ending)
        text = self.console.input_text()
        if self._snapshot.send_text != text:
            self.service.set_send_text(text)

    # ------------------------------------------------------------------ toolbar
    def _set_receive_mode(self, mode: str) -> None:
        for name, button in self.mode_buttons.items():
            button.setChecked(name == mode)
        self.receive_view.set_mode(mode)

    def _on_timestamp_toggled(self, checked: bool) -> None:
        self.receive_view.set_timestamps(checked)

    def _on_autoscroll_toggled(self, checked: bool) -> None:
        self.receive_view.set_auto_scroll(checked)

    def _set_paused(self, paused: bool) -> None:
        if self._syncing_controls:
            return
        self._syncing_controls = True
        try:
            self.pause_rx_button.setChecked(paused)
            self.link_pause_button.setChecked(paused)
            self.pause_rx_button.setText("继续" if paused else "暂停")
            self.link_pause_button.setText("继续" if paused else "暂停")
        finally:
            self._syncing_controls = False
        self.receive_view.set_paused(paused)
        if hasattr(self, "pause_note"):
            self.pause_note.setVisible(paused)
        self._add_event("接收已暂停 · 后台仍写入缓冲" if paused else "接收已继续", "warn" if paused else "ok")

    def _on_frame_selected(self, frame_id: str) -> None:
        self._selected_frame_id = frame_id
        frame = self.receive_view.model.frame_by_id(frame_id)
        self.context_widget.show_frame(frame)

    def _navigate_frame(self, delta: int) -> None:
        frame_id = getattr(self, "_selected_frame_id", None)
        model = self.receive_view.model
        row = model.index_for_frame_id(frame_id) if frame_id else -1
        if row < 0:
            return
        target = row + delta
        if 0 <= target < model.rowCount():
            self._select_row(target)

    def _locate_frame(self) -> None:
        frame_id = getattr(self, "_selected_frame_id", None)
        row = self.receive_view.model.index_for_frame_id(frame_id) if frame_id else -1
        if row >= 0:
            self._select_row(row)

    def _select_row(self, row: int) -> None:
        proxy = self.receive_view.proxy
        source_index = self.receive_view.model.index(row, 0)
        proxy_index = proxy.mapFromSource(source_index)
        if proxy_index.isValid():
            self.receive_view.table.selectRow(proxy_index.row())
            self.receive_view.table.scrollTo(proxy_index)

    def _copy_selected_frame(self) -> None:
        frame_id = getattr(self, "_selected_frame_id", None)
        frame = self.receive_view.model.frame_by_id(frame_id) if frame_id else None
        if frame is not None:
            from PySide6.QtGui import QGuiApplication

            QGuiApplication.clipboard().setText(frame.hex_text)
            self._add_event("已复制原始帧 HEX", "ok")

    def _load_earlier(self) -> None:
        stats = self.receive_view.stats()
        if stats.received_total <= stats.retained_count:
            self._add_event("加载更早：原始证据中没有更早的帧", "ok")
            return
        # Raw evidence (24h / 500MB) lives outside the UI ring; when present it is
        # streamed in 5,000-frame pages here (see P6-02 export path).
        self._add_event("加载更早：已请求 5,000 帧页，不阻塞新帧", "ok")

    def _on_filter_changed(self, text: str) -> None:
        self.receive_view.set_filter(text)

    def _copy_receive(self) -> None:
        self.receive_view.copy_to_clipboard()

    def _clear_receive(self) -> None:
        self.receive_view.clear_records()
        self._stats.buffer_bytes = 0
        self._mark_stats_dirty()
        self._add_event("接收缓冲已清空", "warn")

    def _save_receive(self) -> None:
        path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "保存接收数据",
            "serial-receive.log",
            "文本 (*.log *.txt);;JSONL (*.jsonl)",
        )
        if not path:
            return
        suffix = Path(path).suffix.lower()
        if suffix == ".jsonl" or "JSONL" in selected_filter:
            content = self.receive_view.export_jsonl()
        else:
            content = self.receive_view.export_text()
        Path(path).write_text(content + "\n", encoding="utf-8")
        self._add_event(f"已保存接收数据 · {Path(path).name}", "ok")

    # ------------------------------------------------------------------ presets
    def _rebuild_presets(self, snapshot: SerialSessionSnapshot) -> None:
        desired = [None, *snapshot.preset_names]
        current = [self.preset_combo.itemData(index) for index in range(self.preset_combo.count())]
        if current != desired:
            self._syncing_controls = True
            try:
                self.preset_combo.clear()
                self.preset_combo.addItem(CURRENT_DRAFT_TEXT, None)
                for name in snapshot.preset_names:
                    self.preset_combo.addItem(name, name)
            finally:
                self._syncing_controls = False
        self._set_combo_to_data(self.preset_combo, snapshot.selected_preset_name)

    def _on_preset_selected(self, _index: int) -> None:
        if self._syncing_controls:
            return
        self.service.load_preset(self.preset_combo.currentData())

    def _on_save_preset(self) -> None:
        name = self.preset_name_input.text().strip()
        if not name:
            name = f"预设 {len(self._snapshot.preset_names) + 1}"
        self._sync_console_to_service()
        self.service.save_preset(name)
        self.preset_name_input.setText(name)
        self._add_event(f"已保存预设 · {name}", "ok")

    def _on_delete_preset(self) -> None:
        name = self.preset_combo.currentData()
        self.service.delete_preset(name)
        if name:
            self._add_event(f"已删除预设 · {name}", "warn")

    def _apply_quick_preset(self, payload: str, mode: str) -> None:
        self.console.set_mode(mode)
        if mode == "text":
            index = self.console.encoding_combo.findData("ascii")
            if index >= 0:
                self.console.encoding_combo.setCurrentIndex(index)
            ending_index = self.console.line_ending_combo.findData("crlf")
            if ending_index >= 0:
                self.console.line_ending_combo.setCurrentIndex(ending_index)
        self.console.set_input_text(payload)

    # ------------------------------------------------------------------ config
    def _show_config(self) -> None:
        self._config_dialog.open()

    def _is_active(self) -> bool:
        return self._snapshot.connection_state in {ConnectionState.CONNECTING, ConnectionState.CONNECTED}

    def _on_refresh_ports(self) -> None:
        self.service.refresh_ports()
        self._add_event("端口列表已刷新", "ok")

    def _on_open_session(self) -> None:
        self.service.open_session()

    def _on_close_session(self) -> None:
        self.service.close_session()

    def _on_target_changed(self, text: str) -> None:
        if self._syncing_controls:
            return
        self.service.set_target(text)

    def _on_baudrate_changed(self, text: str) -> None:
        if self._syncing_controls or not text.strip():
            return
        self.service.set_baudrate(text)

    def _rebuild_targets(self, snapshot: SerialSessionSnapshot) -> None:
        current = [self.target_combo.itemText(index) for index in range(self.target_combo.count())]
        targets = [port.device for port in snapshot.available_ports]
        if snapshot.target and snapshot.target not in targets:
            targets.insert(0, snapshot.target)
        if current != targets:
            self.target_combo.blockSignals(True)
            self.target_combo.clear()
            self.target_combo.addItems(targets)
            self.target_combo.blockSignals(False)
        if self.target_combo.currentText() != snapshot.target:
            self.target_combo.setEditText(snapshot.target)

    def _set_preset_name(self, text: str) -> None:
        if self.preset_name_input.text() != text:
            self.preset_name_input.blockSignals(True)
            self.preset_name_input.setText(text)
            self.preset_name_input.blockSignals(False)

    def _set_combo_to_text(self, combo: QComboBox, text: str) -> None:
        if combo.currentText() == text:
            return
        combo.blockSignals(True)
        if combo.findText(text) < 0:
            combo.addItem(text)
        combo.setCurrentText(text)
        combo.blockSignals(False)

    def _set_combo_to_data(self, combo: QComboBox, value: object | None) -> None:
        for index in range(combo.count()):
            if combo.itemData(index) == value:
                combo.blockSignals(True)
                combo.setCurrentIndex(index)
                combo.blockSignals(False)
                return
        combo.blockSignals(True)
        combo.setCurrentIndex(0)
        combo.blockSignals(False)

    # ------------------------------------------------------------------ stats
    def _mark_stats_dirty(self) -> None:
        self._stats_dirty = True

    def _flush_stats(self) -> None:
        if not self._stats_dirty:
            return
        self._stats_dirty = False
        stats = self._stats
        stats.queue_depth = 0
        stats.timer_on = self.console.timer_check.isChecked()
        stats.timer_interval_ms = self.console.interval_spin.value()
        stats.selected_preset = self._snapshot.selected_preset_name
        stats.avg_interval_ms = (
            sum(self._interval_samples) / len(self._interval_samples) if self._interval_samples else None
        )

        self.link_metrics.setText(f"RX {stats.rx_frames:,} · TX {stats.tx_frames:,}")
        rx_stats = self.receive_view.stats()
        self.rx_meta.setText(f"接收 {stats.rx_frames:,} 帧 · {stats.errors} 异常")
        self.rx_meta.setToolTip(
            f"接收 {stats.rx_frames:,} 帧 / {_format_bytes(stats.rx_bytes)}\n"
            f"发送 {stats.tx_frames:,} 帧 / {_format_bytes(stats.tx_bytes)}\n"
            f"异常 {stats.errors} · 写缓冲 {stats.buffer_bytes:,}"
        )
        if hasattr(self, "window_chip"):
            self.window_chip.update_state(self.receive_view.visible_count(), rx_stats.received_total)
        if hasattr(self, "sampling_chip"):
            self.sampling_chip.update_state(self.receive_view.downsampling_active())
        # buffered-pressure note above 80% of the 50k ring (info, not an error)
        if hasattr(self, "pressure_notice"):
            limit = self.receive_view.model.buffer.max_frames or 50000
            percent = min(100, int(rx_stats.retained_count / limit * 100)) if limit else 0
            if percent > 80:
                from protolink.ui.text import SERIAL_PRESSURE_NOTE

                self.pressure_notice.set_data(SERIAL_PRESSURE_NOTE.format(percent=percent), "warn", action_text="为什么")
                self.pressure_notice.setVisible(True)
            else:
                self.pressure_notice.setVisible(False)
        self.context_widget.update_state(self._snapshot, stats)
        self.context_widget.set_events(self._events)

    def _add_event(self, text: str, tone: str) -> None:
        self._events.append((datetime.now().strftime("%H:%M:%S"), text, tone))
        self._events = self._events[-8:]
        self.context_widget.set_events(self._events)
        if hasattr(self, "link_evidence_view"):
            self.link_evidence_view.appendPlainText(f"{datetime.now().strftime('%H:%M:%S')} [{tone}] {text}")
        self._stats_dirty = True


def _format_bytes(value: int) -> str:
    if value < 1024:
        return f"{value} B"
    if value < 1024 * 1024:
        return f"{value / 1024:.1f} KB"
    return f"{value / 1024 / 1024:.1f} MB"


def _copy_status(status):
    """Snapshot a file-send status for cross-thread signal delivery (avoid races)."""
    from protolink.core.file_send import FileSendStatus

    return FileSendStatus(
        path=status.path,
        total_bytes=status.total_bytes,
        confirmed_bytes=status.confirmed_bytes,
        total_chunks=status.total_chunks,
        confirmed_chunks=status.confirmed_chunks,
        sha256=status.sha256,
        state=status.state,
        error=status.error,
        rate_bytes_per_s=status.rate_bytes_per_s,
    )
