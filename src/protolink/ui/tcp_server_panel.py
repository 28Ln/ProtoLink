from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt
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

from protolink.application.tcp_server_service import (
    TcpServerLineEnding,
    TcpServerSendEncoding,
    TcpServerSessionService,
    TcpServerSessionSnapshot,
)
from protolink.core.transport import ConnectionState
from protolink.ui.text import CURRENT_DRAFT_TEXT, READY_TEXT, connection_state_text
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EvidenceStrip,
    FormDrawer,
    LinkBar,
    RecordTable,
    WorkbenchPage,
    PageTabs,
)
from protolink.ui.widgets.tx_console import TxConsole


class _TcpServerContext(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("TcpServerContext")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        card = QFrame()
        card.setObjectName("Panel")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(12, 10, 12, 10)
        cl.setSpacing(3)
        title = QLabel("监听状态")
        title.setObjectName("SectionTitle")
        self.listen_state = QLabel("未监听")
        self.listen_state.setObjectName("ContextValue")
        self.listen_endpoint = QLabel("—")
        self.listen_endpoint.setObjectName("ContextKey")
        self.client_count = QLabel("客户端 0")
        self.client_count.setObjectName("ContextValue")
        cl.addWidget(title)
        cl.addWidget(self.listen_state)
        cl.addWidget(self.listen_endpoint)
        cl.addWidget(self.client_count)
        layout.addWidget(card)

        events_card = QFrame()
        events_card.setObjectName("Panel")
        el = QVBoxLayout(events_card)
        el.setContentsMargins(12, 10, 12, 10)
        el.setSpacing(3)
        et = QLabel("最近事件")
        et.setObjectName("SectionTitle")
        self.events_label = QLabel("还没有事件。")
        self.events_label.setObjectName("ContextEventList")
        self.events_label.setWordWrap(True)
        el.addWidget(et)
        el.addWidget(self.events_label)
        layout.addWidget(events_card)

        self.detail = DetailPane()
        self.detail.title_label.setText("选中会话")
        layout.addWidget(self.detail)
        layout.addStretch(1)


class TcpServerPanel(QWidget):
    """B · 传输母版 for TCP server: LinkBar → client sessions → message stream
    → broadcast/target send console, right rail session detail."""

    def __init__(self, service: TcpServerSessionService) -> None:
        super().__init__()
        self.service = service
        self._syncing_controls = False
        self._events: list[str] = []
        self._tx_frames = 0
        self._rx_frames = 0
        self._rows: list[dict] = []
        self._build_ui()
        self.service.subscribe(self.refresh)
        self._message_unsub = self.service.subscribe_messages(self._on_message)
        self.refresh(self.service.snapshot)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.page = WorkbenchPage()
        self.page.set_side_visible(False)
        self.page.header.set_page(
            eyebrow="传输链路 · TCP 服务端",
            title="TCP 服务端",
            subtitle="监听状态常驻；客户端会话表与消息流同屏，广播/单会话可切换。",
        )
        help_button = self.page.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.listen_action = self.page.header.add_action(
            "开始监听", primary=True, tooltip="监听目标地址", callback=self.service.open_session
        )
        self.page.header.add_action("配置", tooltip="监听参数", callback=self._toggle_form)

        self.link_bar = LinkBar()
        self.page.add_main(self.link_bar, 0)

        # connection params drawer
        self.form = FormDrawer()
        self.form.set_title("监听配置", "主机 / 端口 / 编码 / 行尾 / 预设")
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText("127.0.0.1")
        self.host_input.textChanged.connect(self._on_host_changed)
        self.port_input = QSpinBox()
        self.port_input.setRange(0, 65535)
        self.port_input.valueChanged.connect(self._on_port_changed)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("十六进制（HEX）", TcpServerSendEncoding.HEX.value)
        self.mode_combo.addItem("ASCII 文本", TcpServerSendEncoding.ASCII.value)
        self.mode_combo.addItem("UTF-8 文本", TcpServerSendEncoding.UTF8.value)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        self.line_ending_combo = QComboBox()
        self.line_ending_combo.addItem("无", TcpServerLineEnding.NONE.value)
        self.line_ending_combo.addItem("CR", TcpServerLineEnding.CR.value)
        self.line_ending_combo.addItem("LF", TcpServerLineEnding.LF.value)
        self.line_ending_combo.addItem("CRLF", TcpServerLineEnding.CRLF.value)
        self.line_ending_combo.currentIndexChanged.connect(self._on_line_ending_changed)
        self.preset_combo = QComboBox()
        self.preset_combo.addItem(CURRENT_DRAFT_TEXT, None)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        self.preset_name_input = QLineEdit()
        self.preset_name_input.setPlaceholderText("预设名称")
        # broadcast / single-target selector (compat attr for tests)
        self.client_target_combo = QComboBox()
        self.client_target_combo.addItem("广播", None)
        self.client_target_combo.currentIndexChanged.connect(self._on_client_target_changed)
        self.open_button = QPushButton("开始监听")
        self.open_button.clicked.connect(self.service.open_session)
        self.close_button = QPushButton("断开")
        self.close_button.clicked.connect(self.service.close_session)
        self.save_preset_button = QPushButton("保存预设")
        self.save_preset_button.clicked.connect(self._on_save_preset)
        self.delete_preset_button = QPushButton("删除预设")
        self.delete_preset_button.clicked.connect(self._on_delete_preset)
        self.form.add_field("host", "主机", self.host_input, hint="监听地址")
        self.form.add_field("port", "端口", self.port_input, hint="0 = 随机端口")
        self.form.add_field("mode", "编码", self.mode_combo)
        self.form.add_field("ending", "行尾", self.line_ending_combo)
        self.form.add_field("preset", "预设", self.preset_combo)
        self.form.add_field("preset_name", "预设名称", self.preset_name_input)
        self.form.save_requested.connect(self.service.open_session)
        self.form.cancel_requested.connect(lambda: self.form.setVisible(False))
        self.form.setVisible(False)
        self.page.add_main(self.form, 0)

        self.tabs = PageTabs(("会话", "广播记录", "链路证据"))
        self.page.add_main(self.tabs, 1)
        self.current_tab = "会话"
        self.tabs.tabs.currentChanged.connect(self._on_tab_changed)

        # client sessions table
        clients_title = QLabel("客户端会话")
        clients_title.setObjectName("SectionTitle")
        self.tabs.add_tab("会话", clients_title, stretch=0)
        self.client_table = RecordTable()
        self.client_table.set_columns(
            [{"key": "peer", "label": "客户端"}, {"key": "state", "label": "状态", "width": 80}]
        )
        self.client_table.setFixedHeight(96)
        self.client_table.record_selected.connect(self._on_client_selected)
        self.tabs.add_tab("会话", self.client_table, stretch=0)

        # message stream (会话 tab keeps the full session view)
        stream_title = QLabel("消息流")
        stream_title.setObjectName("SectionTitle")
        self.tabs.add_tab("会话", stream_title, stretch=0)
        self.records = RecordTable()
        self.records.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "dir", "label": "向", "width": 40},
                {"key": "peer", "label": "客户端", "width": 120},
                {"key": "summary", "label": "摘要 / 原始字节"},
            ]
        )
        self.records.record_selected.connect(self._on_record_selected)
        self.tabs.add_tab("会话", self.records)

        # broadcast record (same rows, filtered to outbound broadcasts)
        self.broadcast_title = QLabel("广播记录")
        self.broadcast_title.setObjectName("SectionTitle")
        self.broadcast_table = RecordTable()
        self.broadcast_table.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "peer", "label": "目标", "width": 120},
                {"key": "len", "label": "长度", "width": 50},
                {"key": "summary", "label": "摘要 / 原始字节"},
            ]
        )
        self._broadcast_rows: list[dict] = []
        self.broadcast_table.set_rows([], empty_title="还没有广播", empty_detail="广播发送后，记录会出现在这里。")
        self.tabs.add_tab("广播记录", self.broadcast_title, stretch=0)
        self.tabs.add_tab("广播记录", self.broadcast_table)

        boundary = QLabel("原始字节不改写；导出保留顺序；证据保留 24h / 500MB。")
        boundary.setObjectName("MetaLabel")
        boundary.setWordWrap(True)
        self.evidence_table = RecordTable()
        self.evidence_table.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "dir", "label": "向", "width": 40},
                {"key": "peer", "label": "客户端", "width": 120},
                {"key": "digest", "label": "证据摘要"},
            ]
        )
        self._evidence_rows: list[dict] = []
        self.evidence_table.set_rows([], empty_title="还没有链路证据", empty_detail="收发后，帧会按原顺序出现在这里。")
        self.tabs.add_tab("链路证据", boundary, stretch=0)
        self.tabs.add_tab("链路证据", self.evidence_table)

        # send console (broadcast / selected)
        send_row = QHBoxLayout()
        send_row.setContentsMargins(0, 0, 0, 0)
        send_row.setSpacing(6)
        target_label = QLabel("发送目标")
        target_label.setObjectName("ContextKey")
        send_row.addWidget(target_label)
        send_row.addWidget(self.client_target_combo, 1)
        send_widget = QWidget()
        send_widget.setLayout(send_row)
        self.tabs.add_tab("广播记录", send_widget, stretch=0)

        self.console = TxConsole()
        self.console.sendRequested.connect(self._on_console_send)
        self.console.text_editor.textChanged.connect(lambda: self._on_send_text_changed())
        self.console.hex_editor.textChanged.connect(lambda: self._on_send_text_changed())
        self.console.setFixedHeight(180)
        self.send_button = self.console.send_button  # compat alias
        self.send_text = self.console.text_editor  # compat alias
        self.tabs.add_tab("广播记录", self.console, stretch=0)

        self.evidence = EvidenceStrip()
        self.page.set_evidence(self.evidence)

        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.status_label.setWordWrap(True)
        self.status_label.hide()
        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.hide()

        self.context_widget = _TcpServerContext()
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

    # ------------------------------------------------------------------ state
    def _apply_state(self, snapshot: TcpServerSessionSnapshot) -> None:
        state = snapshot.connection_state
        if state == ConnectionState.CONNECTED:
            page_state, link_state, link_text = "normal", "normal", "监听中"
        elif state in {ConnectionState.CONNECTING, ConnectionState.STOPPING}:
            page_state, link_state, link_text = "waiting", "waiting", "启动中"
        elif state == ConnectionState.ERROR:
            page_state, link_state, link_text = "fault", "fault", "监听异常"
        else:
            page_state, link_state, link_text = "empty", "empty", "未监听"

        self.link_bar.set_link(
            link_state,
            link_text,
            endpoint=f"{snapshot.host}:{snapshot.port}",
            params=f"客户端 {snapshot.client_count}",
            metrics=f"TX {self._tx_frames:,} · RX {self._rx_frames:,}",
        )
        self.link_bar.set_action(
            "停止监听" if state == ConnectionState.CONNECTED else "开始监听",
            self.service.close_session if state == ConnectionState.CONNECTED else self.service.open_session,
        )
        self.page.header.set_state(page_state, link_text)

        if page_state == "empty":
            self.page.set_state(
                "empty",
                "还没有开始监听",
                "设置监听地址与端口后点击开始；客户端连接后会出现在会话表。",
                primary_text="开始监听",
                primary=self.service.open_session,
                secondary_text="监听配置",
                secondary=self._toggle_form,
            )
        elif page_state == "fault":
            self.page.set_state(
                "fault",
                "监听异常",
                f"{snapshot.last_error or '端口可能被占用'} · 已建立的会话保留，可重试。",
                primary_text="重试",
                primary=self.service.open_session,
                secondary_text="复制证据",
                secondary=lambda: self._copy_evidence(snapshot),
            )
        elif page_state == "waiting":
            self.page.set_state("waiting", "正在启动监听", "等待端口绑定，可取消后重试。")
        else:
            self.page.set_state("normal")

        # client sessions
        clients = [
            {"peer": peer, "state": "已连接"} for peer in snapshot.connected_clients
        ]
        if clients:
            self.client_table.set_rows(clients)
        else:
            self.client_table.set_empty(True, "暂无客户端", "等待客户端连接监听端口。")

        self.context_widget.listen_state.setText(link_text)
        self.context_widget.listen_endpoint.setText(f"{snapshot.host}:{snapshot.port}")
        self.context_widget.client_count.setText(f"客户端 {snapshot.client_count}")
        self.evidence.set_evidence(
            total=len(self._rows),
            rendered=len(self._rows),
            retention="原始字节保留 24h / 500MB",
            errors=1 if state == ConnectionState.ERROR else 0,
        )

    def refresh(self, snapshot: TcpServerSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            self._set_text(self.host_input, snapshot.host)
            self._set_spin_value(self.port_input, snapshot.port)
            self._set_combo_to_data(self.mode_combo, snapshot.send_mode.value)
            self._set_combo_to_data(self.line_ending_combo, snapshot.line_ending.value)
            self._rebuild_presets(snapshot)
            self._rebuild_client_targets(snapshot)
            self._set_text(self.preset_name_input, snapshot.selected_preset_name or "")
        finally:
            self._syncing_controls = False

        state_label = connection_state_text(snapshot.connection_state)
        session_label = snapshot.active_session_id[:8] if snapshot.active_session_id else "-"
        target_label = snapshot.selected_client_peer or "广播"
        preset_label = snapshot.selected_preset_name or CURRENT_DRAFT_TEXT
        self.status_label.setText(
            f"状态：{state_label}    会话：{session_label}\n"
            f"监听：{snapshot.host}:{snapshot.port}    客户端数：{snapshot.client_count}\n"
            f"目标：{target_label}    预设：{preset_label}"
        )
        self.error_label.setText(snapshot.last_error or READY_TEXT)

        is_connected = snapshot.connection_state == ConnectionState.CONNECTED
        is_busy = snapshot.connection_state == ConnectionState.CONNECTING
        self.open_button.setEnabled(bool(snapshot.host) and not is_connected and not is_busy)
        self.close_button.setEnabled(
            snapshot.connection_state in {ConnectionState.CONNECTED, ConnectionState.CONNECTING, ConnectionState.ERROR}
        )
        self.console.send_button.setEnabled(is_connected and snapshot.client_count > 0)
        self.console.send_button.setText("发送到客户端" if snapshot.selected_client_peer else "广播")
        self.listen_action.setEnabled(bool(snapshot.host) and not is_connected and not is_busy)
        self.delete_preset_button.setEnabled(bool(snapshot.selected_preset_name))
        self._apply_state(snapshot)
        self._sync_console_from_snapshot(snapshot)

    def _sync_console_from_snapshot(self, snapshot: TcpServerSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            mode = snapshot.send_mode
            console = self.console
            if mode == TcpServerSendEncoding.HEX:
                console.set_mode("hex")
                if console.hex_editor.toPlainText() != snapshot.send_text:
                    console.hex_editor.setPlainText(snapshot.send_text)
            else:
                console.set_mode("text")
                enc = "ascii" if mode == TcpServerSendEncoding.ASCII else "utf-8"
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
        peer = (message.metadata or {}).get("peer", "—")
        self._rows.append(
            {
                "time": message.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3],
                "dir": "↓ RX" if inbound else "↑ TX",
                "peer": peer,
                "summary": hex_text,
                "raw": hex_text,
            }
        )
        self._rows = self._rows[-2000:]
        self.records.set_rows(self._rows)
        self._evidence_rows.insert(0, {
            "time": message.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3],
            "dir": "↓ RX" if inbound else "↑ TX",
            "peer": peer,
            "digest": hex_text[:48],
        })
        self._evidence_rows = self._evidence_rows[:500]
        self.evidence_table.set_rows(self._evidence_rows)
        if not inbound:
            self._broadcast_rows.insert(0, {
                "time": message.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3],
                "peer": peer,
                "len": f"{len(payload)} B",
                "summary": hex_text,
                "raw": hex_text,
            })
            self._broadcast_rows = self._broadcast_rows[:500]
            self.broadcast_table.set_rows(self._broadcast_rows)
        self.evidence.set_evidence(total=len(self._rows), rendered=len(self._rows), retention="原始字节保留 24h / 500MB")
        self._push_event(("↓ RX" if inbound else "↑ TX") + f" {len(payload)} B")

    def _push_event(self, text: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self._events.insert(0, f"{stamp}  {text}")
        self._events = self._events[:6]
        self.context_widget.events_label.setText("\n".join(self._events) or "还没有事件。")

    def _on_record_selected(self, row: dict) -> None:
        self.context_widget.detail.set_detail(
            title="选中消息",
            badge=row.get("len", ""),
            raw=row.get("raw", ""),
            pairs={"方向": row.get("dir", ""), "客户端": row.get("peer", "")},
        )

    def _on_client_selected(self, row: dict) -> None:
        peer = row.get("peer", "")
        if peer:
            self.service.set_selected_client_peer(peer)
            self.context_widget.detail.set_detail(
                title="选中会话", badge="已连接", raw="", pairs={"客户端": peer}
            )

    def _copy_evidence(self, snapshot: TcpServerSessionSnapshot) -> None:
        from PySide6.QtGui import QGuiApplication

        QGuiApplication.clipboard().setText(
            f"{snapshot.host}:{snapshot.port} state={snapshot.connection_state.value} clients={snapshot.client_count}"
        )

    # ---------------------------------------------------------------- console
    def _on_send_text_changed(self) -> None:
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
            self.service.set_send_mode(TcpServerSendEncoding(str(mode)))
            self._sync_console_from_snapshot(self.service.snapshot)

    def _on_line_ending_changed(self) -> None:
        if self._syncing_controls:
            return
        line_ending = self.line_ending_combo.currentData()
        if line_ending is not None:
            self.service.set_line_ending(TcpServerLineEnding(str(line_ending)))
            self._sync_console_from_snapshot(self.service.snapshot)

    def _on_preset_selected(self) -> None:
        if self._syncing_controls:
            return
        self.service.load_preset(self.preset_combo.currentData())

    def _on_save_preset(self) -> None:
        self.service.save_preset(self.preset_name_input.text())

    def _on_delete_preset(self) -> None:
        self.service.delete_preset(self.preset_combo.currentData())

    def _on_client_target_changed(self) -> None:
        if self._syncing_controls:
            return
        self.service.set_selected_client_peer(self.client_target_combo.currentData())

    # ------------------------------------------------------------------ helpers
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

    def _set_combo_to_data(self, widget: QComboBox, value: object | None) -> None:
        index = widget.findData(value)
        if index >= 0 and widget.currentIndex() != index:
            widget.blockSignals(True)
            widget.setCurrentIndex(index)
            widget.blockSignals(False)

    def _rebuild_presets(self, snapshot: TcpServerSessionSnapshot) -> None:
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

    def _rebuild_client_targets(self, snapshot: TcpServerSessionSnapshot) -> None:
        current_data = [self.client_target_combo.itemData(index) for index in range(self.client_target_combo.count())]
        desired_data = [None, *snapshot.connected_clients]
        if current_data != desired_data:
            self.client_target_combo.blockSignals(True)
            self.client_target_combo.clear()
            self.client_target_combo.addItem("广播", None)
            for peer in snapshot.connected_clients:
                self.client_target_combo.addItem(peer, peer)
            self.client_target_combo.blockSignals(False)
        self._set_combo_to_data(self.client_target_combo, snapshot.selected_client_peer)
