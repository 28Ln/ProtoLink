from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from protolink.application.network_tools_service import NetworkToolsService, NetworkToolsSnapshot
from protolink.ui.text import READY_TEXT
from protolink.ui.widgets.p7_primitives import DetailPane, PageHeader, PageStateOverlay, PageTabs


class NetworkToolsPanel(QWidget):
    """D · 工具母版: left diagnostics list, centre results, right risk boundary.

    Read-only first: only DNS resolution and a TCP connect probe; no writes.
    """

    def __init__(self, service: NetworkToolsService) -> None:
        super().__init__()
        self.service = service
        self._syncing = False
        self._build_ui()
        self.service.subscribe(self.refresh)
        self.refresh(self.service.snapshot)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 10, 16, 12)
        outer.setSpacing(8)

        self.header = PageHeader()
        self.header.set_page(
            eyebrow="工具 · 网络诊断",
            title="网络诊断",
            subtitle="只读诊断面板，禁止任何网络或系统写入操作。",
        )
        help_button = self.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.header.add_action("刷新本地", tooltip="刷新本地网络信息", callback=self.service.refresh_local_info)
        outer.addWidget(self.header)

        self.tabs = PageTabs(("诊断", "结果", "导出"))
        outer.addWidget(self.tabs, 1)

        # compat labels
        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.notice_label = QLabel("只读诊断面板，禁止任何网络或系统写入操作。")
        self.notice_label.setObjectName("MetaLabel")
        self.notice_label.setWordWrap(True)
        self.read_only_notice = self.notice_label
        self.status_label.hide()
        self.notice_label.hide()

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(10)

        # left diagnostics
        left = QFrame()
        left.setObjectName("Panel")
        left.setFixedWidth(170)
        ll = QVBoxLayout(left)
        ll.setContentsMargins(10, 8, 10, 8)
        ll.setSpacing(4)
        module_title = QLabel("网络诊断")
        module_title.setObjectName("SectionTitle")
        lt = QLabel("诊断项")
        lt.setObjectName("SectionTitle")
        self.diag_list = QListWidget()
        self.diag_list.setObjectName("NetworkDiagList")
        for name in ("本地信息", "解析主机", "TCP 探测"):
            self.diag_list.addItem(name)
        ll.addWidget(module_title)
        ll.addWidget(lt)
        ll.addWidget(self.diag_list, 1)

        # center: controls + results
        center = QWidget()
        center_layout = QVBoxLayout(center)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(4)

        ctrl = QWidget()
        cl = QHBoxLayout(ctrl)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(6)
        self.host_input = QLineEdit()
        self.target_host_input = self.host_input
        self.host_input.setPlaceholderText("目标主机")
        self.host_input.textChanged.connect(self._on_target_host_changed)
        self.port_spin = QSpinBox()
        self.target_port_spin = self.port_spin
        self.port_spin.setRange(1, 65535)
        self.port_spin.valueChanged.connect(self._on_target_port_changed)
        self.local_info_button = QPushButton("刷新本地信息")
        self.local_info_button.clicked.connect(self.service.refresh_local_info)
        self.resolve_button = QPushButton("解析主机")
        self.resolve_button.clicked.connect(self.service.resolve_target)
        self.probe_button = QPushButton("TCP 探测")
        self.probe_button.clicked.connect(self.service.probe_tcp)
        cl.addWidget(QLabel("目标"))
        cl.addWidget(self.host_input, 1)
        cl.addWidget(QLabel("端口"))
        cl.addWidget(self.port_spin)
        cl.addWidget(self.local_info_button)
        cl.addWidget(self.resolve_button)
        cl.addWidget(self.probe_button)
        center_layout.addWidget(ctrl)

        local_title = QLabel("本地信息")
        local_title.setObjectName("SectionTitle")
        self.local_text = QTextEdit()
        self.local_text.setReadOnly(True)
        res_title = QLabel("解析结果")
        res_title.setObjectName("SectionTitle")
        self.resolve_text = QTextEdit()
        self.resolved_ips_text = self.resolve_text
        self.resolve_text.setReadOnly(True)
        self.probe_label = QLabel()
        self.probe_status_label = self.probe_label
        self.probe_label.setObjectName("MetaLabel")
        center_layout.addWidget(local_title)
        center_layout.addWidget(self.local_text, 1)
        center_layout.addWidget(res_title)
        center_layout.addWidget(self.resolve_text, 1)
        center_layout.addWidget(self.probe_label)

        body_layout.addWidget(left, 0)
        body_layout.addWidget(center, 1)
        self.tabs.add_tab("诊断", body, stretch=1)

        self.result_view = QTextEdit()
        self.result_view.setObjectName("NetworkResultView")
        self.result_view.setReadOnly(True)
        result_panel = QWidget()
        result_layout = QVBoxLayout(result_panel)
        result_layout.setContentsMargins(0, 0, 0, 0)
        result_layout.setSpacing(4)
        result_title = QLabel("只读结果快照")
        result_title.setObjectName("SectionTitle")
        result_layout.addWidget(result_title)
        result_layout.addWidget(self.result_view, 1)
        self.tabs.add_tab("结果", result_panel, stretch=1)

        export_panel = QFrame()
        export_panel.setObjectName("Panel")
        export_layout = QVBoxLayout(export_panel)
        export_layout.setContentsMargins(12, 10, 12, 10)
        export_layout.setSpacing(6)
        export_title = QLabel("导出诊断证据")
        export_title.setObjectName("SectionTitle")
        export_hint = QLabel("导出当前本地信息、解析结果与 TCP 探测摘要；不包含凭据，不写远端。")
        export_hint.setObjectName("MetaLabel")
        export_hint.setWordWrap(True)
        export_actions = QHBoxLayout()
        export_actions.setContentsMargins(0, 0, 0, 0)
        export_actions.setSpacing(6)
        self.export_button = QPushButton("导出 JSON")
        self.export_button.clicked.connect(self._export_diagnostics)
        export_actions.addWidget(self.export_button)
        export_actions.addStretch(1)
        self.export_log = QLabel("尚未导出。")
        self.export_log.setObjectName("MetaLabel")
        self.export_log.setWordWrap(True)
        export_layout.addWidget(export_title)
        export_layout.addWidget(export_hint)
        export_layout.addLayout(export_actions)
        export_layout.addWidget(self.export_log)
        export_layout.addStretch(1)
        self.tabs.add_tab("导出", export_panel, stretch=1)

        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.setWordWrap(True)
        outer.addWidget(self.error_label)

        # right rail: risk boundary + raw result
        self.net_context = QWidget()
        self.net_context.setObjectName("NetworkToolsContext")
        ctx_layout = QVBoxLayout(self.net_context)
        ctx_layout.setContentsMargins(0, 0, 0, 0)
        ctx_layout.setSpacing(8)
        self.risk_detail = DetailPane()
        self.risk_detail.title_label.setText("风险边界")
        ctx_layout.addWidget(self.risk_detail)
        card = QFrame()
        card.setObjectName("Panel")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 10, 12, 10)
        card_layout.setSpacing(3)
        ct = QLabel("只读声明")
        ct.setObjectName("SectionTitle")
        self.boundary_label = QLabel(
            "本页仅做 DNS 解析与 TCP 连接探测；不写入远端、不修改系统配置。高权限操作需另行确认。"
        )
        self.boundary_label.setObjectName("MetaLabel")
        self.boundary_label.setWordWrap(True)
        card_layout.addWidget(ct)
        card_layout.addWidget(self.boundary_label)
        ctx_layout.addWidget(card)
        ctx_layout.addStretch(1)
        self.context_widget = self.net_context

        self.state_overlay = PageStateOverlay(self, top_widget=self.header)

    def set_state(
        self,
        state: str,
        title: str = "",
        detail: str = "",
        **kwargs,
    ) -> None:
        self.state_overlay.set_state(state, title, detail, **kwargs)

    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def _export_diagnostics(self) -> None:
        snapshot = self.service.snapshot
        path, _ = QFileDialog.getSaveFileName(
            self, "导出网络诊断", str(Path.home() / "protolink-network-diagnostics.json"), "JSON (*.json)"
        )
        if not path:
            return
        payload = {
            "target_host": snapshot.target_host,
            "target_port": snapshot.target_port,
            "local_hostname": snapshot.local_hostname,
            "local_ip_addresses": list(snapshot.local_ip_addresses),
            "resolved_ip_addresses": list(snapshot.resolved_ip_addresses),
            "tcp_probe_summary": snapshot.tcp_probe_summary,
            "execution_count": snapshot.execution_count,
            "last_error": snapshot.last_error,
        }
        try:
            Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as error:
            self.export_log.setText(f"导出失败：{error}")
            return
        self.export_log.setText(f"已导出诊断证据到 {path}")

    def refresh(self, snapshot: NetworkToolsSnapshot) -> None:
        self._syncing = True
        try:
            if self.host_input.text() != snapshot.target_host:
                self.host_input.setText(snapshot.target_host)
            self.port_spin.setValue(snapshot.target_port)
        finally:
            self._syncing = False

        self.status_label.setText(f"执行次数: {snapshot.execution_count}    主机: {snapshot.local_hostname or '-'}")
        self.local_text.setPlainText("\n".join(snapshot.local_ip_addresses))
        self.resolve_text.setPlainText("\n".join(snapshot.resolved_ip_addresses))
        self.probe_label.setText(snapshot.tcp_probe_summary or "-")
        self.error_label.setText(snapshot.last_error or READY_TEXT)
        self.result_view.setPlainText(
            "\n".join(
                [
                    f"主机: {snapshot.local_hostname or '-'}",
                    f"本地地址: {', '.join(snapshot.local_ip_addresses) or '-'}",
                    f"目标: {snapshot.target_host or '-'}:{snapshot.target_port}",
                    f"解析地址: {', '.join(snapshot.resolved_ip_addresses) or '-'}",
                    f"TCP 探测: {snapshot.tcp_probe_summary or '-'}",
                    f"执行次数: {snapshot.execution_count}",
                    f"错误: {snapshot.last_error or '无'}",
                ]
            )
        )
        self._refresh_action_state(snapshot)
        self.risk_detail.set_detail(
            title="诊断结果",
            badge=snapshot.target_host or "—",
            raw=snapshot.tcp_probe_summary or "",
            pairs={
                "执行次数": str(snapshot.execution_count),
                "解析地址": ", ".join(snapshot.resolved_ip_addresses) or "—",
                "错误": snapshot.last_error or "无",
            },
        )

    def _on_target_host_changed(self) -> None:
        if self._syncing:
            return
        self.service.set_target_host(self.host_input.text())

    def _on_target_port_changed(self, value: int) -> None:
        if self._syncing:
            return
        self.service.set_target_port(value)

    def _refresh_action_state(self, snapshot: NetworkToolsSnapshot) -> None:
        has_host = bool(snapshot.target_host.strip())
        self.resolve_button.setEnabled(has_host)
        self.probe_button.setEnabled(has_host)
