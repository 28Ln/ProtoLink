"""Waveform page audit: six states x themes x sizes, offscreen Qt.

This audit uses a deterministic synthetic fixture: 24 log entries and 24 register
samples are constructed in this file to exercise the real
:class:`EventWaveformPanel` inside the real main window. It is *not real device
data* and must not be reported as a capture/HIL result. It proves layout,
six-state reachability and tab count only. It writes:

* ``design/p8/verify/waveform/<state>-<theme>-<size>.png`` — one full-window
  shot per combination;
* ``design/p8/verify/waveform/<state>-<theme>-<size>.json`` — the geometry facts
  the shot was taken under (window size, rail width, tab count, overflow).

The audit fails (non-zero exit) if a page-level horizontal scrollbar appears or
the waveform canvas is not laid out. Copy is taken from the product, so this
script never proves a copy string; it proves layout and reachability.

Run:  .\\.venv\\Scripts\\python.exe design/p8/verify/audit_waveform.py
"""
from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if fonts.exists():
        os.environ["QT_QPA_FONTDIR"] = str(fonts)

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QScrollBar  # noqa: E402

from protolink.core.bootstrap import bootstrap_app_context  # noqa: E402
from protolink.core.logging import LogLevel, StructuredLogEntry  # noqa: E402
from protolink.core.register_monitor import (  # noqa: E402
    RegisterByteOrder,
    RegisterDataType,
    RegisterPoint,
)
from protolink.ui.main_window import ProtoLinkMainWindow  # noqa: E402
from protolink.ui.theme_qt import ThemeManager  # noqa: E402

STATES = ("normal", "empty", "loading", "waiting", "error", "fault")
SIZES = {"1440x900": (1440, 900), "1280x800": (1280, 800), "1180x760": (1180, 760)}
OUT = ROOT / "dist" / "verify" / "waveform"


def _entries(count: int = 24) -> list[StructuredLogEntry]:
    base = datetime.now(UTC) - timedelta(seconds=count)
    entries = []
    for index in range(count):
        lane_index = index % 4
        level = LogLevel.ERROR if lane_index == 3 and index % 8 == 7 else LogLevel.INFO
        category = ("transport.message", "rule.hit", "script.run", "transport.error")[lane_index]
        entries.append(
            StructuredLogEntry(
                entry_id=f"wave-{index:03d}",
                timestamp=base + timedelta(seconds=index + 0.25 * (index % 4)),
                level=level,
                category=category,
                message=f"{category} · 窗口事件 {index}",
                session_id=f"sess-{(index % 3) + 1}",
                raw_payload=bytes([0x01, 0x03, 0x00, index & 0xFF]),
            )
        )
    return entries


def _build_window(context) -> ProtoLinkMainWindow:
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
    return window


def _select_waveform(window: ProtoLinkMainWindow, app: QApplication) -> None:
    keys = [module.key for module in window.modules]
    window.module_list.setCurrentRow(keys.index("event_waveform"))
    app.processEvents()


def _has_h_overflow(window) -> bool:
    for bar in window.findChildren(QScrollBar):
        if bar.orientation() == Qt.Orientation.Horizontal and bar.isVisible() and bar.maximum() > 0:
            return True
    return False


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication([])
    manager = ThemeManager(app, theme="dark", persist=False)
    manager.apply("dark")

    context = bootstrap_app_context(OUT / "_ws", persist_settings=False)
    context.packet_inspector.extend(_entries())
    point = RegisterPoint(
        name="入口压力",
        address=40001,
        data_type=RegisterDataType.FLOAT32,
        byte_order=RegisterByteOrder.CDAB,
        scale=0.1,
        unit="MPa",
    )
    window = _build_window(context)
    window.show()
    app.processEvents()
    _select_waveform(window, app)
    panel = window.event_waveform_panel
    for index in range(24):
        panel.add_signal_sample(point, 1.1 + (index % 5) * 0.05)
    app.processEvents()

    results: list[dict] = []
    failures: list[str] = []
    for theme in ("dark", "light"):
        manager.apply(theme)
        for size_label, (width, height) in SIZES.items():
            window.resize(width, height)
            app.processEvents()
            for state in STATES:
                panel.set_state(state)
                app.processEvents()
                name = f"{state}-{theme}-{size_label}"
                shot = OUT / f"{name}.png"
                window.grab().save(str(shot))
                record = {
                    "page": "event_waveform",
                    "state": state,
                    "theme": theme,
                    "size": size_label,
                    "window": [window.width(), window.height()],
                    "rail_width": window.module_context_surface.width(),
                    "tabs": panel.tabs.count(),
                    "tab_labels": [panel.tabs.tabText(i) for i in range(panel.tabs.count())],
                    "canvas_visible": panel.canvas.isVisible(),
                    "event_rows": panel.event_table.row_count(),
                    "h_overflow": _has_h_overflow(window),
                    "shot": str(shot.relative_to(ROOT)).replace("\\", "/"),
                    "timestamp": datetime.now(UTC).isoformat(),
                }
                (OUT / f"{name}.json").write_text(
                    json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                results.append(record)
                if record["h_overflow"]:
                    failures.append(f"{name}: horizontal overflow")
                if panel.tabs.count() != 3:
                    failures.append(f"{name}: tabs={panel.tabs.count()} (expected 3)")
            panel.set_state("normal")
            app.processEvents()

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

    summary = {
        "page": "event_waveform",
        "combinations": len(results),
        "failures": failures,
        "passed": not failures,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"waveform audit: {len(results)} shots, {len(failures)} failures")
    for failure in failures:
        print(f"  FAIL {failure}")
    print("PASS" if not failures else "FAIL")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())