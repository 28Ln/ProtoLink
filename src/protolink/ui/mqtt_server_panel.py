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

from protolink.application.mqtt_server_service import (
    MqttServerSendEncoding,
    MqttServerSessionService,
    MqttServerSessionSnapshot,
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


class _MqttServerContext(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("MqttServerContext")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        card = QFrame()
        card.setObjectName("Panel")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(12, 10, 12, 10)
        cl.setSpacing(3)
        title = QLabel("Broker 状态")
        title.setObjectName("SectionTitle")
        self.broker_state = QLabel("未启动")
        self.broker_state.setObjectName("ContextValue")
        self.broker_endpoint = QLabel("—")
        self.broker_endpoint.setObjectName("ContextKey")
        self.publish_topic = QLabel("发布主题 —")
        self.publish_topic.setObjectName("ContextKey")
        cl.addWidget(title)
        cl.addWidget(self.broker_state)
        cl.addWidget(self.broker_endpoint)
        cl.addWidget(self.publish_topic)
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
        self.detail.title_label.setText("选中消息")
        layout.addWidget(self.detail)
        layout.addStretch(1)


class MqttServerPanel(QWidget):
    """B · 传输母版 for MQTT server (Broker): link bar, message stream, publish
    console, right rail broker/authentication detail."""

    def __init__(self, service: MqttServerSessionService) -> None:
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
            eyebrow="传输链路 · MQTT 服务端",
            title="MQTT 服务端",
            subtitle="监听状态常驻；消息流与发布台同屏，认证与证据在右栏。",
        )
        help_button = self.page.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.listen_action = self.page.header.add_action(
            "启动 Broker", primary=True, tooltip="启动监听", callback=self.service.open_session
        )
        self.page.header.add_action("配置", tooltip="监听与发布参数", callback=self._toggle_form)

        self.link_bar = LinkBar()
        self.page.add_main(self.link_bar, 0)

        self.form = FormDrawer()
        self.form.set_title("监听与发布", "主机 / 端口 / 发布主题 / 编码 / 预设")
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText("127.0.0.1")
        self.host_input.textChanged.connect(self._on_host_changed)
        self.port_input = QSpinBox()
        self.port_input.setRange(1, 65535)
        self.port_input.valueChanged.connect(self._on_port_changed)
        self.publish_topic_input = QLineEdit()
        self.publish_topic_input.setPlaceholderText("主题/分区")
        self.publish_topic_input.textChanged.connect(self._on_publish_topic_changed)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("十六进制（HEX）", MqttServerSendEncoding.HEX.value)
        self.mode_combo.addItem("ASCII 文本", MqttServerSendEncoding.ASCII.value)
        self.mode_combo.addItem("UTF-8 文本", MqttServerSendEncoding.UTF8.value)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        self.preset_combo = QComboBox()
        self.preset_combo.addItem(CURRENT_DRAFT_TEXT, None)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        self.preset_name_input = QLineEdit()
        self.preset_name_input.setPlaceholderText("预设名称")
        self.open_button = QPushButton("启动 Broker")
        self.open_button.clicked.connect(self.service.open_session)
        self.close_button = QPushButton("停止")
        self.close_button.clicked.connect(self.service.close_session)
        self.save_preset_button = QPushButton("保存预设")
        self.save_preset_button.clicked.connect(self._on_save_preset)
        self.delete_preset_button = QPushButton("删除预设")
        self.delete_preset_button.clicked.connect(self._on_delete_preset)
        self.form.add_field("host", "主机", self.host_input, hint="监听地址")
        self.form.add_field("port", "端口", self.port_input)
        self.form.add_field("publish_topic", "发布主题", self.publish_topic_input)
        self.form.add_field("mode", "编码", self.mode_combo)
        self.form.add_field("preset", "预设", self.preset_combo)
        self.form.add_field("preset_name", "预设名称", self.preset_name_input)
        self.form.save_requested.connect(self.service.open_session)
        self.form.cancel_requested.connect(lambda: self.form.setVisible(False))
        self.form.setVisible(False)
        self.page.add_main(self.form, 0)

        self.tabs = PageTabs(("客户端", "消息流", "认证"))
        self.page.add_main(self.tabs, 1)
        self.current_tab = "客户端"
        self.tabs.tabs.currentChanged.connect(self._on_tab_changed)

        client_title = QLabel("客户端")
        client_title.setObjectName("SectionTitle")
        self.client_table = RecordTable()
        self.client_table.set_columns(
            [{"key": "client", "label": "客户端", "width": 140},
             {"key": "state", "label": "状态", "width": 90},
             {"key": "topic", "label": "最近主题"}]
        )
        self._client_rows: list[dict] = []
        self.client_table.set_rows([], empty_title="还没有客户端", empty_detail="Broker 启动后，接入的客户端会出现在这里。")
        client_gap = QLabel(
            "产品缺口：当前 MQTT 服务端传输层不暴露客户端列表或客户端 ID，"
            "此表在接入 per-client 事件前保持空态，不用推测填充。"
        )
        client_gap.setObjectName("MetaLabel")
        client_gap.setWordWrap(True)
        self.tabs.add_tab("客户端", client_title, stretch=0)
        self.tabs.add_tab("客户端", client_gap, stretch=0)
        self.tabs.add_tab("客户端", self.client_table)

        stream_title = QLabel("消息流")
        stream_title.setObjectName("SectionTitle")
        self.tabs.add_tab("消息流", stream_title, stretch=0)
        self.records = RecordTable()
        self.records.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "dir", "label": "向", "width": 40},
                {"key": "topic", "label": "主题", "width": 150},
                {"key": "summary", "label": "摘要 / 原始字节"},
            ]
        )
        self.records.record_selected.connect(self._on_record_selected)
        self.tabs.add_tab("消息流", self.records)

        auth_title = QLabel("认证")
        auth_title.setObjectName("SectionTitle")
        auth_note = QLabel(
            "产品缺口：当前传输层只把 broker 自身的 CONNACK 作为链路状态上报，"
            "没有 per-client 认证事件流；本页在接入该事件前保持空态，不把链路成功当认证成功。"
        )
        auth_note.setObjectName("MetaLabel")
        auth_note.setWordWrap(True)
        self.auth_table = RecordTable()
        self.auth_table.set_columns(
            [{"key": "time", "label": "时间", "width": 92},
             {"key": "client", "label": "客户端", "width": 140},
             {"key": "result", "label": "结果", "width": 90},
             {"key": "detail", "label": "详情"}]
        )
        self._auth_rows: list[dict] = []
        self.auth_table.set_rows([], empty_title="还没有认证事件", empty_detail="客户端接入后，认证结果会出现在这里。")
        self.tabs.add_tab("认证", auth_title, stretch=0)
        self.tabs.add_tab("认证", auth_note, stretch=0)
        self.tabs.add_tab("认证", self.auth_table)

        self.console = TxConsole()
        self.console.sendRequested.connect(self._on_console_send)
        self.console.text_editor.textChanged.connect(lambda: self._on_send_text_changed())
        self.console.hex_editor.textChanged.connect(lambda: self._on_send_text_changed())
        self.console.setFixedHeight(170)
        self.send_button = self.console.send_button  # compat alias
        self.send_button.setText("发布")
        self.send_text = self.console.text_editor  # compat alias
        self.tabs.add_tab("消息流", self.console, stretch=0)

        self.evidence = EvidenceStrip()
        self.page.set_evidence(self.evidence)

        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.status_label.setWordWrap(True)
        self.status_label.hide()
        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.hide()

        self.context_widget = _MqttServerContext()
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

    def _apply_state(self, snapshot: MqttServerSessionSnapshot) -> None:
        state = snapshot.connection_state
        if state == ConnectionState.CONNECTED:
            page_state, link_state, link_text = "normal", "normal", "运行中"
        elif state in {ConnectionState.CONNECTING, ConnectionState.STOPPING}:
            page_state, link_state, link_text = "waiting", "waiting", "启动中"
        elif state == ConnectionState.ERROR:
            page_state, link_state, link_text = "fault", "fault", "Broker 异常"
        else:
            page_state, link_state, link_text = "empty", "empty", "未启动"

        self.link_bar.set_link(
            link_state,
            link_text,
            endpoint=f"{snapshot.host}:{snapshot.port}",
            params=f"主题 {snapshot.publish_topic or '-'}",
            metrics=f"TX {self._tx_frames:,} · RX {self._rx_frames:,}",
        )
        self.link_bar.set_action(
            "停止" if state == ConnectionState.CONNECTED else "启动",
            self.service.close_session if state == ConnectionState.CONNECTED else self.service.open_session,
        )
        self.page.header.set_state(page_state, link_text)

        if page_state == "empty":
            self.page.set_state(
                "empty",
                "还没有启动 Broker",
                "设置监听地址与端口后启动；外部客户端连接并订阅后即可接收消息。",
                primary_text="启动 Broker",
                primary=self.service.open_session,
                secondary_text="监听配置",
                secondary=self._toggle_form,
            )
        elif page_state == "fault":
            self.page.set_state(
                "fault",
                "Broker 异常",
                f"{snapshot.last_error or '端口可能被占用'} · 可重试或改选端口。",
                primary_text="重试",
                primary=self.service.open_session,
                secondary_text="复制证据",
                secondary=lambda: self._copy_evidence(snapshot),
            )
        elif page_state == "waiting":
            self.page.set_state("waiting", "正在启动 Broker", "等待端口绑定与认证就绪。")
        else:
            self.page.set_state("normal")

        self.context_widget.broker_state.setText(link_text)
        self.context_widget.broker_endpoint.setText(f"{snapshot.host}:{snapshot.port}")
        self.context_widget.publish_topic.setText(f"发布主题 {snapshot.publish_topic or '-'}")
        self.evidence.set_evidence(
            total=len(self._rows),
            rendered=len(self._rows),
            retention="原始字节保留 24h / 500MB",
            errors=1 if state == ConnectionState.ERROR else 0,
        )

    def refresh(self, snapshot: MqttServerSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            self._set_text(self.host_input, snapshot.host)
            self._set_spin_value(self.port_input, snapshot.port)
            self._set_text(self.publish_topic_input, snapshot.publish_topic)
            self._set_combo_to_data(self.mode_combo, snapshot.send_mode.value)
            self._rebuild_presets(snapshot)
            self._set_text(self.preset_name_input, snapshot.selected_preset_name or "")
        finally:
            self._syncing_controls = False

        state_label = connection_state_text(snapshot.connection_state)
        session_label = snapshot.active_session_id[:8] if snapshot.active_session_id else "-"
        preset_label = snapshot.selected_preset_name or CURRENT_DRAFT_TEXT
        self.status_label.setText(
            f"状态：{state_label}    会话：{session_label}\n"
            f"监听：{snapshot.host}:{snapshot.port}    发布主题：{snapshot.publish_topic or '-'}\n"
            f"预设：{preset_label}"
        )
        self.error_label.setText(snapshot.last_error or READY_TEXT)

        is_connected = snapshot.connection_state == ConnectionState.CONNECTED
        is_busy = snapshot.connection_state == ConnectionState.CONNECTING
        self.open_button.setEnabled(bool(snapshot.host) and not is_connected and not is_busy)
        self.close_button.setEnabled(
            snapshot.connection_state in {ConnectionState.CONNECTED, ConnectionState.CONNECTING, ConnectionState.ERROR}
        )
        self.console.send_button.setEnabled(is_connected)
        self.listen_action.setEnabled(bool(snapshot.host) and not is_connected and not is_busy)
        self.delete_preset_button.setEnabled(bool(snapshot.selected_preset_name))
        self._apply_state(snapshot)
        self._sync_console_from_snapshot(snapshot)

    def _sync_console_from_snapshot(self, snapshot: MqttServerSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            mode = snapshot.send_mode
            console = self.console
            if mode == MqttServerSendEncoding.HEX:
                console.set_mode("hex")
                if console.hex_editor.toPlainText() != snapshot.send_text:
                    console.hex_editor.setPlainText(snapshot.send_text)
            else:
                console.set_mode("text")
                enc = "ascii" if mode == MqttServerSendEncoding.ASCII else "utf-8"
                idx = console.encoding_combo.findData(enc)
                if idx >= 0:
                    console.encoding_combo.setCurrentIndex(idx)
                if console.text_editor.toPlainText() != snapshot.send_text:
                    console.text_editor.setPlainText(snapshot.send_text)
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
        topic = (message.metadata or {}).get("topic", "—")
        self._rows.append(
            {
                "time": message.timestamp.astimezone().strftime("%H:%M:%S.%f")[:-3],
                "dir": "↓ RX" if inbound else "↑ TX",
                "topic": topic,
                "summary": hex_text,
                "raw": hex_text,
            }
        )
        self._rows = self._rows[-2000:]
        self.records.set_rows(self._rows)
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
            badge=row.get("topic", ""),
            raw=row.get("raw", ""),
            pairs={"方向": row.get("dir", ""), "主题": row.get("topic", ""), "时间": row.get("time", "")},
        )

    def _copy_evidence(self, snapshot: MqttServerSessionSnapshot) -> None:
        from PySide6.QtGui import QGuiApplication

        QGuiApplication.clipboard().setText(
            f"{snapshot.host}:{snapshot.port} state={snapshot.connection_state.value} err={snapshot.last_error or '—'}"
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

    def _on_host_changed(self, text: str) -> None:
        if not self._syncing_controls:
            self.service.set_host(text)

    def _on_port_changed(self, value: int) -> None:
        if not self._syncing_controls:
            self.service.set_port(value)

    def _on_publish_topic_changed(self, text: str) -> None:
        if not self._syncing_controls:
            self.service.set_publish_topic(text)

    def _on_mode_changed(self) -> None:
        if self._syncing_controls:
            return
        mode = self.mode_combo.currentData()
        if mode is not None:
            self.service.set_send_mode(MqttServerSendEncoding(str(mode)))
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

    def _rebuild_presets(self, snapshot: MqttServerSessionSnapshot) -> None:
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
