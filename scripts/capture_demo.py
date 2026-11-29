"""Capture demo screenshots for audit/demo/ (real offscreen Qt render).

Produces 9 key screens covering the demo script narrative. Writes a manifest
with the git commit and timestamp so the evidence is anchored to a build.

This is an offscreen render (not a hardware run); see docs/simulation-ledger.md.

Usage:
    .venv/Scripts/python.exe scripts/capture_demo.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    _fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if _fonts.exists():
        os.environ["QT_QPA_FONTDIR"] = str(_fonts)

from PySide6.QtWidgets import QApplication

from protolink.core.bootstrap import bootstrap_app_context
from protolink.ui.main_window import ProtoLinkMainWindow
from protolink.ui.qt_dispatch import QtCallbackDispatcher
from protolink.ui.theme_qt import ThemeManager

# (file, page key, theme, narrative)
SCREENS = [
    ("01-dashboard", "dashboard", "dark", "工作台总览：4 指标卡 + 最近会话 + 模块健康"),
    ("02-serial-v9", "serial_studio", "dark", "串口 v9 深度页：连接/接收/右栏帧详情"),
    ("03-tcp-client", "tcp_client", "dark", "TCP 客户端（B 类传输页）"),
    ("04-tcp-server", "tcp_server", "dark", "TCP 服务端：会话表/广播边界"),
    ("05-modbus-rtu", "modbus_rtu_lab", "dark", "Modbus RTU：请求/响应/寄存器/帧详情"),
    ("06-modbus-tcp", "modbus_tcp_lab", "dark", "Modbus TCP：MBAP/PDU 详情"),
    ("07-packet-inspector", "packet_inspector", "dark", "报文分析台：原始负载 + 解码 + 导出"),
    ("08-data-tools", "data_tools", "dark", "数据工具：编码/校验/回填发送台"),
    ("09-network-tools", "network_tools", "light", "网络诊断（亮色）：只读边界"),
]


def _pump(app, t=0.6):
    dl = time.monotonic() + t
    while time.monotonic() < dl:
        app.processEvents()
        time.sleep(0.01)


def _commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=Path(__file__).resolve().parents[1]).decode().strip()
    except Exception:
        return "unknown"


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    out = root / "audit" / "demo"
    out.mkdir(parents=True, exist_ok=True)

    temp_root = Path(tempfile.mkdtemp(prefix="protolink-demo-"))
    workspace = temp_root / "workspace"
    app = QApplication.instance() or QApplication(sys.argv)
    themes = ThemeManager(app, "dark", persist=False)
    context = bootstrap_app_context(temp_root, workspace_override=workspace, persist_settings=False, remember_workspace_override=False)
    dispatcher = QtCallbackDispatcher()
    for service in (context.serial_session_service, context.mqtt_client_service, context.mqtt_server_service,
                    context.tcp_client_service, context.tcp_server_service, context.udp_service, context.packet_replay_service):
        service.set_dispatch_scheduler(dispatcher.dispatch)
    window = ProtoLinkMainWindow(
        workspace=context.workspace, inspector=context.packet_inspector,
        data_tools_service=context.data_tools_service, network_tools_service=context.network_tools_service,
        serial_service=context.serial_session_service, mqtt_client_service=context.mqtt_client_service,
        mqtt_server_service=context.mqtt_server_service, tcp_client_service=context.tcp_client_service,
        tcp_server_service=context.tcp_server_service, udp_service=context.udp_service,
        packet_replay_service=context.packet_replay_service, register_monitor_service=context.register_monitor_service,
        rule_engine_service=context.rule_engine_service, auto_response_runtime_service=context.auto_response_runtime_service,
        script_console_service=context.script_console_service, timed_task_service=context.timed_task_service,
        channel_bridge_runtime_service=context.channel_bridge_runtime_service,
    )
    window.resize(1440, 900)
    window.show()
    _pump(app, 1.0)

    commit = _commit()
    manifest = []
    for fname, key, theme, narrative in SCREENS:
        themes.apply(theme)
        window.resize(1440, 900)
        window._select_module_by_key(key)
        _pump(app, 0.5)
        path = out / f"{fname}.png"
        window.grab().save(str(path))
        manifest.append({
            "file": f"{fname}.png", "page": key, "theme": theme, "size": "1440x900",
            "narrative": narrative, "commit": commit,
            "captured_at": datetime.now().isoformat(timespec="seconds"),
        })
        print(path)

    (out / "manifest.json").write_text(json.dumps({
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "commit": commit,
        "note": "Offscreen-rendered demo screens via real ProtoLinkMainWindow; not a hardware run. See docs/simulation-ledger.md.",
        "shots": manifest,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"manifest -> {out/'manifest.json'} ({len(manifest)} shots)")
    window.close()
    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
