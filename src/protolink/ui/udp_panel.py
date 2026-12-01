from __future__ import annotations

from datetime import datetime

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

from protolink.application.udp_service import (
    UdpLineEnding,
    UdpSendEncoding,
    UdpSessionService,
    UdpSessionSnapshot,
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


class _UdpContext(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("UdpContext")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        card = QFrame()
        card.setObjectName("Panel")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(12, 10, 12, 10)
        cl.setSpacing(3)
        title = QLabel("绑定状态")
        title.setObjectName("SectionTitle")
        self.bind_state = QLabel("未绑定")
        self.bind_state.setObjectName("ContextValue")
        self.local_label = QLabel("本地 —")
        self.local_label.setObjectName("ContextKey")
        self.remote_label = QLabel("远端 —")
        self.remote_label.setObjectName("ContextKey")
        cl.addWidget(title)
        cl.addWidget(self.bind_state)
        cl.addWidget(self.local_label)
        cl.addWidget(self.remote_label)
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
        self.detail.title_label.setText("选中数据报")
        layout.addWidget(self.detail)
        layout.addStretch(1)


class UdpPanel(QWidget):
    """B · 传输母版 for UDP: no-connection semantics (已绑定/未绑定),
    datagram stream + send console, right rail datagram detail."""

    def __init__(self, service: UdpSessionService) -> None:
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
            eyebrow="传输链路 · UDP",
            title="UDP 工作台",
            subtitle="绑定地址与远端目标常驻；数据报流与发送台同屏。UDP 无连接，状态用已绑定/未绑定。",
        )
        help_button = self.page.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.bind_action = self.page.header.add_action(
            "绑定", primary=True, tooltip="绑定本地地址", callback=self.service.open_session
        )
        self.page.header.add_action("配置", tooltip="地址与发送参数", callback=self._toggle_form)

        self.link_bar = LinkBar()
        self.page.add_main(self.link_bar, 0)

        self.form = FormDrawer()
        self.form.set_title("地址与发送配置", "本地 / 远端 / 编码 / 行尾 / 预设")
        self.local_host_input = QLineEdit()
        self.local_host_input.setPlaceholderText("127.0.0.1")
        self.local_host_input.textChanged.connect(self._on_local_host_changed)
        self.local_port_input = QSpinBox()
        self.local_port_input.setRange(0, 65535)
        self.local_port_input.valueChanged.connect(self._on_local_port_changed)
        self.remote_host_input = QLineEdit()
        self.remote_host_input.setPlaceholderText("127.0.0.1")
        self.remote_host_input.textChanged.connect(self._on_remote_host_changed)
        self.remote_port_input = QSpinBox()
        self.remote_port_input.setRange(0, 65535)
        self.remote_port_input.valueChanged.connect(self._on_remote_port_changed)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("十六进制（HEX）", UdpSendEncoding.HEX.value)
        self.mode_combo.addItem("ASCII 文本", UdpSendEncoding.ASCII.value)
        self.mode_combo.addItem("UTF-8 文本", UdpSendEncoding.UTF8.value)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        self.line_ending_combo = QComboBox()
        self.line_ending_combo.addItem("无", UdpLineEnding.NONE.value)
        self.line_ending_combo.addItem("CR", UdpLineEnding.CR.value)
        self.line_ending_combo.addItem("LF", UdpLineEnding.LF.value)
        self.line_ending_combo.addItem("CRLF", UdpLineEnding.CRLF.value)
        self.line_ending_combo.currentIndexChanged.connect(self._on_line_ending_changed)
        self.preset_combo = QComboBox()
        self.preset_combo.addItem(CURRENT_DRAFT_TEXT, None)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        self.preset_name_input = QLineEdit()
        self.preset_name_input.setPlaceholderText("预设名称")
        self.open_button = QPushButton("绑定")
        self.open_button.clicked.connect(self.service.open_session)
        self.close_button = QPushButton("解绑")
        self.close_button.clicked.connect(self.service.close_session)
        self.save_preset_button = QPushButton("保存预设")
        self.save_preset_button.clicked.connect(self._on_save_preset)
        self.delete_preset_button = QPushButton("删除预设")
        self.delete_preset_button.clicked.connect(self._on_delete_preset)
        self.form.add_field("local_host", "本地主机", self.local_host_input)
        self.form.add_field("local_port", "本地端口", self.local_port_input)
        self.form.add_field("remote_host", "远端主机", self.remote_host_input)
        self.form.add_field("remote_port", "远端端口", self.remote_port_input)
        self.form.add_field("mode", "编码", self.mode_combo)
        self.form.add_field("ending", "行尾", self.line_ending_combo)
        self.form.add_field("preset", "预设", self.preset_combo)
        self.form.add_field("preset_name", "预设名称", self.preset_name_input)
        self.form.save_requested.connect(self.service.open_session)
        self.form.cancel_requested.connect(lambda: self.form.setVisible(False))
        self.form.setVisible(False)
        self.page.add_main(self.form, 0)

        stream_title = QLabel("数据报流")
        stream_title.setObjectName("SectionTitle")
        self.tabs = PageTabs(("数据报流", "绑定记录", "链路证据"))
        self.page.add_main(self.tabs, 1)
        self.current_tab = "数据报流"
        self.tabs.tabs.currentChanged.connect(self._on_tab_changed)
        self.tabs.add_tab("数据报流", stream_title, stretch=0)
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
        self.tabs.add_tab("数据报流", self.records)

        self.console = TxConsole()
        self.console.sendRequested.connect(self._on_console_send)
        self.console.text_editor.textChanged.connect(lambda: self._on_send_text_changed())
        self.console.hex_editor.textChanged.connect(lambda: self._on_send_text_changed())
        self.console.setFixedHeight(180)
        self.send_button = self.console.send_button  # compat alias
        self.send_text = self.console.text_editor  # compat alias
        self.tabs.add_tab("数据报流", self.console, stretch=0)

        bind_title = QLabel("绑定记录")
        bind_title.setObjectName("SectionTitle")
        self.bind_table = RecordTable()
        self.bind_table.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "event", "label": "事件", "width": 120},
                {"key": "endpoint", "label": "端点"},
            ]
        )
        self._bind_rows: list[dict] = []
        self.bind_table.set_rows([], empty_title="还没有绑定记录", empty_detail="绑定/解绑后，事件会按时间顺序出现在这里。")
        self.tabs.add_tab("绑定记录", bind_title, stretch=0)
        self.tabs.add_tab("绑定记录", self.bind_table)

        boundary = QLabel("原始字节不改写；导出保留顺序；证据保留 24h / 500MB。")
        boundary.setObjectName("MetaLabel")
        boundary.setWordWrap(True)
        self.evidence_table = RecordTable()
        self.evidence_table.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "dir", "label": "向", "width": 40},
                {"key": "len", "label": "长度", "width": 50},
                {"key": "digest", "label": "证据摘要"},
            ]
        )
        self._evidence_rows: list[dict] = []
        self._last_connection_state: ConnectionState | None = None
        self.evidence_table.set_rows([], empty_title="还没有链路证据", empty_detail="收发后，帧会按原顺序出现在这里。")
        self.tabs.add_tab("链路证据", boundary, stretch=0)
        self.tabs.add_tab("链路证据", self.evidence_table)

        self.evidence = EvidenceStrip()
        self.page.set_evidence(self.evidence)

        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.status_label.setWordWrap(True)
        self.status_label.hide()
        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.hide()

        self.context_widget = _UdpContext()
        outer.addWidget(self.page)

    def _on_tab_changed(self, index: int) -> None:
        titles = self.tabs.tab_titles()
        if 0 <= index < len(titles):
            self.current_tab = titles[index]

    def _record_bind_transition(self, snapshot: UdpSessionSnapshot) -> None:
        """Append a bind record when the service really changes state."""
        state = snapshot.connection_state
        previous = getattr(self, "_last_connection_state", None)
        self._last_connection_state = state
        if state == previous:
            return
        if state == ConnectionState.CONNECTED:
            event = "绑定"
        elif state in {ConnectionState.DISCONNECTED, ConnectionState.STOPPING} and previous == ConnectionState.CONNECTED:
            event = "解绑"
        else:
            return
        endpoint = f"{snapshot.local_host}:{snapshot.local_port} → {snapshot.remote_host or '-'}:{snapshot.remote_port}"
        self._bind_rows.insert(0, {
            "time": datetime.now().strftime("%H:%M:%S"),
            "event": event,
            "endpoint": endpoint,
        })
        self._bind_rows = self._bind_rows[:200]
        self.bind_table.set_rows(self._bind_rows)

    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def _toggle_form(self) -> None:
        self.form.setVisible(not self.form.isVisible())

    def _apply_state(self, snapshot: UdpSessionSnapshot) -> None:
        state = snapshot.connection_state
        if state == ConnectionState.CONNECTED:
            page_state, link_state, link_text = "normal", "normal", "已绑定"
        elif state in {ConnectionState.CONNECTING, ConnectionState.STOPPING}:
            page_state, link_state, link_text = "waiting", "waiting", "绑定中"
        elif state == ConnectionState.ERROR:
            page_state, link_state, link_text = "fault", "fault", "绑定异常"
        else:
            page_state, link_state, link_text = "empty", "empty", "未绑定"

        self.link_bar.set_link(
            link_state,
            link_text,
            endpoint=f"{snapshot.local_host}:{snapshot.local_port}",
            params=f"→ {snapshot.remote_host or '-'}:{snapshot.remote_port}",
            metrics=f"TX {self._tx_frames:,} · RX {self._rx_frames:,}",
        )
        self.link_bar.set_action(
            "解绑" if state == ConnectionState.CONNECTED else "绑定",
            self.service.close_session if state == ConnectionState.CONNECTED else self.service.open_session,
        )
        self.page.header.set_state(page_state, link_text)

        if page_state == "empty":
            self.page.set_state(
                "empty",
                "还没有绑定本地端口",
                "设置本地与远端地址后点击绑定；数据报会出现在下方流表。",
                primary_text="绑定",
                primary=self.service.open_session,
                secondary_text="地址配置",
                secondary=self._toggle_form,
            )
        elif page_state == "fault":
            self.page.set_state(
                "fault",
                "绑定或发送失败",
                f"{snapshot.last_error or '本地端口可能被占用'} · 可重试或改选端口。",
                primary_text="重试",
                primary=self.service.open_session,
                secondary_text="复制证据",
                secondary=lambda: self._copy_evidence(snapshot),
            )
        elif page_state == "waiting":
            self.page.set_state("waiting", "正在绑定端口", "等待本地端口就绪。")
        else:
            self.page.set_state("normal")

        self.context_widget.bind_state.setText(link_text)
        self.context_widget.local_label.setText(f"本地 {snapshot.local_host}:{snapshot.local_port}")
        self.context_widget.remote_label.setText(f"远端 {snapshot.remote_host or '-'}:{snapshot.remote_port}")
        self.evidence.set_evidence(
            total=len(self._rows),
            rendered=len(self._rows),
            retention="原始字节保留 24h / 500MB",
            errors=1 if state == ConnectionState.ERROR else 0,
        )

    def refresh(self, snapshot: UdpSessionSnapshot) -> None:
        self._record_bind_transition(snapshot)
        self._syncing_controls = True
        try:
            self._set_text(self.local_host_input, snapshot.local_host)
            self._set_spin_value(self.local_port_input, snapshot.local_port)
            self._set_text(self.remote_host_input, snapshot.remote_host)
            self._set_spin_value(self.remote_port_input, snapshot.remote_port)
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
            f"本地：{snapshot.local_host}:{snapshot.local_port}\n"
            f"远程：{snapshot.remote_host or '-'}:{snapshot.remote_port}    预设：{preset_label}"
        )
        self.error_label.setText(snapshot.last_error or READY_TEXT)

        is_connected = snapshot.connection_state == ConnectionState.CONNECTED
        is_busy = snapshot.connection_state == ConnectionState.CONNECTING
        self.open_button.setEnabled(bool(snapshot.local_host) and not is_connected and not is_busy)
        self.close_button.setEnabled(
            snapshot.connection_state in {ConnectionState.CONNECTED, ConnectionState.CONNECTING, ConnectionState.ERROR}
        )
        self.console.send_button.setEnabled(is_connected and bool(snapshot.remote_host))
        self.bind_action.setEnabled(bool(snapshot.local_host) and not is_connected and not is_busy)
        self.delete_preset_button.setEnabled(bool(snapshot.selected_preset_name))
        self._apply_state(snapshot)
        self._sync_console_from_snapshot(snapshot)

    def _sync_console_from_snapshot(self, snapshot: UdpSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            mode = snapshot.send_mode
            console = self.console
            if mode == UdpSendEncoding.HEX:
                console.set_mode("hex")
                if console.hex_editor.toPlainText() != snapshot.send_text:
                    console.hex_editor.setPlainText(snapshot.send_text)
            else:
                console.set_mode("text")
                enc = "ascii" if mode == UdpSendEncoding.ASCII else "utf-8"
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

    def _on_message(self, message) -> None:
        from protolink.core.transport import MessageDirection

        inbound = message.direction == MessageDirection.INBOUND
        if inbound:
            self._rx_frames += 1
        else:
            self._tx_frames += 1
        payload = message.payload or b""
        hex_text = " ".join(f"{b:02X}" for b in payload)
        meta = message.metadata or {}
        self._rows.append(
            {
                "time": message.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3],
                "dir": "↓ RX" if inbound else "↑ TX",
                "len": f"{len(payload)} B",
                "summary": hex_text,
                "raw": hex_text,
                "src": meta.get("src", meta.get("peer", "—")),
                "dst": meta.get("dst", "—"),
            }
        )
        self._rows = self._rows[-2000:]
        self.records.set_rows(self._rows)
        self._evidence_rows.insert(0, {
            "time": message.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3],
            "dir": "↓ RX" if inbound else "↑ TX",
            "len": f"{len(payload)} B",
            "digest": hex_text[:48],
        })
        self._evidence_rows = self._evidence_rows[:500]
        self.evidence_table.set_rows(self._evidence_rows)
        self.evidence.set_evidence(total=len(self._rows), rendered=len(self._rows), retention="原始字节保留 24h / 500MB")
        self._push_event(("↓ RX" if inbound else "↑ TX") + f" {len(payload)} B")

    def _push_event(self, text: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self._events.insert(0, f"{stamp}  {text}")
        self._events = self._events[:6]
        self.context_widget.events_label.setText("\n".join(self._events) or "还没有事件。")

    def _on_record_selected(self, row: dict) -> None:
        self.context_widget.detail.set_detail(
            title="选中数据报",
            badge=row.get("len", ""),
            raw=row.get("raw", ""),
            pairs={
                "方向": row.get("dir", ""),
                "源地址": row.get("src", "—"),
                "目的地址": row.get("dst", "—"),
            },
        )

    def _copy_evidence(self, snapshot: UdpSessionSnapshot) -> None:
        from PySide6.QtGui import QGuiApplication

        QGuiApplication.clipboard().setText(
            f"{snapshot.local_host}:{snapshot.local_port} -> {snapshot.remote_host}:{snapshot.remote_port} "
            f"state={snapshot.connection_state.value} err={snapshot.last_error or '—'}"
        )

    def _on_send_text_changed(self) -> None:
        if self._syncing_controls:
            return
        console = self.console
        text = console.text_editor.toPlainText() if console.mode == "text" else console.hex_editor.toPlainText()
        if self.service.snapshot.send_text != text:
            self.service.set_send_text(text)

    def _on_console_send(self, payload: bytes) -> None:
        self.service.send_current_payload()

    def _on_local_host_changed(self, text: str) -> None:
        if self._syncing_controls:
            return
        self.service.set_local_host(text)

    def _on_local_port_changed(self, value: int) -> None:
        if self._syncing_controls:
            return
        self.service.set_local_port(value)

    def _on_remote_host_changed(self, text: str) -> None:
        if self._syncing_controls:
            return
        self.service.set_remote_host(text)

    def _on_remote_port_changed(self, value: int) -> None:
        if self._syncing_controls:
            return
        self.service.set_remote_port(value)

    def _on_mode_changed(self) -> None:
        if self._syncing_controls:
            return
        mode = self.mode_combo.currentData()
        if mode is not None:
            self.service.set_send_mode(UdpSendEncoding(str(mode)))
            self._sync_console_from_snapshot(self.service.snapshot)

    def _on_line_ending_changed(self) -> None:
        if self._syncing_controls:
            return
        line_ending = self.line_ending_combo.currentData()
        if line_ending is not None:
            self.service.set_line_ending(UdpLineEnding(str(line_ending)))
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

    def _rebuild_presets(self, snapshot: UdpSessionSnapshot) -> None:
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
