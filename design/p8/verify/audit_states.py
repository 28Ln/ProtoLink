"""Page-state matrix: 16 pages x 6 required states = 96 real state renders.

Unlike the normal-state page matrix, this audit drives each page's real state
endpoint and records whether the state surface is actually visible, not just
whether a method exists in the contract.

Run:  .\\.venv\\Scripts\\python.exe design/p8/verify/audit_states.py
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

from PySide6.QtWidgets import QApplication  # noqa: E402

from protolink.core.bootstrap import bootstrap_app_context  # noqa: E402
from protolink.ui.main_window import ProtoLinkMainWindow  # noqa: E402
from protolink.ui.theme_qt import ThemeManager  # noqa: E402

REQUIRED_STATES = ("normal", "empty", "loading", "waiting", "error", "fault")
STATE_COPY = {
    "empty": ("暂无内容", "连接设备或开始一次操作后，这里会显示真实结果。"),
    "loading": ("正在加载", "正在读取本地工作区与运行状态，请稍候。"),
    "waiting": ("等待数据", "链路已就绪，等待设备或远端返回数据。"),
    "error": ("发生错误", "本次操作失败，错误已写入证据区，可重试或查看日志。"),
    "fault": ("链路故障", "链路不可用，已保留本地证据；检查连接后重试。"),
}
OUT = ROOT / "design" / "p8" / "verify" / "states"
SIZE = (1440, 900)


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


def _unwrap_scroll(panel):
    """The main window stores most pages inside a QScrollArea."""
    from PySide6.QtWidgets import QScrollArea

    seen = 0
    while isinstance(panel, QScrollArea) and panel.widget() is not None and seen < 4:
        panel = panel.widget()
        seen += 1
    return panel


def _state_owner(panel):
    panel = _unwrap_scroll(panel)
    if hasattr(panel, "state_view") and callable(getattr(panel, "body_visible", None)):
        return panel, "workbench"
    page = getattr(panel, "page", None)
    if page is not None and callable(getattr(page, "set_state", None)):
        return page, "workbench"
    if getattr(panel, "state_overlay", None) is not None:
        return panel.state_overlay, "overlay"
    if callable(getattr(panel, "set_state", None)):
        return panel, "panel"
    return None, "missing"


def _set_state(panel, owner, kind: str, state: str) -> None:
    if kind == "event":
        panel.set_state(state)
    elif kind == "panel" and not hasattr(panel, "state_overlay"):
        panel.set_state(state)
    else:
        title, detail = STATE_COPY.get(state, (f"{state} 状态", ""))
        owner.set_state(state, title, detail)


def _state_name(owner, kind: str) -> str:
    if kind == "workbench":
        return owner.state_view.state()
    if kind == "overlay":
        return owner.state()
    if callable(getattr(owner, "state_name", None)):
        return owner.state_name()
    return ""


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication([])
    manager = ThemeManager(app, theme="dark", persist=False)
    context = bootstrap_app_context(OUT / "_ws", persist_settings=False)
    window = _build_window(context)
    window.resize(*SIZE)
    window.show()
    app.processEvents()
    manager.apply("dark")
    app.processEvents()

    keys = [module.key for module in window.modules]
    results: list[dict[str, object]] = []
    failures: list[str] = []

    for key in keys:
        window.module_list.setCurrentRow(keys.index(key))
        app.processEvents()
        panel = window._panel_pages.get(key)
        if panel is None:
            failures.append(f"{key}: no panel")
            continue
        panel = _unwrap_scroll(panel)
        owner, kind = _state_owner(panel)
        if owner is None:
            failures.append(f"{key}: no state endpoint")
            continue
        if key == "event_waveform":
            kind = "event"
        for state in REQUIRED_STATES:
            try:
                _set_state(panel, owner, kind, state)
                app.processEvents()
            except Exception as error:  # noqa: BLE001 - audit must record real errors
                failures.append(f"{key}-{state}: {type(error).__name__}: {error}")
                continue
            actual = _state_name(owner, kind)
            visible = True
            if kind == "workbench":
                visible = owner.state_view.isVisible()
                if state == "normal" and not owner.body_visible():
                    failures.append(f"{key}-{state}: normal body hidden")
                if state != "normal" and owner.body_visible():
                    failures.append(f"{key}-{state}: non-normal body visible")
            elif kind == "overlay":
                visible = owner.isVisible()
            if state != "normal" and actual != state:
                failures.append(f"{key}-{state}: actual state {actual!r}")
            if state != "normal" and not visible:
                failures.append(f"{key}-{state}: state surface not visible")
            shot = OUT / f"{key}-{state}.png"
            window.grab().save(str(shot))
            results.append(
                {
                    "page": key,
                    "state": state,
                    "kind": kind,
                    "actual": actual,
                    "surface_visible": visible,
                    "shot": str(shot.relative_to(ROOT)).replace("\\", "/"),
                    "timestamp": datetime.now(UTC).isoformat(),
                }
            )

    # restore a normal page before closing
    for key in keys:
        panel = window._panel_pages.get(key)
        if panel is not None:
            panel = _unwrap_scroll(panel)
        owner, kind = _state_owner(panel) if panel is not None else (None, "missing")
        if owner is not None:
            try:
                _set_state(panel, owner, "event" if key == "event_waveform" else kind, "normal")
            except Exception:  # noqa: BLE001
                pass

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
        "states_per_page": len(REQUIRED_STATES),
        "combinations": len(results),
        "expected": len(keys) * len(REQUIRED_STATES),
        "failures": failures,
        "passed": not failures and len(results) == len(keys) * len(REQUIRED_STATES),
        "generated_at": datetime.now(UTC).isoformat(),
    }
    (OUT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"state matrix: {len(keys)} pages x {len(REQUIRED_STATES)} states, "
        f"{len(results)} renders, {len(failures)} failures"
    )
    for failure in failures[:30]:
        print(f"  FAIL {failure}")
    print("PASS" if summary["passed"] else "FAIL")
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
