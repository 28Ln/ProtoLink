from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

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

from protolink.application.packet_replay_service import PacketReplayExecutionService, PacketReplayExecutionSnapshot
from protolink.application.register_monitor_service import RegisterMonitorService, RegisterMonitorSnapshot
from protolink.application.tcp_client_service import TcpClientSessionService, TcpClientSessionSnapshot
from protolink.core.device_scan import build_modbus_tcp_probe_request
from protolink.core.import_export import ArtifactKind, build_export_bundle_plan, materialize_export_bundle_from_file, sanitize_artifact_name
from protolink.core.logging import render_payload_hex
from protolink.core.modbus_tcp_parser import parse_modbus_tcp_frame, render_modbus_tcp_result
from protolink.core.packet_inspector import PacketInspectorState
from protolink.core.packet_replay import PacketReplayPlan, PacketReplayStep, ReplayDirection, default_packet_replay_path, save_packet_replay_plan
from protolink.core.register_monitor import RegisterByteOrder, RegisterDataType
from protolink.core.transport import ConnectionState, TransportKind
from protolink.core.workspace import WorkspaceLayout
from protolink.ui.text import READY_TEXT, connection_state_text, register_byte_order_text, register_data_type_text
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EvidenceStrip,
    FormDrawer,
    LinkBar,
    PageTabs,
    RecordTable,
    WorkbenchPage,
)


def _mbap_pairs(payload: bytes) -> dict[str, str]:
    if len(payload) < 7:
        return {}
    transaction = int.from_bytes(payload[0:2], "big")
    protocol = int.from_bytes(payload[2:4], "big")
    length = int.from_bytes(payload[4:6], "big")
    unit = payload[6]
    pdu = payload[7:]
    return {
        "事务 ID": f"0x{transaction:04X}",
        "协议": f"0x{protocol:04X}",
        "长度": str(length),
        "单元": str(unit),
        "PDU": render_payload_hex(pdu),
    }


class _ModbusTcpContext(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("ModbusTcpContext")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        link_card = QFrame()
        link_card.setObjectName("Panel")
        ll = QVBoxLayout(link_card)
        ll.setContentsMargins(12, 10, 12, 10)
        ll.setSpacing(3)
        lt = QLabel("链路")
        lt.setObjectName("SectionTitle")
        self.link_label = QLabel("TCP：未连接")
        self.link_label.setObjectName("ContextValue")
        self.monitor_label = QLabel("寄存器监控：—")
        self.monitor_label.setObjectName("ContextKey")
        self.monitor_label.setWordWrap(True)
        ll.addWidget(lt)
        ll.addWidget(self.link_label)
        ll.addWidget(self.monitor_label)
        layout.addWidget(link_card)

        self.detail = DetailPane()
        self.detail.title_label.setText("MBAP / PDU")
        layout.addWidget(self.detail)

        log_card = QFrame()
        log_card.setObjectName("Panel")
        lgl = QVBoxLayout(log_card)
        lgl.setContentsMargins(12, 10, 12, 10)
        lgl.setSpacing(3)
        lgt = QLabel("证据日志")
        lgt.setObjectName("SectionTitle")
        self.log_label = QLabel("还没有事件。")
        self.log_label.setObjectName("ContextEventList")
        self.log_label.setWordWrap(True)
        lgl.addWidget(lgt)
        lgl.addWidget(self.log_label)
        layout.addWidget(log_card)
        layout.addStretch(1)


class ModbusTcpLabPanel(QWidget):
    """C · 协议调试母版 for Modbus TCP: request assembly + MBAP/PDU detail,
    response/register table, request history, right rail frame detail."""

    def __init__(
        self,
        tcp_client_service: TcpClientSessionService,
        register_monitor_service: RegisterMonitorService,
        inspector: PacketInspectorState,
        *,
        replay_service: PacketReplayExecutionService | None = None,
        workspace: WorkspaceLayout | None = None,
    ) -> None:
        super().__init__()
        self.tcp_client_service = tcp_client_service
        self.register_monitor_service = register_monitor_service
        self.inspector = inspector
        self.replay_service = replay_service
        self.workspace = workspace
        self._last_action_text = READY_TEXT
        self._last_success_text = "尚无成功响应"
        self._log_lines: list[str] = []
        self._build_ui()
        self.tcp_client_service.subscribe(self._refresh_tcp_state)
        self.register_monitor_service.subscribe(self._refresh_monitor_state)
        self.inspector.subscribe(self._refresh_decode_preview)
        if self.replay_service is not None:
            self.replay_service.subscribe(self._on_replay_snapshot)
        self._refresh_request_preview()
        self._refresh_tcp_state(self.tcp_client_service.snapshot)
        self._refresh_monitor_state(self.register_monitor_service.snapshot)
        self._refresh_decode_preview()
        if self.replay_service is None or self.workspace is None:
            self._set_replay_controls_enabled(False)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.page = WorkbenchPage()
        self.page.set_side_visible(False)
        self.page.header.set_page(
            eyebrow="协议调试 · Modbus TCP",
            title="Modbus TCP 调试台",
            subtitle="请求组装 → 响应寄存器 → 请求历史同屏；右栏显示 MBAP/PDU。",
        )
        help_button = self.page.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.page.header.add_action("请求配置", tooltip="展开请求组装", callback=self._toggle_request)

        self.link_bar = LinkBar()
        self.page.add_main(self.link_bar, 0)

        self.tabs = PageTabs(("响应寄存器", "请求历史", "帧证据"))
        self.page.add_main(self.tabs, 1)

        self.request_drawer = FormDrawer()
        self.request_drawer.set_title("请求组装", "事务 / 从站 / 功能 / 起始 / 数量 / 超时")
        self.transaction_id_spin = QSpinBox()
        self.transaction_id_spin.setRange(0, 65535)
        self.transaction_id_spin.setValue(1)
        self.transaction_id_spin.valueChanged.connect(self._refresh_request_preview)
        self.unit_id_spin = QSpinBox()
        self.unit_id_spin.setRange(0, 247)
        self.unit_id_spin.setValue(1)
        self.unit_id_spin.valueChanged.connect(self._refresh_request_preview)
        self.function_combo = QComboBox()
        self.function_combo.addItem("读保持寄存器 (0x03)", 0x03)
        self.function_combo.addItem("读输入寄存器 (0x04)", 0x04)
        self.function_combo.currentIndexChanged.connect(self._refresh_request_preview)
        self.start_address_spin = QSpinBox()
        self.start_address_spin.setRange(0, 65535)
        self.start_address_spin.valueChanged.connect(self._refresh_request_preview)
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 125)
        self.quantity_spin.setValue(2)
        self.quantity_spin.valueChanged.connect(self._refresh_request_preview)
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(10, 60_000)
        self.timeout_spin.setValue(500)
        self.timeout_spin.setSuffix(" ms")
        self.send_request_button = QPushButton("发送 TCP 请求")
        self.send_request_button.clicked.connect(self._on_send_request)
        self.request_drawer.add_field("txn", "事务号", self.transaction_id_spin)
        self.request_drawer.add_field("unit", "从站地址", self.unit_id_spin)
        self.request_drawer.add_field("func", "功能码", self.function_combo)
        self.request_drawer.add_field("start", "起始地址", self.start_address_spin)
        self.request_drawer.add_field("qty", "数量", self.quantity_spin)
        self.request_drawer.add_field("send", "操作", self.send_request_button)
        self.request_drawer.setVisible(False)
        self.tabs.add_tab("请求历史", self.request_drawer, stretch=0)

        # point tool row
        self.point_name_input = QLineEdit()
        self.point_name_input.setPlaceholderText("寄存器点位名称")
        self.data_type_combo = QComboBox()
        for data_type in RegisterDataType:
            self.data_type_combo.addItem(register_data_type_text(data_type), data_type)
        self.byte_order_combo = QComboBox()
        for byte_order in RegisterByteOrder:
            self.byte_order_combo.addItem(register_byte_order_text(byte_order), byte_order)
        self.scale_input = QLineEdit("1.0")
        self.offset_input = QLineEdit("0.0")
        self.unit_input = QLineEdit()
        self.unit_input.setPlaceholderText("单位")
        self.apply_point_button = QPushButton("在起始地址保存点位")
        self.apply_point_button.clicked.connect(self._on_apply_point)
        self.point_row = QWidget()
        point_layout = QHBoxLayout(self.point_row)
        point_layout.setContentsMargins(0, 0, 0, 0)
        point_layout.setSpacing(5)
        point_layout.addWidget(QLabel("点位"))
        point_layout.addWidget(self.point_name_input)
        point_layout.addWidget(self.data_type_combo)
        point_layout.addWidget(self.byte_order_combo)
        point_layout.addWidget(QLabel("缩放"))
        point_layout.addWidget(self.scale_input)
        point_layout.addWidget(QLabel("偏移"))
        point_layout.addWidget(self.offset_input)
        point_layout.addWidget(self.apply_point_button)
        self.tabs.add_tab("响应寄存器", self.point_row, stretch=0)

        resp_title = QLabel("响应寄存器")
        resp_title.setObjectName("SectionTitle")
        self.tabs.add_tab("响应寄存器", resp_title, stretch=0)
        self.response_table = RecordTable()
        self.response_table.set_columns(
            [
                {"key": "addr", "label": "地址", "width": 90},
                {"key": "name", "label": "名称", "width": 140},
                {"key": "raw", "label": "原始字节"},
                {"key": "decoded", "label": "解释", "width": 140},
                {"key": "status", "label": "状态", "width": 70},
            ]
        )
        self.response_table.record_selected.connect(self._on_register_selected)
        self.tabs.add_tab("响应寄存器", self.response_table, stretch=1)

        hist_title = QLabel("请求历史")
        hist_title.setObjectName("SectionTitle")
        self.tabs.add_tab("请求历史", hist_title, stretch=0)
        self.history_table = RecordTable()
        self.history_table.set_columns(
            [{"key": "time", "label": "时间", "width": 92}, {"key": "request", "label": "请求字节"}]
        )
        self.history_table.setFixedHeight(88)
        self._history_rows: list[dict] = []
        self.tabs.add_tab("请求历史", self.history_table, stretch=0)

        from PySide6.QtWidgets import QSplitter, QTextEdit

        self.request_preview = QTextEdit()
        self.request_preview.setReadOnly(True)
        self.request_preview.hide()
        self.decode_preview = QTextEdit()
        self.decode_preview.setReadOnly(True)
        self.decode_preview.hide()
        self.monitor_summary_label = QLabel()
        self.monitor_summary_label.setObjectName("MetaLabel")
        self.monitor_summary_label.hide()
        self.workflow_hint = QLabel(
            "使用建议：通过当前 TCP 客户端发送请求，先核对原始字节，再导出回放计划和抓包，并用下方点位持续观察 Modbus TCP 的返回值。"
        )
        self.workflow_hint.setObjectName("MetaLabel")
        self.workflow_hint.hide()
        self.preview_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.preview_splitter.addWidget(self.request_preview)
        self.preview_splitter.addWidget(self.decode_preview)
        self.preview_splitter.hide()

        # compat: connection chip exists in old tests only by attribute access? keep chip
        from protolink.ui.widgets.state_chip import StateChip

        self.connection_chip = StateChip("OFFLINE", "empty")
        self.connection_chip.hide()

        self.replay_plan_name_input = QLineEdit("modbus-tcp-request")
        self.replay_file_input = QLineEdit()
        self.replay_file_input.setPlaceholderText("回放计划路径")
        self.replay_file_input.setReadOnly(True)
        self.export_replay_button = QPushButton("导出当前请求回放")
        self.export_replay_button.clicked.connect(self._on_export_replay_plan)
        self.run_replay_button = QPushButton("运行已保存回放")
        self.run_replay_button.clicked.connect(self._on_run_replay)
        self.export_capture_bundle_button = QPushButton("导出抓包")
        self.export_capture_bundle_button.clicked.connect(self._on_export_capture_bundle)
        self.replay_status_label = QLabel("回放：空闲。")
        self.replay_status_label.setObjectName("MetaLabel")
        self.replay_status_label.setWordWrap(True)
        self.replay_controls = QWidget()
        rc = QHBoxLayout(self.replay_controls)
        rc.setContentsMargins(0, 0, 0, 0)
        rc.setSpacing(6)
        rc.addWidget(self.replay_plan_name_input)
        rc.addWidget(self.export_replay_button)
        rc.addWidget(self.run_replay_button)
        rc.addWidget(self.export_capture_bundle_button)
        self.replay_controls.hide()
        self.tabs.add_tab("帧证据", self.replay_controls, stretch=0)
        self.tabs.add_tab("帧证据", self.replay_status_label, stretch=0)

        self.evidence = EvidenceStrip()
        self.page.set_evidence(self.evidence)

        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.status_label.setWordWrap(True)
        self.status_label.hide()
        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.setWordWrap(True)
        self.error_label.hide()

        self.context_widget = _ModbusTcpContext()
        outer.addWidget(self.page)

    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def _toggle_request(self) -> None:
        visible = not self.request_drawer.isVisible()
        self.request_drawer.setVisible(visible)
        self.replay_controls.setVisible(visible)
        if visible:
            self.tabs.set_current("请求历史")

    # ------------------------------------------------------------------ state
    def _apply_state(self, snapshot: TcpClientSessionSnapshot) -> None:
        state = snapshot.connection_state
        if state == ConnectionState.CONNECTED:
            page_state, link_state, link_text = "normal", "normal", "已连接"
        elif state in {ConnectionState.CONNECTING, ConnectionState.STOPPING}:
            page_state, link_state, link_text = "waiting", "waiting", "连接中"
        elif state == ConnectionState.ERROR:
            page_state, link_state, link_text = "fault", "fault", "链路异常"
        else:
            page_state, link_state, link_text = "empty", "empty", "未连接"

        self.link_bar.set_link(
            link_state,
            link_text,
            endpoint=f"{snapshot.host}:{snapshot.port}",
            params="Modbus TCP",
            metrics=f"事务 0x{self.transaction_id_spin.value():04X}",
        )
        self.context_widget.link_label.setText(f"TCP：{link_text} · {snapshot.host}:{snapshot.port}")

        if page_state == "empty":
            self.page.set_state(
                "empty",
                "还没有连接 TCP 目标",
                "连接 TCP 客户端后即可组装并发送 Modbus TCP 请求；MBAP 头保留原始字节。",
                primary_text="请求配置",
                primary=self._toggle_request,
                secondary_text="刷新",
                secondary=self._refresh_request_preview,
            )
        elif page_state == "fault":
            self.page.set_state(
                "fault",
                "链路异常",
                f"{snapshot.last_error or 'TCP 链路异常'} · 可重试或改选目标。",
                primary_text="请求配置",
                primary=self._toggle_request,
                secondary_text="复制证据",
                secondary=lambda: self._copy_evidence(),
            )
        elif page_state == "waiting":
            self.page.set_state("waiting", "正在连接 TCP 目标", "等待会话建立。")
        else:
            self.page.set_state("normal")

    def _refresh_tcp_state(self, snapshot: TcpClientSessionSnapshot) -> None:
        state_label = connection_state_text(snapshot.connection_state)
        session_label = snapshot.active_session_id[:8] if snapshot.active_session_id else "-"
        target_label = f"{snapshot.host}:{snapshot.port}"
        self.register_monitor_service.set_live_scope(
            transport_kind=TransportKind.TCP_CLIENT.value if snapshot.connection_state == ConnectionState.CONNECTED else None,
            session_id=snapshot.active_session_id if snapshot.connection_state == ConnectionState.CONNECTED else None,
        )
        self.status_label.setText(f"TCP 客户端：{state_label}    目标：{target_label}    会话：{session_label}")
        self.send_request_button.setEnabled(snapshot.connection_state == ConnectionState.CONNECTED)
        self.run_replay_button.setEnabled(
            snapshot.connection_state == ConnectionState.CONNECTED
            and bool(self.replay_file_input.text().strip())
            and self.replay_service is not None
        )
        self._apply_state(snapshot)
        self._refresh_error_label(snapshot.last_error)

    def _refresh_monitor_state(self, snapshot: RegisterMonitorSnapshot) -> None:
        selected_point = snapshot.selected_point_name or "-"
        decoded_value = snapshot.decoded_value or "-"
        source = snapshot.last_live_source or "-"
        self.monitor_summary_label.setText(f"寄存器监控：点位={selected_point}    来源={source}    解码={decoded_value}")
        self.context_widget.monitor_label.setText(f"寄存器监控：{selected_point} · 解码 {decoded_value}")
        rows = []
        for name in snapshot.point_names:
            decoded = snapshot.decoded_value if name == snapshot.selected_point_name else "—"
            rows.append({"addr": "—", "name": name, "raw": snapshot.register_words_text or "—", "decoded": decoded, "status": "OK"})
        if rows:
            self.response_table.set_rows(rows)
        else:
            self.response_table.set_empty(True, "暂无寄存器点位", "在请求配置中保存点位，或发送一次请求后查看响应。")
        self.evidence.set_evidence(
            total=len(snapshot.point_names),
            rendered=len(rows),
            retention="原始字节保留 24h / 500MB",
            note=snapshot.last_live_source or "",
        )
        self._refresh_error_label(snapshot.last_error)

    def _refresh_decode_preview(self) -> None:
        text = self.inspector.selected_protocol_decode_text()
        self.decode_preview.setPlainText(text)

    def _refresh_request_preview(self) -> None:
        payload = self._build_request_payload()
        self.request_preview.setPlainText(
            "\n".join((render_payload_hex(payload), "", render_modbus_tcp_result(parse_modbus_tcp_frame(payload))))
        )
        self.context_widget.detail.set_detail(
            title="MBAP / PDU",
            badge=f"{len(payload)} B",
            raw=render_payload_hex(payload),
            pairs=_mbap_pairs(payload),
        )

    def _refresh_error_label(self, latest_error: str | None) -> None:
        if latest_error:
            self.error_label.setText(latest_error)
            self._push_log(latest_error)
            return
        self.error_label.setText(self._last_action_text or READY_TEXT)

    def _push_log(self, text: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self._log_lines.insert(0, f"{stamp}  {text}")
        self._log_lines = self._log_lines[:6]
        self.context_widget.log_label.setText("\n".join(self._log_lines) or "还没有事件。")

    def _copy_evidence(self) -> None:
        from PySide6.QtGui import QGuiApplication

        snap = self.tcp_client_service.snapshot
        QGuiApplication.clipboard().setText(
            f"tcp={snap.host}:{snap.port} state={snap.connection_state.value} err={snap.last_error or '—'}"
        )

    def _on_register_selected(self, row: dict) -> None:
        self.context_widget.detail.set_detail(
            title="寄存器",
            badge=row.get("name", ""),
            raw=row.get("raw", ""),
            pairs={"地址": row.get("addr", ""), "解释": row.get("decoded", ""), "状态": row.get("status", "")},
        )

    def _on_send_request(self) -> None:
        payload = self._build_request_payload()
        function_code = self._current_function_code()
        self.register_monitor_service.set_live_scope(
            transport_kind=TransportKind.TCP_CLIENT.value,
            session_id=self.tcp_client_service.snapshot.active_session_id,
        )
        self.tcp_client_service.send_replay_payload(
            payload,
            {
                "source": "modbus_tcp_lab",
                "protocol": "modbus_tcp",
                "transaction_id": str(self.transaction_id_spin.value()),
                "unit_id": str(self.unit_id_spin.value()),
                "function_code": f"0x{function_code:02X}",
                "start_address": str(self.start_address_spin.value()),
                "quantity": str(self.quantity_spin.value()),
            },
        )
        self._last_action_text = (
            f"已发送 Modbus TCP 请求：事务={self.transaction_id_spin.value()} "
            f"从站={self.unit_id_spin.value()} 功能=0x{function_code:02X} "
            f"起始={self.start_address_spin.value()} 数量={self.quantity_spin.value()}"
        )
        self._history_rows.insert(0, {"time": datetime.now().strftime("%H:%M:%S"), "request": render_payload_hex(payload)})
        self._history_rows = self._history_rows[:50]
        self.history_table.set_rows(self._history_rows)
        self._push_log(self._last_action_text)
        self._refresh_error_label(self.tcp_client_service.snapshot.last_error)

    def _on_apply_point(self) -> None:
        point_name = " ".join(self.point_name_input.text().strip().split())
        if not point_name:
            point_name = f"MTCP {self.start_address_spin.value()}"
            self.point_name_input.setText(point_name)
        data_type = self.data_type_combo.currentData()
        byte_order = self.byte_order_combo.currentData()
        if not isinstance(data_type, RegisterDataType):
            data_type = RegisterDataType(str(data_type))
        if not isinstance(byte_order, RegisterByteOrder):
            byte_order = RegisterByteOrder(str(byte_order))
        self.register_monitor_service.upsert_point(
            name=point_name,
            address=self.start_address_spin.value(),
            data_type=data_type,
            byte_order=byte_order,
            scale=self.scale_input.text(),
            offset=self.offset_input.text(),
            unit=self.unit_input.text(),
        )
        self._last_action_text = f"已在地址 {self.start_address_spin.value()} 为 TCP 监控保存点位 '{point_name}'。"
        self._push_log(self._last_action_text)
        self._refresh_error_label(self.register_monitor_service.snapshot.last_error)

    # -------------------------------------------------------- replay / export
    def _on_export_replay_plan(self) -> None:
        if self.workspace is None:
            self.replay_status_label.setText("导出回放需要一个工作空间。")
            return
        plan_name = sanitize_artifact_name(self.replay_plan_name_input.text().strip() or "modbus-tcp-request")
        payload = self._build_request_payload()
        function_code = self._current_function_code()
        plan = PacketReplayPlan(
            name=plan_name,
            created_at=datetime.now(UTC),
            steps=(
                PacketReplayStep(
                    delay_ms=0,
                    payload=payload,
                    direction=ReplayDirection.OUTBOUND,
                    transport_kind=TransportKind.TCP_CLIENT.value,
                    metadata={
                        "source": "modbus_tcp_lab",
                        "protocol": "modbus_tcp",
                        "transaction_id": str(self.transaction_id_spin.value()),
                        "unit_id": str(self.unit_id_spin.value()),
                        "function_code": f"0x{function_code:02X}",
                        "start_address": str(self.start_address_spin.value()),
                        "quantity": str(self.quantity_spin.value()),
                    },
                    source_message="Modbus TCP 调试台导出的请求",
                ),
            ),
        )
        plan_path = default_packet_replay_path(self.workspace.captures, plan.name, created_at=plan.created_at)
        save_packet_replay_plan(plan_path, plan)
        self.replay_file_input.setText(str(plan_path))
        self.replay_status_label.setText(f"已导出回放计划：{plan_path.name}")
        self.run_replay_button.setEnabled(self.tcp_client_service.snapshot.connection_state == ConnectionState.CONNECTED)
        self.export_capture_bundle_button.setEnabled(self.workspace is not None)

    def _on_run_replay(self) -> None:
        if self.replay_service is None:
            self.replay_status_label.setText("回放服务不可用。")
            return
        replay_path = self.replay_file_input.text().strip()
        if not replay_path:
            self.replay_status_label.setText("运行前请先导出或选择一个回放计划。")
            return
        try:
            self.replay_service.execute_saved_plan(replay_path, TransportKind.TCP_CLIENT)
        except Exception as exc:
            self.replay_status_label.setText(f"回放启动失败：{exc}")

    def _on_export_capture_bundle(self) -> None:
        if self.workspace is None:
            self.replay_status_label.setText("导出抓包需要一个工作空间。")
            return
        replay_path_text = self.replay_file_input.text().strip()
        if not replay_path_text:
            self.replay_status_label.setText("打包抓包前请先导出一个回放计划。")
            return
        replay_path = Path(replay_path_text)
        plan_name = sanitize_artifact_name(self.replay_plan_name_input.text().strip() or replay_path.stem)
        plan = build_export_bundle_plan(self.workspace, ArtifactKind.CAPTURE, plan_name, replay_path.suffix or ".json")
        try:
            manifest = materialize_export_bundle_from_file(plan, replay_path)
        except Exception as exc:
            self.replay_status_label.setText(f"抓包导出失败：{exc}")
            return
        self.replay_status_label.setText(f"抓包已导出：{plan.bundle_dir.name} -> {manifest['payload_file']}")

    def _on_replay_snapshot(self, snapshot: PacketReplayExecutionSnapshot) -> None:
        if snapshot.target_kind not in {None, TransportKind.TCP_CLIENT}:
            return
        if snapshot.running:
            self.replay_status_label.setText(
                f"回放运行中：{snapshot.dispatched_steps}/{snapshot.total_steps}    计划={snapshot.plan_name or '-'}"
            )
            self._set_replay_controls_enabled(False)
            return
        self._set_replay_controls_enabled(True)
        if snapshot.last_error:
            self.replay_status_label.setText(f"回放出错：{snapshot.last_error}")
            return
        if snapshot.plan_name and snapshot.dispatched_steps >= snapshot.total_steps and snapshot.total_steps > 0:
            self.replay_status_label.setText(
                f"回放完成：{snapshot.plan_name}    {snapshot.dispatched_steps}/{snapshot.total_steps}"
            )
            return
        if self.replay_service is not None:
            self.replay_status_label.setText("回放：空闲。")

    def _set_replay_controls_enabled(self, enabled: bool) -> None:
        has_workspace = self.workspace is not None
        self.replay_plan_name_input.setEnabled(enabled and has_workspace)
        self.export_replay_button.setEnabled(enabled and has_workspace)
        self.export_capture_bundle_button.setEnabled(enabled and has_workspace and bool(self.replay_file_input.text().strip()))
        self.run_replay_button.setEnabled(
            enabled
            and self.replay_service is not None
            and self.tcp_client_service.snapshot.connection_state == ConnectionState.CONNECTED
            and bool(self.replay_file_input.text().strip())
        )

    def _build_request_payload(self) -> bytes:
        return build_modbus_tcp_probe_request(
            transaction_id=self.transaction_id_spin.value(),
            unit_id=self.unit_id_spin.value(),
            function_code=self._current_function_code(),
            start_address=self.start_address_spin.value(),
            quantity=self.quantity_spin.value(),
        )

    def _current_function_code(self) -> int:
        data = self.function_combo.currentData()
        return int(data if data is not None else 0x03)
