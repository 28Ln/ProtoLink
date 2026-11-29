"""Cross-test matrix driver: real offscreen render of all 15 pages.

For each module it traverses theme (dark/light) x size (1440x900 / 1280x800),
selects the page on the real ProtoLinkMainWindow, measures horizontal scroll
overflow on every QScrollArea, captures a screenshot, and records keyboard
reachability (command palette, help drawer, focus chain).

Outputs audit/matrix/matrix-results.json and shots under audit/matrix/shots/.
This is measurement, not a mock: every row is renderered by Qt offscreen.

Usage:
    .venv/Scripts/python.exe scripts/capture_cross_matrix.py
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

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QScrollArea, QWidget

from protolink.catalog import build_module_catalog
from protolink.core.bootstrap import bootstrap_app_context
from protolink.ui.main_window import ProtoLinkMainWindow
from protolink.ui.qt_dispatch import QtCallbackDispatcher
from protolink.ui.theme_qt import ThemeManager

COMBOS = (
    ("dark", 1440, 900),
    ("light", 1440, 900),
    ("dark", 1280, 800),
    ("light", 1280, 800),
)


def _pump(app: QApplication, timeout: float = 0.6) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.01)


def _build_window(root: Path):
    temp_root = Path(tempfile.mkdtemp(prefix="protolink-matrix-"))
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
    return app, themes, context, window


def _is_visible_scroll(w: QScrollArea) -> bool:
    try:
        return w.isVisible() and w.width() > 50 and w.height() > 30
    except Exception:
        return False


def _max_hscroll(window: QWidget) -> tuple[int, int, list[str]]:
    """Return (worst_hmax, worst_vmax, offenders) over visible QScrollAreas."""
    worst_h = 0
    worst_v = 0
    offenders: list[str] = []
    for sa in window.findChildren(QScrollArea):
        if not _is_visible_scroll(sa):
            continue
        hb = sa.horizontalScrollBar()
        vb = sa.verticalScrollBar()
        hmax = hb.maximum() if hb is not None else 0
        vmax = vb.maximum() if vb is not None else 0
        if hmax > worst_h:
            worst_h = hmax
        if vmax > worst_v:
            worst_v = vmax
        if hmax > 8:  # >8px horizontal overflow counts as a find
            offenders.append(f"{sa.objectName() or type(sa).__name__}:h={hmax}")
    return worst_h, worst_v, offenders


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    out = root / "audit" / "matrix"
    shots = out / "shots"
    shots.mkdir(parents=True, exist_ok=True)

    app, themes, context, window = _build_window(root)
    window.resize(1440, 900)
    window.show()
    _pump(app, 1.0)

    catalog = build_module_catalog()
    results = {"generated_at": datetime.now().isoformat(timespec="seconds"),
               "combos": [], "keyboard": [], "pages": [m.key for m in catalog]}
    failures = 0

    for module in catalog:
        for theme, w, h in COMBOS:
            themes.apply(theme)
            window.resize(w, h)
            window._select_module_by_key(module.key)
            _pump(app, 0.5)
            worst_h, worst_v, offenders = _max_hscroll(window)
            name = f"{module.key}-{theme}-{w}x{h}.png"
            path = shots / name
            ok_shot = window.grab().save(str(path))
            row = {
                "page": module.key,
                "name": module.name,
                "theme": theme,
                "size": f"{w}x{h}",
                "h_overflow_px": worst_h,
                "v_overflow_px": worst_v,
                "offenders": offenders,
                "screenshot": str(path.relative_to(root)).replace("\\", "/"),
                "saved": bool(ok_shot),
                "status": "PASS" if worst_h <= 8 and ok_shot else "FAIL",
            }
            if row["status"] != "PASS":
                failures += 1
            results["combos"].append(row)
            print(f"{module.key:18s} {theme:5s} {w}x{h}  h={worst_h:4d} v={worst_v:5d} {row['status']}")

    # Keyboard reachability per page: command palette, help drawer, focus chain.
    themes.apply("dark")
    window.resize(1440, 900)
    for module in catalog:
        window._select_module_by_key(module.key)
        _pump(app, 0.4)
        kb = {"page": module.key}
        try:
            window.show_command_palette()
            _pump(app, 0.2)
            kb["command_palette"] = bool(window.command_palette.isVisible())
            window.command_palette.hide()
            _pump(app, 0.1)
        except Exception as exc:  # noqa: BLE001
            kb["command_palette"] = False
            kb["command_palette_error"] = repr(exc)
        try:
            window.toggle_help_drawer()
            _pump(app, 0.15)
            kb["help_drawer"] = bool(window.help_drawer.isVisible())
            window.toggle_help_drawer()
            _pump(app, 0.1)
        except Exception as exc:  # noqa: BLE001
            kb["help_drawer"] = False
            kb["help_drawer_error"] = repr(exc)
        # focus chain: count focusable widgets in the central page area.
        focusable = 0
        for wdg in window.findChildren(QWidget):
            try:
                if wdg.isVisible() and (wdg.focusPolicy() & Qt.FocusPolicy.TabFocus):
                    focusable += 1
            except Exception:
                pass
        kb["focusable_widgets"] = focusable
        kb["status"] = "PASS" if (kb.get("command_palette") and kb.get("help_drawer") and focusable > 0) else "FAIL"
        if kb["status"] != "PASS":
            failures += 1
        results["keyboard"].append(kb)
        print(f"KB {module.key:18s} cmd={kb.get('command_palette')} help={kb.get('help_drawer')} focus={focusable} {kb['status']}")

    results["summary"] = {
        "pages": len(catalog),
        "combos": len(results["combos"]),
        "combo_fail": sum(1 for r in results["combos"] if r["status"] != "PASS"),
        "keyboard_fail": sum(1 for r in results["keyboard"] if r["status"] != "PASS"),
        "total_failures": failures,
    }
    (out / "matrix-results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SUMMARY", results["summary"])
    window.close()
    app.quit()
    return 0 if failures == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
