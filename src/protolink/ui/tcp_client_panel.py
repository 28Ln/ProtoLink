from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from protolink.application.tcp_client_service import (
    TcpClientLineEnding,
    TcpClientSendEncoding,
    TcpClientSessionService,
    TcpClientSessionSnapshot,
)
from protolink.core.transport import ConnectionState
from protolink.ui.text import CURRENT_DRAFT_TEXT, READY_TEXT, connection_state_text
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EvidenceStrip,
    FormDrawer,
    LinkBar,
    PageTabs,
    RecordTable,
    WorkbenchPage,
)
from protolink.ui.widgets.tx_console import TxConsole


class _TcpClientContext(QWidget):
    """Right-rail context for the TCP client B page: link status / events / frame."""

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("TcpClientContext")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        link_card = QFrame()
        link_card.setObjectName("Panel")
        link_layout = QVBoxLayout(link_card)
        link_layout.setContentsMargins(12, 10, 12, 10)
        link_layout.setSpacing(3)
        link_title = QLabel("链路状态")
        link_title.setObjectName("SectionTitle")
        self.link_state = QLabel("未连接")
        self.link_state.setObjectName("ContextValue")
        self.link_endpoint = QLabel("—")
        self.link_endpoint.setObjectName("ContextKey")
        self.link_metrics = QLabel("TX 0 · RX 0")
        self.link_metrics.setObjectName("ContextValue")
        link_layout.addWidget(link_title)
        link_layout.addWidget(self.link_state)
        link_layout.addWidget(self.link_endpoint)
        link_layout.addWidget(self.link_metrics)
        layout.addWidget(link_card)

        events_card = QFrame()
        events_card.setObjectName("Panel")
        events_layout = QVBoxLayout(events_card)
        events_layout.setContentsMargins(12, 10, 12, 10)
        events_layout.setSpacing(3)
        events_title = QLabel("最近事件")
        events_title.setObjectName("SectionTitle")
        self.events_label = QLabel("还没有事件。")
        self.events_label.setObjectName("ContextEventList")
        self.events_label.setWordWrap(True)
        events_layout.addWidget(events_title)
        events_layout.addWidget(self.events_label)
        layout.addWidget(events_card)

        self.detail = DetailPane()
        self.detail.title_label.setText("选中帧")
        layout.addWidget(self.detail)
        layout.addStretch(1)


class TcpClientPanel(QWidget):
    """B · 传输母版: LinkBar → 收发流 → 常驻发送台 → 发送历史, right rail detail.

    Uses ``WorkbenchPage`` with its built-in side column hidden; the host window
    supplies the 300/278 rail through ``context_widget``. Legacy attributes used
    by tests (``host_input``, ``port_input``, ``status_label``, ``mode_combo`` …)
    are kept as compatibility aliases to the new controls.
    """

    send_done = Signal()

    def __init__(self, service: TcpClientSessionService) -> None:
        super().__init__()
        self.service = service
        self._syncing_controls = False
        self._events: list[str] = []
        self._tx_frames = 0
        self._rx_frames = 0
        self._last_selected: dict | None = None
        self._build_ui()
        self.service.subscribe(self.refresh)
        self._message_unsub = self.service.subscribe_messages(self._on_message)
        self.refresh(self.service.snapshot)

    # ------------------------------------------------------------------ build
    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.page = WorkbenchPage()
        self.page.set_side_visible(False)
        self.page.header.set_page(
            eyebrow="传输链路 · TCP 客户端",
            title="TCP 客户端",
            subtitle="链路状态常驻；接收流与发送台同屏，证据不跨页。",
        )
        help_button = self.page.header.add_action(
            "?", tooltip="打开帮助", callback=self._open_help
        )
        help_button.setObjectName("HelpButton")
        self.connect_action = self.page.header.add_action(
            "连接", primary=True, tooltip="连接目标主机", callback=self.service.open_session
        )
        self.page.header.add_action("配置", tooltip="会话参数", callback=self._toggle_form)

        # LinkBar
        self.link_bar = LinkBar()
        self.page.add_main(self.link_bar, 0)

        # Form drawer (connection params) — hidden until "配置"
        self.form = FormDrawer()
        self.form.set_title("会话配置", "主机 / 端口 / 编码 / 行尾 / 预设")
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText("127.0.0.1")
        self.host_input.textChanged.connect(self._on_host_changed)
        self.port_input = QSpinBox()
        self.port_input.setRange(1, 65535)
        self.port_input.valueChanged.connect(self._on_port_changed)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("十六进制（HEX）", TcpClientSendEncoding.HEX.value)
        self.mode_combo.addItem("ASCII 文本", TcpClientSendEncoding.ASCII.value)
        self.mode_combo.addItem("UTF-8 文本", TcpClientSendEncoding.UTF8.value)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        self.line_ending_combo = QComboBox()
        self.line_ending_combo.addItem("无", TcpClientLineEnding.NONE.value)
        self.line_ending_combo.addItem("CR", TcpClientLineEnding.CR.value)
        self.line_ending_combo.addItem("LF", TcpClientLineEnding.LF.value)
        self.line_ending_combo.addItem("CRLF", TcpClientLineEnding.CRLF.value)
        self.line_ending_combo.currentIndexChanged.connect(self._on_line_ending_changed)
        self.preset_combo = QComboBox()
        self.preset_combo.addItem(CURRENT_DRAFT_TEXT, None)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        self.preset_name_input = QLineEdit()
        self.preset_name_input.setPlaceholderText("预设名称")
        self.open_button = QPushButton("连接")
        self.open_button.clicked.connect(self.service.open_session)
        self.close_button = QPushButton("断开")
        self.close_button.clicked.connect(self.service.close_session)
        self.save_preset_button = QPushButton("保存预设")
        self.save_preset_button.clicked.connect(self._on_save_preset)
        self.delete_preset_button = QPushButton("删除预设")
        self.delete_preset_button.clicked.connect(self._on_delete_preset)
        self.form.add_field("host", "主机", self.host_input, hint="IPv4 或域名")
        self.form.add_field("port", "端口", self.port_input)
        self.form.add_field("mode", "编码", self.mode_combo)
        self.form.add_field("ending", "行尾", self.line_ending_combo)
        self.form.add_field("preset", "预设", self.preset_combo)
        self.form.add_field("preset_name", "预设名称", self.preset_name_input)
        self.form.save_requested.connect(self.service.open_session)
        self.form.cancel_requested.connect(self._hide_form)
        self.form.setVisible(False)
        self.page.add_main(self.form, 0)

        self.tabs = PageTabs(("收发记录", "发送历史", "链路证据"))
        self.page.add_main(self.tabs, 1)
        self.current_tab = "收发记录"
        self.tabs.tabs.currentChanged.connect(self._on_tab_changed)

        # Record table (收发流)
        self.records = RecordTable()
        self.records.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "dir", "label": "向", "width": 40},
                {"key": "len", "label": "长度", "width": 50},
                {"key": "summary", "label": "摘要 / 原始字节"},
            ]
        )
        self.records.record_selected.connect(self._on_record_selected)
        self._rows: list[dict] = []
        self.tabs.add_tab("收发记录", self.records)

        # send history (compact)
        hist_title = QLabel("发送历史")
        hist_title.setObjectName("SectionTitle")
        self.page.add_main(hist_title, 0)
        self.history_table = RecordTable()
        self.history_table.set_columns(
            [{"key": "time", "label": "时间", "width": 92}, {"key": "payload", "label": "已发送"}]
        )
        self.history_table.setFixedHeight(96)
        self._history_rows: list[dict] = []
        self._evidence_rows: list[dict] = []
        self.tabs.add_tab("发送历史", hist_title)
        self.tabs.add_tab("发送历史", self.history_table, stretch=0)

        # persistent send console (single sender; bridged to service snapshot)
        self.console = TxConsole()
        self.console.sendRequested.connect(self._on_console_send)
        self.console.setFixedHeight(190)
        self.console.text_editor.textChanged.connect(self._on_console_text_changed)
        self.console.hex_editor.textChanged.connect(self._on_console_text_changed)
        self.send_button = self.console.send_button  # compat alias
        self.send_text = self.console.text_editor  # compat alias (QPlainTextEdit)
        self.tabs.add_tab("收发记录", self.console, stretch=0)

        self.evidence_table = RecordTable()
        self.evidence_table.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "dir", "label": "向", "width": 40},
                {"key": "len", "label": "长度", "width": 50},
                {"key": "digest", "label": "证据摘要"},
            ]
        )
        boundary = QLabel("原始字节不改写；导出保留顺序；证据保留 24h / 500MB。")
        boundary.setObjectName("MetaLabel")
        boundary.setWordWrap(True)
        self.evidence_table.set_rows([], empty_title="还没有链路证据", empty_detail="连接并收发后，帧会按原顺序出现在这里。")
        self.tabs.add_tab("链路证据", boundary, stretch=0)
        self.tabs.add_tab("链路证据", self.evidence_table)

        # evidence strip
        self.evidence = EvidenceStrip()
        self.page.set_evidence(self.evidence)

        # status label (compat alias) lives in the rail events
        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.status_label.setWordWrap(True)
        self.status_label.hide()
        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.hide()

        self.context_widget = _TcpClientContext()
        self.context_widget.detail.copy_requested.connect(lambda _raw: None)

        outer.addWidget(self.page)

    def _on_tab_changed(self, index: int) -> None:
        titles = self.tabs.tab_titles()
        if 0 <= index < len(titles):
            self.current_tab = titles[index]

    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def _toggle_form(self) -> None:
        self.form.setVisible(not self.form.isVisible())

    def _hide_form(self) -> None:
        self.form.setVisible(False)

    # ------------------------------------------------------------------ state
    def _apply_state(self, snapshot: TcpClientSessionSnapshot) -> None:
        state = snapshot.connection_state
        if state == ConnectionState.CONNECTED:
            page_state = "normal"
            link_state = "normal"
            link_text = "已连接"
        elif state in {ConnectionState.CONNECTING, ConnectionState.STOPPING}:
            page_state = "waiting"
            link_state = "waiting"
            link_text = "连接中"
        elif state == ConnectionState.ERROR:
            page_state = "fault"
            link_state = "fault"
            link_text = "链路异常"
        else:
            page_state = "empty"
            link_state = "empty"
            link_text = "未连接"

        self.link_bar.set_link(
            link_state,
            link_text,
            endpoint=f"{snapshot.host}:{snapshot.port}",
            params="TCP / IPv4",
            metrics=f"TX {self._tx_frames:,} · RX {self._rx_frames:,}",
        )
        self.link_bar.set_action(
            "断开" if state == ConnectionState.CONNECTED else "连接",
            self.service.close_session if state == ConnectionState.CONNECTED else self.service.open_session,
        )
        self.page.header.set_state(page_state, link_text)

        if page_state == "empty" and not self._rows:
            self.page.set_state(
                "empty",
                "还没有打开 TCP 连接",
                "填写主机与端口后点击连接；串口/网络只在本机打开，不会上传。",
                primary_text="连接",
                primary=self.service.open_session,
                secondary_text="会话配置",
                secondary=self._toggle_form,
            )
        elif page_state == "fault":
            self.page.set_state(
                "fault",
                "链路异常",
                f"{snapshot.last_error or '连接失败'} · 接收缓冲保留，可重试。",
                primary_text="重试",
                primary=self.service.open_session,
                secondary_text="复制证据",
                secondary=lambda: self._copy_evidence(snapshot),
            )
        elif page_state == "waiting":
            self.page.set_state("waiting", "正在连接", "等待目标主机响应，可取消后重试。")
        else:
            self.page.set_state("normal")

        self.context_widget.link_state.setText(link_text)
        self.context_widget.link_endpoint.setText(f"{snapshot.host}:{snapshot.port}")
        self.context_widget.link_metrics.setText(f"TX {self._tx_frames:,} · RX {self._rx_frames:,}")
        self.evidence.set_evidence(
            total=len(self._rows),
            rendered=len(self._rows),
            retention="原始字节保留 24h / 500MB",
            errors=1 if state == ConnectionState.ERROR else 0,
        )

    def refresh(self, snapshot: TcpClientSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            self._set_text(self.host_input, snapshot.host)
            self._set_spin_value(self.port_input, snapshot.port)
            self._set_combo_to_data(self.mode_combo, snapshot.send_mode.value)
            self._set_combo_to_data(self.line_ending_combo, snapshot.line_ending.value)
            self._rebuild_presets(snapshot)
            self._set_text(self.preset_name_input, snapshot.selected_preset_name or "")
        finally:
            self._syncing_controls = False

        state_label = connection_state_text(snapshot.connection_state)
        session_label = snapshot.active_session_id[:8] if snapshot.active_session_id else "-"
        preset_label = snapshot.selected_preset_name or CURRENT_DRAFT_TEXT
        self.status_label.setText(
            f"状态：{state_label}    会话：{session_label}\n"
            f"目标：{snapshot.host}:{snapshot.port}    预设：{preset_label}"
        )
        self.error_label.setText(snapshot.last_error or READY_TEXT)

        is_connected = snapshot.connection_state == ConnectionState.CONNECTED
        is_busy = snapshot.connection_state == ConnectionState.CONNECTING
        self.open_button.setEnabled(bool(snapshot.host) and not is_connected and not is_busy)
        self.close_button.setEnabled(
            snapshot.connection_state in {ConnectionState.CONNECTED, ConnectionState.CONNECTING, ConnectionState.ERROR}
        )
        self.console.send_button.setEnabled(is_connected)
        self.connect_action.setEnabled(bool(snapshot.host) and not is_connected and not is_busy)
        self.delete_preset_button.setEnabled(bool(snapshot.selected_preset_name))
        self._apply_state(snapshot)
        self._sync_console_from_snapshot(snapshot)

    def _sync_console_from_snapshot(self, snapshot: TcpClientSessionSnapshot) -> None:
        """Mirror the service mode/ending/text onto the shared console so the
        visible bytes always match the service's own encode+send path."""
        self._syncing_controls = True
        try:
            mode = snapshot.send_mode
            console = self.console
            if mode == TcpClientSendEncoding.HEX:
                console.set_mode("hex")
                if console.hex_editor.toPlainText() != snapshot.send_text:
                    console.hex_editor.setPlainText(snapshot.send_text)
            else:
                console.set_mode("text")
                enc = "ascii" if mode == TcpClientSendEncoding.ASCII else "utf-8"
                idx = console.encoding_combo.findData(enc)
                if idx >= 0:
                    console.encoding_combo.setCurrentIndex(idx)
                if console.text_editor.toPlainText() != snapshot.send_text:
                    console.text_editor.setPlainText(snapshot.send_text)
            ending_idx = console.line_ending_combo.findData(snapshot.line_ending.value)
            if ending_idx >= 0:
                console.line_ending_combo.setCurrentIndex(ending_idx)
        finally:
            self._syncing_controls = False

    # --------------------------------------------------------------- messages
    def _on_message(self, message) -> None:
        from protolink.core.transport import MessageDirection

        inbound = message.direction == MessageDirection.INBOUND
        if inbound:
            self._rx_frames += 1
        else:
            self._tx_frames += 1
        payload = message.payload or b""
        hex_text = " ".join(f"{b:02X}" for b in payload)
        self._rows.append(
            {
                "time": message.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3],
                "dir": "↓ RX" if inbound else "↑ TX",
                "len": f"{len(payload)} B",
                "summary": hex_text,
                "raw": hex_text,
                "direction": message.direction.value,
            }
        )
        self._rows = self._rows[-2000:]
        self.records.set_rows(self._rows)
        self.evidence.set_evidence(
            total=len(self._rows),
            rendered=len(self._rows),
            retention="原始字节保留 24h / 500MB",
        )
        self._evidence_rows.insert(0, {
            "time": message.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3],
            "dir": "↓ RX" if inbound else "↑ TX",
            "len": f"{len(payload)} B",
            "digest": hex_text[:48],
        })
        self._evidence_rows = self._evidence_rows[:500]
        self.evidence_table.set_rows(self._evidence_rows)
        if not inbound:
            self._history_rows.insert(
                0,
                {"time": message.timestamp.astimezone().strftime("%H:%M:%S"), "payload": hex_text},
            )
            self._history_rows = self._history_rows[:50]
            self.history_table.set_rows(self._history_rows)
        self._push_event(("↓ RX" if inbound else "↑ TX") + f" {len(payload)} B")

    def _push_event(self, text: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self._events.insert(0, f"{stamp}  {text}")
        self._events = self._events[:6]
        self.context_widget.events_label.setText("\n".join(self._events) or "还没有事件。")

    def _on_record_selected(self, row: dict) -> None:
        self._last_selected = row
        self.context_widget.detail.set_detail(
            title="选中帧",
            badge=row.get("len", ""),
            raw=row.get("raw", ""),
            pairs={"方向": row.get("dir", ""), "时间": row.get("time", "")},
        )

    def _copy_evidence(self, snapshot: TcpClientSessionSnapshot) -> None:
        from PySide6.QtGui import QGuiApplication

        QGuiApplication.clipboard().setText(
            f"{snapshot.host}:{snapshot.port} state={snapshot.connection_state.value} err={snapshot.last_error or '—'}"
        )

    # ---------------------------------------------------------------- console
    def _on_console_text_changed(self) -> None:
        if self._syncing_controls:
            return
        console = self.console
        text = console.text_editor.toPlainText() if console.mode == "text" else console.hex_editor.toPlainText()
        if self.service.snapshot.send_text != text:
            self.service.set_send_text(text)

    def _on_console_send(self, payload: bytes) -> None:
        self.service.send_current_payload()

    # ---------------------------------------------------------------- handlers
    def _on_host_changed(self, text: str) -> None:
        if self._syncing_controls:
            return
        self.service.set_host(text)

    def _on_port_changed(self, value: int) -> None:
        if self._syncing_controls:
            return
        self.service.set_port(value)

    def _on_mode_changed(self) -> None:
        if self._syncing_controls:
            return
        mode = self.mode_combo.currentData()
        if mode is not None:
            self.service.set_send_mode(TcpClientSendEncoding(str(mode)))
            self._sync_console_from_snapshot(self.service.snapshot)

    def _on_line_ending_changed(self) -> None:
        if self._syncing_controls:
            return
        line_ending = self.line_ending_combo.currentData()
        if line_ending is not None:
            self.service.set_line_ending(TcpClientLineEnding(str(line_ending)))
            self._sync_console_from_snapshot(self.service.snapshot)

    def _on_preset_selected(self) -> None:
        if self._syncing_controls:
            return
        self.service.load_preset(self.preset_combo.currentData())

    def _on_save_preset(self) -> None:
        self.service.save_preset(self.preset_name_input.text())

    def _on_delete_preset(self) -> None:
        self.service.delete_preset(self.preset_combo.currentData())


    def _set_text(self, widget: QLineEdit, text: str) -> None:
        if widget.text() == text:
            return
        widget.blockSignals(True)
        widget.setText(text)
        widget.blockSignals(False)

    def _set_spin_value(self, widget: QSpinBox, value: int) -> None:
        if widget.value() == value:
            return
        widget.blockSignals(True)
        widget.setValue(value)
        widget.blockSignals(False)

    def _set_combo_to_data(self, widget: QComboBox, value: str | None) -> None:
        index = widget.findData(value)
        if index >= 0 and widget.currentIndex() != index:
            widget.blockSignals(True)
            widget.setCurrentIndex(index)
            widget.blockSignals(False)

    def _rebuild_presets(self, snapshot: TcpClientSessionSnapshot) -> None:
        current_data = [self.preset_combo.itemData(index) for index in range(self.preset_combo.count())]
        desired_data = [None, *snapshot.preset_names]
        if current_data != desired_data:
            self.preset_combo.blockSignals(True)
            self.preset_combo.clear()
            self.preset_combo.addItem(CURRENT_DRAFT_TEXT, None)
            for preset_name in snapshot.preset_names:
                self.preset_combo.addItem(preset_name, preset_name)
            self.preset_combo.blockSignals(False)
        self._set_combo_to_data(self.preset_combo, snapshot.selected_preset_name)
