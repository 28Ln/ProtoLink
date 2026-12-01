from __future__ import annotations

from datetime import datetime

from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from protolink.application.mqtt_client_service import (
    MqttClientSendEncoding,
    MqttClientSessionService,
    MqttClientSessionSnapshot,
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


class _MqttClientContext(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("MqttClientContext")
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
        self.broker_state = QLabel("未连接")
        self.broker_state.setObjectName("ContextValue")
        self.broker_endpoint = QLabel("—")
        self.broker_endpoint.setObjectName("ContextKey")
        self.sub_count = QLabel("订阅 0")
        self.sub_count.setObjectName("ContextValue")
        cl.addWidget(title)
        cl.addWidget(self.broker_state)
        cl.addWidget(self.broker_endpoint)
        cl.addWidget(self.sub_count)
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


class MqttClientPanel(QWidget):
    """B · 传输母版 for MQTT client: Broker link bar, topic tree + message stream,
    persistent publish console, right rail message detail."""

    def __init__(self, service: MqttClientSessionService) -> None:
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
            eyebrow="传输链路 · MQTT 客户端",
            title="MQTT 客户端",
            subtitle="Broker 链路常驻；主题树与消息流同屏，发布台常驻底部。",
        )
        help_button = self.page.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.connect_action = self.page.header.add_action(
            "连接", primary=True, tooltip="连接 Broker", callback=self.service.open_session
        )
        self.page.header.add_action("配置", tooltip="连接与主题参数", callback=self._toggle_form)

        self.link_bar = LinkBar()
        self.page.add_main(self.link_bar, 0)

        # connection params drawer
        self.form = FormDrawer()
        self.form.set_title("连接与主题", "主机 / 端口 / 客户端 ID / 发布主题 / 订阅主题 / 预设")
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText("127.0.0.1")
        self.host_input.textChanged.connect(self._on_host_changed)
        self.port_input = QSpinBox()
        self.port_input.setRange(1, 65535)
        self.port_input.valueChanged.connect(self._on_port_changed)
        self.client_id_input = QLineEdit()
        self.client_id_input.setPlaceholderText("可选客户端 ID")
        self.client_id_input.textChanged.connect(self._on_client_id_changed)
        self.publish_topic_input = QLineEdit()
        self.publish_topic_input.setPlaceholderText("发布主题")
        self.publish_topic_input.textChanged.connect(self._on_publish_topic_changed)
        self.subscribe_topic_input = QLineEdit()
        self.subscribe_topic_input.setPlaceholderText("订阅主题")
        self.subscribe_topic_input.textChanged.connect(self._on_subscribe_topic_changed)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("十六进制（HEX）", MqttClientSendEncoding.HEX.value)
        self.mode_combo.addItem("ASCII 文本", MqttClientSendEncoding.ASCII.value)
        self.mode_combo.addItem("UTF-8 文本", MqttClientSendEncoding.UTF8.value)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        self.preset_combo = QComboBox()
        self.preset_combo.addItem(CURRENT_DRAFT_TEXT, None)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        self.preset_name_input = QLineEdit()
        self.preset_name_input.setPlaceholderText("预设名称")
        self.open_button = QPushButton("连接")
        self.open_button.clicked.connect(self.service.open_session)
        self.close_button = QPushButton("断开")
        self.close_button.clicked.connect(self.service.close_session)
        self.subscribe_button = QPushButton("订阅")
        self.subscribe_button.clicked.connect(self.service.subscribe_current_topic)
        self.save_preset_button = QPushButton("保存预设")
        self.save_preset_button.clicked.connect(self._on_save_preset)
        self.delete_preset_button = QPushButton("删除预设")
        self.delete_preset_button.clicked.connect(self._on_delete_preset)
        self.form.add_field("host", "主机", self.host_input, hint="Broker 地址")
        self.form.add_field("port", "端口", self.port_input)
        self.form.add_field("client_id", "客户端 ID", self.client_id_input)
        self.form.add_field("publish_topic", "发布主题", self.publish_topic_input)
        self.form.add_field("subscribe_topic", "订阅主题", self.subscribe_topic_input)
        self.form.add_field("mode", "编码", self.mode_combo)
        self.form.add_field("preset", "预设", self.preset_combo)
        self.form.add_field("preset_name", "预设名称", self.preset_name_input)
        self.form.save_requested.connect(self.service.open_session)
        self.form.cancel_requested.connect(lambda: self.form.setVisible(False))
        self.form.setVisible(False)
        self.page.add_main(self.form, 0)

        # subscribe routing bar
        sub_row = QHBoxLayout()
        sub_row.setContentsMargins(0, 0, 0, 0)
        sub_row.setSpacing(6)
        sub_label = QLabel("订阅主题")
        sub_label.setObjectName("ContextKey")
        sub_row.addWidget(sub_label)
        sub_row.addWidget(self.subscribe_topic_input, 1)
        sub_row.addWidget(self.subscribe_button)
        sub_wrap = QWidget()
        sub_wrap.setLayout(sub_row)
        self.page.add_main(sub_wrap, 0)

        # topic tree (left) + message stream (right)
        split = QWidget()
        split_layout = QHBoxLayout(split)
        split_layout.setContentsMargins(0, 0, 0, 0)
        split_layout.setSpacing(8)

        topic_panel = QFrame()
        topic_panel.setObjectName("Panel")
        topic_panel.setFixedWidth(190)
        tp_layout = QVBoxLayout(topic_panel)
        tp_layout.setContentsMargins(10, 8, 10, 8)
        tp_layout.setSpacing(4)
        tp_title = QLabel("主题")
        tp_title.setObjectName("SectionTitle")
        self.topic_list = QListWidget()
        self.topic_list.setObjectName("MqttTopicTree")
        self.topic_list.itemClicked.connect(self._on_topic_clicked)
        tp_layout.addWidget(tp_title)
        tp_layout.addWidget(self.topic_list, 1)
        self.add_subscribe_hint = QLabel("暂无订阅；连接后点“订阅”。")
        self.add_subscribe_hint.setObjectName("MetaLabel")
        self.add_subscribe_hint.setWordWrap(True)
        tp_layout.addWidget(self.add_subscribe_hint)

        stream_panel = QWidget()
        sp_layout = QVBoxLayout(stream_panel)
        sp_layout.setContentsMargins(0, 0, 0, 0)
        sp_layout.setSpacing(4)
        stream_title = QLabel("消息流")
        stream_title.setObjectName("SectionTitle")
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
        sp_layout.addWidget(stream_title)
        sp_layout.addWidget(self.records, 1)

        split_layout.addWidget(topic_panel, 0)
        split_layout.addWidget(stream_panel, 1)

        self.tabs = PageTabs(("消息流", "订阅", "链路证据"))
        self.page.add_main(self.tabs, 1)
        self.current_tab = "消息流"
        self.tabs.tabs.currentChanged.connect(self._on_tab_changed)
        self.tabs.add_tab("消息流", split)
        # 订阅 tab shows the same topic list (no second copy of message data)
        sub_panel = QFrame()
        sub_panel.setObjectName("Panel")
        sub_layout = QVBoxLayout(sub_panel)
        sub_layout.setContentsMargins(10, 8, 10, 8)
        sub_layout.setSpacing(4)
        sub_title = QLabel("订阅主题")
        sub_title.setObjectName("SectionTitle")
        sub_hint = QLabel("订阅列表来自 broker 的 SUBACK；取消订阅会立即反映在这里，不保留已收载荷。")
        sub_hint.setObjectName("MetaLabel")
        sub_hint.setWordWrap(True)
        sub_layout.addWidget(sub_title)
        sub_layout.addWidget(self.topic_list, 1)
        sub_layout.addWidget(sub_hint)
        self.tabs.add_tab("订阅", sub_panel)

        boundary = QLabel("原始字节不改写；导出保留顺序；证据保留 24h / 500MB。")
        boundary.setObjectName("MetaLabel")
        boundary.setWordWrap(True)
        self.evidence_table = RecordTable()
        self.evidence_table.set_columns(
            [
                {"key": "time", "label": "时间", "width": 92},
                {"key": "dir", "label": "向", "width": 40},
                {"key": "topic", "label": "主题", "width": 150},
                {"key": "digest", "label": "证据摘要"},
            ]
        )
        self._evidence_rows: list[dict] = []
        self.evidence_table.set_rows([], empty_title="还没有链路证据", empty_detail="收发后，消息会按原顺序出现在这里。")
        self.tabs.add_tab("链路证据", boundary, stretch=0)
        self.tabs.add_tab("链路证据", self.evidence_table)

        # publish console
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
        self.subscribed_topics_label = QLabel()
        self.subscribed_topics_label.setObjectName("MetaLabel")
        self.subscribed_topics_label.setWordWrap(True)
        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.hide()

        self.context_widget = _MqttClientContext()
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

    def _apply_state(self, snapshot: MqttClientSessionSnapshot) -> None:
        state = snapshot.connection_state
        if state == ConnectionState.CONNECTED:
            page_state, link_state, link_text = "normal", "normal", "已连接"
        elif state in {ConnectionState.CONNECTING, ConnectionState.STOPPING}:
            page_state, link_state, link_text = "waiting", "waiting", "连接中"
        elif state == ConnectionState.ERROR:
            page_state, link_state, link_text = "fault", "fault", "连接异常"
        else:
            page_state, link_state, link_text = "empty", "empty", "未连接"

        self.link_bar.set_link(
            link_state,
            link_text,
            endpoint=f"{snapshot.host}:{snapshot.port}",
            params=f"订阅 {len(snapshot.subscribed_topics)}",
            metrics=f"TX {self._tx_frames:,} · RX {self._rx_frames:,}",
        )
        self.link_bar.set_action(
            "断开" if state == ConnectionState.CONNECTED else "连接",
            self.service.close_session if state == ConnectionState.CONNECTED else self.service.open_session,
        )
        self.page.header.set_state(page_state, link_text)

        if page_state == "empty":
            self.page.set_state(
                "empty",
                "还没有连接 Broker",
                "填写 Broker 地址与主题后连接；订阅后消息会出现在流表。",
                primary_text="连接",
                primary=self.service.open_session,
                secondary_text="连接配置",
                secondary=self._toggle_form,
            )
        elif page_state == "fault":
            self.page.set_state(
                "fault",
                "Broker 连接异常",
                f"{snapshot.last_error or '无法连接 Broker'} · 可重试或检查认证。",
                primary_text="重试",
                primary=self.service.open_session,
                secondary_text="复制证据",
                secondary=lambda: self._copy_evidence(snapshot),
            )
        elif page_state == "waiting":
            self.page.set_state("waiting", "正在连接 Broker", "等待握手完成。")
        else:
            self.page.set_state("normal")

        # topic tree
        self.topic_list.clear()
        for topic in snapshot.subscribed_topics:
            self.topic_list.addItem(topic)
        self.add_subscribe_hint.setVisible(not snapshot.subscribed_topics)

        self.context_widget.broker_state.setText(link_text)
        self.context_widget.broker_endpoint.setText(f"{snapshot.host}:{snapshot.port}")
        self.context_widget.sub_count.setText(f"订阅 {len(snapshot.subscribed_topics)}")
        self.evidence.set_evidence(
            total=len(self._rows),
            rendered=len(self._rows),
            retention="原始字节保留 24h / 500MB",
            errors=1 if state == ConnectionState.ERROR else 0,
        )

    def refresh(self, snapshot: MqttClientSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            self._set_text(self.host_input, snapshot.host)
            self._set_spin_value(self.port_input, snapshot.port)
            self._set_text(self.client_id_input, snapshot.client_id)
            self._set_text(self.publish_topic_input, snapshot.publish_topic)
            self._set_text(self.subscribe_topic_input, snapshot.subscribe_topic)
            self._set_combo_to_data(self.mode_combo, snapshot.send_mode.value)
            self._rebuild_presets(snapshot)
            self._set_text(self.preset_name_input, snapshot.selected_preset_name or "")
        finally:
            self._syncing_controls = False

        state_label = connection_state_text(snapshot.connection_state)
        session_label = snapshot.active_session_id[:8] if snapshot.active_session_id else "-"
        preset_label = snapshot.selected_preset_name or CURRENT_DRAFT_TEXT
        client_label = snapshot.client_id or "自动生成"
        self.status_label.setText(
            f"状态：{state_label}    会话：{session_label}\n"
            f"客户端：{client_label}    预设：{preset_label}\n"
            f"发布：{snapshot.publish_topic or '-'}    订阅：{snapshot.subscribe_topic or '-'}"
        )
        topics_text = "、".join(snapshot.subscribed_topics) if snapshot.subscribed_topics else "（无）"
        self.subscribed_topics_label.setText(topics_text)
        self.error_label.setText(snapshot.last_error or READY_TEXT)

        is_connected = snapshot.connection_state == ConnectionState.CONNECTED
        is_busy = snapshot.connection_state == ConnectionState.CONNECTING
        self.open_button.setEnabled(bool(snapshot.host) and not is_connected and not is_busy)
        self.close_button.setEnabled(
            snapshot.connection_state in {ConnectionState.CONNECTED, ConnectionState.CONNECTING, ConnectionState.ERROR}
        )
        self.subscribe_button.setEnabled(is_connected and bool(snapshot.subscribe_topic))
        self.console.send_button.setEnabled(is_connected and bool(snapshot.publish_topic))
        self.connect_action.setEnabled(bool(snapshot.host) and not is_connected and not is_busy)
        self.delete_preset_button.setEnabled(bool(snapshot.selected_preset_name))
        self._apply_state(snapshot)
        self._sync_console_from_snapshot(snapshot)

    def _sync_console_from_snapshot(self, snapshot: MqttClientSessionSnapshot) -> None:
        self._syncing_controls = True
        try:
            mode = snapshot.send_mode
            console = self.console
            if mode == MqttClientSendEncoding.HEX:
                console.set_mode("hex")
                if console.hex_editor.toPlainText() != snapshot.send_text:
                    console.hex_editor.setPlainText(snapshot.send_text)
            else:
                console.set_mode("text")
                enc = "ascii" if mode == MqttClientSendEncoding.ASCII else "utf-8"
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

    def _on_topic_clicked(self, item) -> None:
        self.service.set_subscribe_topic(item.text())

    def _on_record_selected(self, row: dict) -> None:
        self.context_widget.detail.set_detail(
            title="选中消息",
            badge=row.get("topic", ""),
            raw=row.get("raw", ""),
            pairs={"方向": row.get("dir", ""), "主题": row.get("topic", ""), "时间": row.get("time", "")},
        )

    def _copy_evidence(self, snapshot: MqttClientSessionSnapshot) -> None:
        from PySide6.QtGui import QGuiApplication

        QGuiApplication.clipboard().setText(
            f"{snapshot.host}:{snapshot.port} state={snapshot.connection_state.value} "
            f"topics={','.join(snapshot.subscribed_topics)} err={snapshot.last_error or '—'}"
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

    def _on_client_id_changed(self, text: str) -> None:
        if not self._syncing_controls:
            self.service.set_client_id(text)

    def _on_publish_topic_changed(self, text: str) -> None:
        if not self._syncing_controls:
            self.service.set_publish_topic(text)

    def _on_subscribe_topic_changed(self, text: str) -> None:
        if not self._syncing_controls:
            self.service.set_subscribe_topic(text)

    def _on_mode_changed(self) -> None:
        if self._syncing_controls:
            return
        mode = self.mode_combo.currentData()
        if mode is not None:
            self.service.set_send_mode(MqttClientSendEncoding(str(mode)))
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

    def _rebuild_presets(self, snapshot: MqttClientSessionSnapshot) -> None:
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
