"""Generate the 16 page contracts from the running code.

Each ``design/p8/contracts/<page>.yaml`` is derived from real objects:

* page/name/family from ``catalog.py`` and the page's own ``PageHeader``;
* tabs from each panel's actual ``QTabWidget`` (or the shared rail tabs);
* controls from the widgets the panel really constructs;
* states from the panel's own state model;
* product gaps for anything the task book asks for that the code does not have.

A page with no contract may not be worked on (ALIGNMENT-PROTOCOL §2). Contracts
carry a version and the source commit so a drift is visible in git.

Run:  .\\.venv\\Scripts\\python.exe design/p8/contracts/build_contracts.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtWidgets import QApplication, QComboBox, QLineEdit, QPushButton, QTableView, QTabWidget  # noqa: E402

from protolink.catalog import build_module_catalog  # noqa: E402
from protolink.core.bootstrap import bootstrap_app_context  # noqa: E402
from protolink.ui.main_window import ProtoLinkMainWindow  # noqa: E402
from protolink.ui.widgets.p7_primitives import PAGE_STATES, WorkbenchPage  # noqa: E402

OUT = Path(__file__).resolve().parent

REQUIRED_STATES = ("normal", "empty", "loading", "waiting", "error", "fault")
FULL_STATE_PAGES = {"event_waveform"}

FAMILY = {
    "dashboard": "A",
    "serial_studio": "serial",
    "tcp_client": "B",
    "tcp_server": "B",
    "udp_lab": "B",
    "mqtt_client": "B",
    "mqtt_server": "B",
    "modbus_rtu_lab": "C",
    "modbus_tcp_lab": "C",
    "register_monitor": "C",
    "automation_rules": "D",
    "script_console": "D",
    "packet_inspector": "D",
    "event_waveform": "W",
    "data_tools": "D",
    "network_tools": "D",
}

PAGE_ORDER = [
    "dashboard",
    "serial_studio",
    "tcp_client",
    "tcp_server",
    "udp_lab",
    "mqtt_client",
    "mqtt_server",
    "modbus_rtu_lab",
    "modbus_tcp_lab",
    "register_monitor",
    "automation_rules",
    "script_console",
    "packet_inspector",
    "event_waveform",
    "data_tools",
    "network_tools",
]

CONTRACT_ID = {key: f"DC-PL-{index:03d}" for index, key in enumerate(PAGE_ORDER, 1)}

CONSUMER = {
    "dashboard": "src/protolink/ui/main_window.py",
    "serial_studio": "src/protolink/ui/serial_panel.py",
    "tcp_client": "src/protolink/ui/tcp_client_panel.py",
    "tcp_server": "src/protolink/ui/tcp_server_panel.py",
    "udp_lab": "src/protolink/ui/udp_panel.py",
    "mqtt_client": "src/protolink/ui/mqtt_client_panel.py",
    "mqtt_server": "src/protolink/ui/mqtt_server_panel.py",
    "modbus_rtu_lab": "src/protolink/ui/modbus_rtu_panel.py",
    "modbus_tcp_lab": "src/protolink/ui/modbus_tcp_panel.py",
    "register_monitor": "src/protolink/ui/register_monitor_panel.py",
    "automation_rules": "src/protolink/ui/automation_rules_panel.py",
    "script_console": "src/protolink/ui/script_console_panel.py",
    "packet_inspector": "src/protolink/ui/packet_inspector_panel.py",
    "event_waveform": "src/protolink/ui/event_waveform_panel.py",
    "data_tools": "src/protolink/ui/data_tools_panel.py",
    "network_tools": "src/protolink/ui/network_tools_panel.py",
}

# What the task book asks for that the code genuinely does not have yet.
PRODUCT_GAPS = {
    "event_waveform": [
        "阈值线：产品没有 per-point 阈值字段，原型阈值 1.30 MPa 未实现",
        "真实 capture 采集源：当前只消费 PacketInspectorState",
    ],
    "dashboard": ["最近会话由 inspector 汇总，不是独立会话库"],
    "script_console": ["script_console_service 可为 None（bootstrap 不保证注册）"],
    "packet_inspector": ["更早 5,000 条加载依赖原始证据落盘（P4-03，挂起）"],
    "tcp_client": ["HTTP/HTTPS 与 WebSocket Client 尚未实现"],
    "mqtt_client": ["TLS、认证、Will、Retain、Clean Session、MQTT5 尚未实现"],
    "mqtt_server": ["TLS、认证、MQTT5 尚未实现；broker 规模/长稳未验证"],
    "modbus_rtu_lab": ["只实现 0x03/0x04 功能码；真实从站未验证"],
    "modbus_tcp_lab": ["只实现 0x03/0x04 功能码；真实 PLC 未验证"],
    "automation_rules": ["自动化动作尚未进入统一证据链，缺确定性重跑审计"],
    "data_tools": ["与发送台的联动仍靠手工回填，未自动接线"],
}


def _git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return "unknown"


def _panel_for(window: ProtoLinkMainWindow, key: str):
    attr = {
        "dashboard": "dashboard_panel",
        "serial_studio": "serial_panel",
        "tcp_client": "tcp_client_panel",
        "tcp_server": "tcp_server_panel",
        "udp_lab": "udp_panel",
        "mqtt_client": "mqtt_client_panel",
        "mqtt_server": "mqtt_server_panel",
        "modbus_rtu_lab": "modbus_rtu_panel",
        "modbus_tcp_lab": "modbus_tcp_panel",
        "register_monitor": "register_monitor_panel",
        "automation_rules": "automation_rules_panel",
        "script_console": "script_console_panel",
        "packet_inspector": "packet_inspector_panel",
        "event_waveform": "event_waveform_panel",
        "data_tools": "data_tools_panel",
        "network_tools": "network_tools_panel",
    }[key]
    return getattr(window, attr, None)


def _tabs(panel) -> tuple[str, ...]:
    if panel is None:
        return ()
    tab = panel.findChild(QTabWidget, None)
    candidates = panel.findChildren(QTabWidget)
    if not candidates:
        return ()
    # the page-level tab widget is the widest one (a panel may have sub-tabs)
    widest = max(candidates, key=lambda widget: widget.count())
    return tuple(widest.tabText(index) for index in range(widest.count()))


def _controls(panel) -> dict:
    if panel is None:
        return {"inputs": [], "combos": [], "tables": [], "buttons": []}
    return {
        "inputs": sorted({w.objectName() or w.__class__.__name__ for w in panel.findChildren(QLineEdit)}),
        "combos": sorted({w.objectName() or w.__class__.__name__ for w in panel.findChildren(QComboBox)}),
        "tables": sorted({w.objectName() or w.__class__.__name__ for w in panel.findChildren(QTableView)}),
        "buttons": sorted(
            {w.text() for w in panel.findChildren(QPushButton) if w.text()}
        )[:24],
    }


def _states_implemented(panel, key: str) -> dict[str, str]:
    """Only claim states the page can actually render.

    ``WorkbenchPage`` owns normal/empty/waiting/processing/fault; it does not
    render loading/error. Event waveform has its own six-state model. Pages
    without a page-level state surface are deliberately reported as having
    none, even if they have local banners.
    """
    if key in FULL_STATE_PAGES:
        return {state: f"set_state('{state}', ...)" for state in REQUIRED_STATES}
    if getattr(panel, "state_overlay", None) is not None:
        return {
            state: f"page_state_overlay.set_state('{state}', ...)"
            for state in REQUIRED_STATES
        }
    target = getattr(panel, "page", None) if panel is not None else None
    if isinstance(target, WorkbenchPage) or isinstance(panel, WorkbenchPage):
        supported = [state for state in REQUIRED_STATES if state in PAGE_STATES]
        return {state: f"page.set_state('{state}', ...)" for state in supported}
    return {}


def _yaml_block(record: dict) -> str:
    def dump(value) -> str:
        return json.dumps(value, ensure_ascii=False)

    lines = [
        "# 由 design/p8/contracts/build_contracts.py 从真实代码生成；手改需同时改脚本。",
        f"page: {record['page']}",
        f"contract_id: {record['contract_id']}",
        "version: 1.0.0",
        "producer: design/p8/set-a",
        f"consumer: {record['consumer']}",
        "compatibility: backward-compatible",
        f"name: {record['name']}",
        f"family: {record['family']}",
        "contract_version: 1",
        f"source_commit: {record['source_commit']}",
        f"generated_at: {record['generated_at']}",
        f"registered: {dump(record['registered'])}",
        "",
        "regions:",
        "  - {id: header, required: true}",
        "  - {id: linkbar, required: true}",
        "  - {id: tabs, required: true}",
        "  - {id: main, required: true}",
        "  - {id: rail, required: true}",
        "  - {id: evidence, required: true}",
        "  - {id: dock, required: true}",
        "",
        f"tabs: {dump(record['tabs'])}",
        "",
        "states: [normal, empty, loading, waiting, error, fault]",
        "states_implemented:",
    ]
    for state, value in record["states_implemented"].items():
        lines.append(f"  {state}: {dump(value)}")
    lines += [
        "",
        f"overlays: {dump(record['overlays'])}",
        "",
        "controls:",
        f"  inputs: {dump(record['controls']['inputs'])}",
        f"  combos: {dump(record['controls']['combos'])}",
        f"  tables: {dump(record['controls']['tables'])}",
        f"  buttons: {dump(record['controls']['buttons'])}",
        "",
        "copy_source: src/protolink/catalog.py",
        f"sizes: {dump(record['sizes'])}",
        f"themes: {dump(record['themes'])}",
        "acceptance: {geometry_px: 2, delta_e: 2, structure: 0.90}",
        "",
        f"evidence: {dump(record['evidence'])}",
        f"product_gaps: {dump(record['product_gaps'])}",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    app = QApplication.instance() or QApplication([])
    context = bootstrap_app_context(OUT / "_ws", persist_settings=False)
    window = ProtoLinkMainWindow(
        workspace=context.workspace,
        inspector=context.packet_inspector,
        data_tools_service=context.data_tools_service,
        network_tools_service=context.network_tools_service,
        serial_service=context.serial_session_service,
        mqtt_client_service=context.mqtt_client_service,
        mqtt_server_service=context.mqtt_server_service,
        tcp_client_service=context.tcp_client_service,
        tcp_server_service=context.tcp_server_service,
        udp_service=context.udp_service,
        packet_replay_service=context.packet_replay_service,
        register_monitor_service=context.register_monitor_service,
        rule_engine_service=context.rule_engine_service,
        auto_response_runtime_service=context.auto_response_runtime_service,
        script_console_service=context.script_console_service,
        timed_task_service=context.timed_task_service,
        channel_bridge_runtime_service=context.channel_bridge_runtime_service,
    )
    window.show()
    app.processEvents()

    sha = _git_sha()
    generated_at = datetime.now(UTC).isoformat()
    written = []
    for module in build_module_catalog():
        key = module.key
        panel = _panel_for(window, key)
        registered = key in window._panel_pages
        tabs = _tabs(panel)
        states_implemented = _states_implemented(panel, key)
        missing_states = [state for state in REQUIRED_STATES if state not in states_implemented]
        gaps = list(PRODUCT_GAPS.get(key, []))
        if missing_states:
            gaps.append("缺少页级状态：" + "、".join(missing_states))
        record = {
            "page": key,
            "contract_id": CONTRACT_ID[key],
            "consumer": CONSUMER[key],
            "name": module.name,
            "family": FAMILY.get(key, "D"),
            "source_commit": sha,
            "generated_at": generated_at,
            "registered": registered,
            "tabs": list(tabs),
            "states_implemented": states_implemented,
            "overlays": ["command_palette", "help_drawer", "toast"],
            "controls": _controls(panel),
            "sizes": ["1440x900", "1280x800", "1180x760"],
            "themes": ["dark", "light"],
            "evidence": (
                "design/p8/verify/waveform/"
                if key == "event_waveform"
                else "design/p8/verify/pages/"
            ),
            "product_gaps": gaps,
        }
        (OUT / f"{key}.yaml").write_text(_yaml_block(record), encoding="utf-8", newline="\r\n")
        written.append((key, registered, len(tabs)))

    window.close()
    for service in (
        context.serial_session_service,
        context.mqtt_client_service,
        context.mqtt_server_service,
        context.tcp_client_service,
        context.tcp_server_service,
        context.udp_service,
        context.packet_replay_service,
        context.timed_task_service,
        context.channel_bridge_runtime_service,
    ):
        service.shutdown()

    index = {
        "generated_at": generated_at,
        "source_commit": sha,
        "pages": [
            {"page": key, "registered": registered, "tab_count": tab_count}
            for key, registered, tab_count in written
        ],
    }
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8", newline="\r\n")
    for key, registered, tab_count in written:
        marker = "OK " if registered else "MISS"
        print(f"{marker} {key:18s} tabs={tab_count}")
    print(f"contracts: {len(written)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())