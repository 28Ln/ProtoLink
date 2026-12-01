"""Production page matrix: every catalog page, 2 themes x 3 sizes, offscreen Qt.

This is the PR-6 baseline, not a claim of pixel equality. It records what the
real main window actually lays out so the geometry diff can be built on facts:

* one full-window PNG per page/theme/size;
* one JSON with the page's key-widget geometry, visible tab strips and overflow;
* a summary that fails on horizontal overflow or an unreachable page.

Run:  .\\.venv\\Scripts\\python.exe design/p8/verify/audit_pages.py
"""
from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if fonts.exists():
        os.environ["QT_QPA_FONTDIR"] = str(fonts)

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QScrollArea, QTabWidget, QWidget  # noqa: E402

from protolink.core.bootstrap import bootstrap_app_context  # noqa: E402
from protolink.ui.main_window import ProtoLinkMainWindow  # noqa: E402
from protolink.ui.theme_qt import ThemeManager  # noqa: E402

SIZES = {"1440x900": (1440, 900), "1280x800": (1280, 800), "1180x760": (1180, 760)}
OUT = ROOT / "design" / "p8" / "verify" / "pages"


def _build_window(context) -> ProtoLinkMainWindow:
    return ProtoLinkMainWindow(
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


def _has_h_overflow(window: QWidget) -> bool:
    """Page-level overflow only.

    Table/text horizontal scrollbars are scoped and expected; the contract is
    that the page host itself does not scroll sideways at 1440/1280.
    """
    scroll = window.findChild(QScrollArea, "PanelScrollArea")
    if scroll is None:
        return False
    bar = scroll.horizontalScrollBar()
    return bar.isVisible() and bar.maximum() > 0


def _key_widgets(panel: QWidget) -> list[dict[str, object]]:
    """Stable geometry for named controls; unnamed layout filler is skipped."""
    records: list[dict[str, object]] = []
    for widget in [panel, *panel.findChildren(QWidget)]:
        name = widget.objectName()
        if not name:
            continue
        rect = widget.geometry()
        records.append(
            {
                "class": type(widget).__name__,
                "objectName": name,
                "x": rect.x(),
                "y": rect.y(),
                "w": rect.width(),
                "h": rect.height(),
                "visible": widget.isVisible(),
                "text": getattr(widget, "text", lambda: "")()
                if callable(getattr(widget, "text", None))
                else "",
            }
        )
    return records


def _tab_records(panel: QWidget) -> list[dict[str, object]]:
    records = []
    for tabs in panel.findChildren(QTabWidget):
        records.append(
            {
                "objectName": tabs.objectName(),
                "count": tabs.count(),
                "labels": [tabs.tabText(index) for index in range(tabs.count())],
                "current": tabs.currentIndex(),
                "visible": tabs.isVisible(),
            }
        )
    return records


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication([])
    manager = ThemeManager(app, theme="dark", persist=False)

    context = bootstrap_app_context(OUT / "_ws", persist_settings=False)
    window = _build_window(context)
    window.show()
    app.processEvents()

    keys = [module.key for module in window.modules]
    results: list[dict[str, object]] = []
    failures: list[str] = []
    warnings: list[str] = []

    for theme in ("dark", "light"):
        manager.apply(theme)
        for size_label, (width, height) in SIZES.items():
            window.resize(width, height)
            app.processEvents()
            for key in keys:
                window.module_list.setCurrentRow(keys.index(key))
                app.processEvents()
                panel = window._panel_pages.get(key)
                if panel is None:
                    failures.append(f"{key}-{theme}-{size_label}: no panel")
                    continue
                for target in (getattr(panel, "page", None), panel):
                    setter = getattr(target, "set_state", None)
                    if callable(setter):
                        try:
                            setter("normal")
                        except TypeError:
                            pass
                app.processEvents()

                name = f"{key}-{theme}-{size_label}"
                shot = OUT / f"{name}.png"
                window.grab().save(str(shot))
                overflow = _has_h_overflow(window)
                record = {
                    "page": key,
                    "theme": theme,
                    "size": size_label,
                    "window": [window.width(), window.height()],
                    "shell": {
                        "sidebar": window._sidebar.width(),
                        "titlebar": window.title_bar.height(),
                        "rail": window.module_context_surface.width(),
                        "dock": window.packet_console_dock.height(),
                        "splitter": list(window.content_splitter.sizes()),
                    },
                    "rail_width": window.module_context_surface.width(),
                    "panel_visible": panel.isVisible(),
                    "panel_geometry": [
                        panel.x(), panel.y(), panel.width(), panel.height()
                    ],
                    "tabs": _tab_records(panel),
                    "h_overflow": overflow,
                    "widgets": _key_widgets(panel),
                    "shot": str(shot.relative_to(ROOT)).replace("\\", "/"),
                    "timestamp": datetime.now(UTC).isoformat(),
                }
                (OUT / f"{name}.json").write_text(
                    json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                results.append(record)
                if overflow:
                    message = f"{name}: horizontal overflow"
                    if size_label in {"1440x900", "1280x800"}:
                        failures.append(message)
                    else:
                        warnings.append(message)
                if not panel.isVisible():
                    failures.append(f"{name}: panel not visible")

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
        "pages": len(keys),
        "combinations": len(results),
        "failures": failures,
        "warnings": warnings,
        "passed": not failures,
        "generated_at": datetime.now(UTC).isoformat(),
    }
    (OUT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"page matrix: {len(keys)} pages, {len(results)} shots, {len(failures)} failures, {len(warnings)} warnings")
    for warning in warnings[:20]:
        print(f"  WARN {warning}")
    for failure in failures[:20]:
        print(f"  FAIL {failure}")
    print("PASS" if not failures else "FAIL")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
