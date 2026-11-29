"""Capture production screenshots of the serial workbench (v9).

Outputs to design/a-ultimate-v9/production-shots/ (does NOT overwrite v7/v8 shots)
and writes manifest.json with page / theme / state / size / evidence for each.

Shots (>=10):
  - serial-main dark/light @ 1440x900 and 1280x800           (4)
  - config dialog dark + light                               (2)
  - sequence drawer + file drawer                            (2)
  - paused state + buffered-pressure state                   (2)

Usage:
    .venv/Scripts/python.exe scripts/capture_serial_studio.py
"""

from __future__ import annotations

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

from protolink.core.bootstrap import bootstrap_app_context
from protolink.core.transport import ConnectionState, MessageDirection
from protolink.ui.main_window import ProtoLinkMainWindow
from protolink.ui.qt_dispatch import QtCallbackDispatcher
from protolink.ui.theme_qt import ThemeManager
from protolink.ui.widgets.receive_log import ReceiveRecord


def _pump(app: QApplication, predicate=None, timeout: float = 3.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.processEvents()
        if predicate is None or predicate():
            return
        time.sleep(0.02)


def _seed_traffic(panel, count: int = 18) -> None:
    from datetime import datetime as _dt

    payloads = [
        (MessageDirection.INBOUND, bytes.fromhex("01030000000A")),
        (MessageDirection.OUTBOUND, bytes.fromhex("01030000000A")),
        (MessageDirection.INBOUND, bytes.fromhex("0103020064")),
        (MessageDirection.OUTBOUND, bytes.fromhex("010600100064")),
    ]
    for i in range(count):
        direction, payload = payloads[i % len(payloads)]
        panel.receive_view.append(
            ReceiveRecord(_dt.now(), direction, payload, {"checksum": "OK" if i % 4 else "—"}, i)
        )


def main() -> int:
    out = Path(__file__).resolve().parents[1] / "design" / "a-ultimate-v9" / "production-shots"
    out.mkdir(parents=True, exist_ok=True)
    temp_root = Path(tempfile.mkdtemp(prefix="protolink-serial-shot-"))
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
    window._select_module_by_key("serial_studio")
    _pump(app)

    panel = window.serial_panel
    panel.target_combo.setEditText("loop://")
    panel.baudrate_combo.setCurrentText("9600")
    panel.console.set_mode("hex")
    panel.console.set_input_text("01 03 00 01 00 02")
    panel.console.line_ending_combo.setCurrentIndex(panel.console.line_ending_combo.findData("none"))
    panel.open_button.click()
    _pump(app, lambda: context.serial_session_service.snapshot.connection_state == ConnectionState.CONNECTED)
    _pump(app, panel.send_button.isEnabled)

    for payload in ("01 03 00 01 00 02", "01 03 00 00 00 0A", "01 06 00 10 00 64", "01 10 00 00 00 02 04 00 2A 00 2B"):
        panel.console.set_input_text(payload)
        panel.send_button.click()
        _pump(app, timeout=0.35)
    _seed_traffic(panel, 14)
    panel._select_row(3)
    _pump(app)

    manifest: list[dict] = []

    def save(widget, name: str, *, page: str, theme: str, state: str, size: str) -> None:
        path = out / name
        widget.grab().save(str(path))
        manifest.append(
            {
                "file": name,
                "page": page,
                "theme": theme,
                "state": state,
                "size": size,
                "captured_at": datetime.now().isoformat(timespec="seconds"),
                "evidence": str(path.relative_to(Path(__file__).resolve().parents[1])).replace("\\", "/"),
            }
        )
        print(path)

    # 1-4: main serial page, dark/light x 1440/1280
    for theme, sizes in (("dark", ((1440, 900), (1280, 800))), ("light", ((1440, 900), (1280, 800)))):
        themes.apply(theme)
        for width, height in sizes:
            window.resize(width, height)
            _pump(app)
            save(
                window,
                f"serial-main-{theme}-{width}x{height}.png",
                page="serial_studio",
                theme=theme,
                state="normal",
                size=f"{width}x{height}",
            )

    # 5-6: config dialog dark/light
    for theme in ("dark", "light"):
        themes.apply(theme)
        dialog = panel._config_dialog
        dialog.resize(680, 420)
        dialog.show()
        _pump(app)
        save(dialog, f"serial-config-{theme}.png", page="serial_config", theme=theme, state="dialog", size="680x420")
        dialog.close()
        _pump(app)

    # restore dark + 1440 for the drawer/state shots
    themes.apply("dark")
    window.resize(1440, 900)
    _pump(app)

    # 7: sequence drawer
    panel.console.sequence_button.setChecked(True)
    _pump(app)
    save(window, "serial-sequence-drawer-dark.png", page="serial_studio", theme="dark", state="sequence_drawer", size="1440x900")
    panel.console.sequence_button.setChecked(False)
    _pump(app)

    # 8: file drawer
    panel.console.file_button.setChecked(True)
    _pump(app)
    save(window, "serial-file-drawer-dark.png", page="serial_studio", theme="dark", state="file_drawer", size="1440x900")
    panel.console.file_button.setChecked(False)
    _pump(app)

    # 9: paused state (pause note visible)
    panel._set_paused(True)
    _pump(app)
    save(window, "serial-paused-dark.png", page="serial_studio", theme="dark", state="paused", size="1440x900")
    panel._set_paused(False)
    _pump(app)

    # 10: buffered-pressure state (>80% of a small ring)
    panel.receive_view.model.buffer.max_frames = 20
    _seed_traffic(panel, 6)
    panel._flush_stats()
    _pump(app)
    save(window, "serial-pressure-dark.png", page="serial_studio", theme="dark", state="pressure", size="1440x900")

    (out / "manifest.json").write_text(
        json.dumps({"generated_at": datetime.now().isoformat(timespec="seconds"), "shots": manifest}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"manifest -> {out / 'manifest.json'} ({len(manifest)} shots)")

    context.serial_session_service.shutdown()
    window.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
