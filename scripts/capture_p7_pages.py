"""Capture P7 screenshots for the 14 non-serial catalog pages.

Default (no args) writes the read-only baseline to
``design/a-ultimate-v9/p7-baseline/``. Pass ``--out`` to write P7 production
shots elsewhere (e.g. ``p7-production-shots``) and ``--pages`` to limit keys.

Usage:
    .venv/Scripts/python.exe scripts/capture_p7_pages.py
    .venv/Scripts/python.exe scripts/capture_p7_pages.py --out design/a-ultimate-v9/p7-production-shots
    .venv/Scripts/python.exe scripts/capture_p7_pages.py --pages tcp_client,udp_lab
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    font_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if font_dir.exists():
        os.environ["QT_QPA_FONTDIR"] = str(font_dir)

from PySide6.QtWidgets import QApplication

from protolink.catalog import build_module_catalog
from protolink.core.bootstrap import bootstrap_app_context
from protolink.ui.main_window import ProtoLinkMainWindow
from protolink.ui.qt_dispatch import QtCallbackDispatcher
from protolink.ui.theme_qt import ThemeManager

# The serial page is already covered by v9 production-shots; P7 covers the rest.
P7_KEYS = (
    "dashboard",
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
    "data_tools",
    "network_tools",
)

SHOTS = (
    ("dark", 1440, 900),
    ("light", 1440, 900),
    ("dark", 1280, 800),
)


def _pump(app: QApplication, timeout: float = 1.2) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.02)


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture P7 page screenshots")
    parser.add_argument("--out", default="design/a-ultimate-v9/p7-baseline", help="output directory")
    parser.add_argument("--pages", default="", help="comma-separated keys (default: all 14)")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    out = (root / args.out).resolve() if not Path(args.out).is_absolute() else Path(args.out)
    shots_dir = out / "shots"
    shots_dir.mkdir(parents=True, exist_ok=True)
    selected = [p.strip() for p in args.pages.split(",") if p.strip()] or list(P7_KEYS)

    temp_root = Path(tempfile.mkdtemp(prefix="protolink-p7-baseline-"))
    workspace = temp_root / "workspace"
    app = QApplication.instance() or QApplication(sys.argv)
    themes = ThemeManager(app, "dark", persist=False)

    context = bootstrap_app_context(
        temp_root,
        workspace_override=workspace,
        persist_settings=False,
        remember_workspace_override=False,
    )
    dispatcher = QtCallbackDispatcher()
    for service in (
        context.serial_session_service,
        context.mqtt_client_service,
        context.mqtt_server_service,
        context.tcp_client_service,
        context.tcp_server_service,
        context.udp_service,
        context.packet_replay_service,
    ):
        service.set_dispatch_scheduler(dispatcher.dispatch)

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
    window.resize(1440, 900)
    window.show()
    _pump(app)

    catalog = {module.key: module for module in build_module_catalog()}
    manifest: list[dict] = []

    for key in selected:
        if key not in catalog:
            continue
        module = catalog[key]
        note = "P7 production page"
        for theme, width, height in SHOTS:
            themes.apply(theme)
            window.resize(width, height)
            window._select_module_by_key(key)
            _pump(app)
            name = f"{key}-{theme}-{width}x{height}.png"
            path = shots_dir / name
            window.grab().save(str(path))
            manifest.append(
                {
                    "file": f"shots/{name}",
                    "page": key,
                    "name": module.name,
                    "theme": theme,
                    "state": "normal",
                    "size": f"{width}x{height}",
                    "captured_at": datetime.now().isoformat(timespec="seconds"),
                    "evidence": str(path.relative_to(root)).replace("\\", "/"),
                    "notes": note,
                }
            )
            print(path)

    manifest_doc = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "scope": f"P7 screenshots for {len(selected)} catalog pages",
        "note": "Offscreen-rendered production PySide6 pages via the real ProtoLinkMainWindow; not Chrome design mockups.",
        "pages": selected,
        "shots": manifest,
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest_doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"manifest -> {out / 'manifest.json'} ({len(manifest)} shots)")

    window.close()
    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
