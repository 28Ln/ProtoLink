"""Every product page must expose real page-level tabs.

A tab is "real" when switching it changes which content widget is visible. A
highlight-only tab strip is a defect, so this test walks each page, switches
every tab, and asserts the visible set of content widgets actually changes.

Pages that still have no tab strip are listed in ``PENDING_PAGES`` with the
reason; the list must only shrink, and ``test_pending_pages_are_still_pending``
keeps it honest by failing once a page gains tabs but stays listed.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    _fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if _fonts.exists():
        os.environ["QT_QPA_FONTDIR"] = str(_fonts)

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtWidgets import QApplication, QTabWidget, QWidget  # noqa: E402

from protolink.ui.main_window import ProtoLinkMainWindow  # noqa: E402

# Pages whose tab strip has not landed yet, with the concrete reason.
PENDING_PAGES = {
    "dashboard": "context stack owns recent-sessions/module-health, not a page tab strip",
    "serial_studio": "v9 baseline page; migration tracked separately",
    "modbus_rtu_lab": "request/response/history tabs not yet split out",
    "modbus_tcp_lab": "request/transaction/history tabs not yet split out",
    "register_monitor": "point table / byte order / import-export not yet split out",

    "script_console": "editor/output/error tabs not yet split out",
    "data_tools": "encoding/checksum/json tabs not yet split out",
    "network_tools": "diagnostics/result/export tabs not yet split out",
}

TABBED_PAGES = ("tcp_client", "tcp_server", "udp_lab", "mqtt_client", "mqtt_server", "event_waveform")


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def _panel(window: ProtoLinkMainWindow, key: str) -> QWidget:
    return getattr(window, {
        "tcp_client": "tcp_client_panel",
        "tcp_server": "tcp_server_panel",
        "udp_lab": "udp_panel",
        "mqtt_client": "mqtt_client_panel",
        "mqtt_server": "mqtt_server_panel",
        "event_waveform": "event_waveform_panel",
    }[key])


def _hidden_signature(tab_widget: QTabWidget) -> set[int]:
    """Ids of the direct tab pages that Qt reports as hidden."""
    return {
        id(tab_widget.widget(index))
        for index in range(tab_widget.count())
        if tab_widget.widget(index) is not None and tab_widget.widget(index).isHidden()
    }


@pytest.mark.parametrize("key", TABBED_PAGES)
def test_page_tabs_are_real(qapp: QApplication, tmp_path: Path, key: str) -> None:
    from protolink.core.bootstrap import bootstrap_app_context

    context = bootstrap_app_context(tmp_path, persist_settings=False)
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
    from datetime import UTC, datetime
    from protolink.core.logging import LogLevel, StructuredLogEntry

    base = datetime.now(UTC)
    context.packet_inspector.extend(
        [
            StructuredLogEntry(
                entry_id=f"tab-{index}",
                timestamp=base,
                level=LogLevel.INFO,
                category=("transport.message", "rule.hit", "script.run")[index % 3],
                message=f"tab probe {index}",
                session_id="sess-1",
                raw_payload=b"",
            )
            for index in range(6)
        ]
    )
    window.resize(1440, 900)
    window.show()
    qapp.processEvents()
    keys = [module.key for module in window.modules]
    window.module_list.setCurrentRow(keys.index(key))
    qapp.processEvents()
    panel = _panel(window, key)

    try:
        for target in (getattr(panel, "page", None), panel):
            setter = getattr(target, "set_state", None)
            if callable(setter):
                try:
                    setter("normal")
                except TypeError:
                    pass
        qapp.processEvents()

        tab_widgets = [
            widget
            for widget in panel.findChildren(QTabWidget)
            if widget.count() >= 3
        ]
        assert tab_widgets, f"{key}: no page tab widget"

        for tabs in tab_widgets:
            assert not tabs.isHidden(), f"{key}: tab widget hidden"
            signatures = []
            current_ids = []
            for index in range(tabs.count()):
                tabs.setCurrentIndex(index)
                qapp.processEvents()
                page = tabs.widget(index)
                assert page is not None and not page.isHidden(), (
                    f"{key}: selected tab {index} is not the visible page"
                )
                hidden = _hidden_signature(tabs)
                assert len(hidden) == tabs.count() - 1, (
                    f"{key}: tab {index} did not hide the other tabs"
                )
                signatures.append(hidden)
                current_ids.append(id(page))
            # each tab shows a distinct page object
            assert len(set(current_ids)) == tabs.count(), f"{key}: tabs share a page"
            for index in range(1, len(signatures)):
                assert signatures[index] != signatures[index - 1], (
                    f"{key}: tab {index} only changed a highlight"
                )
    finally:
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


@pytest.mark.parametrize("key", sorted(PENDING_PAGES))
def test_pending_pages_are_still_pending(qapp: QApplication, tmp_path: Path, key: str) -> None:
    """If a pending page grows a 3+ tab strip, remove it from PENDING_PAGES."""
    from protolink.core.bootstrap import bootstrap_app_context

    context = bootstrap_app_context(tmp_path, persist_settings=False)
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
    qapp.processEvents()
    keys = [module.key for module in window.modules]
    window.module_list.setCurrentRow(keys.index(key))
    qapp.processEvents()
    panel = window._panel_pages[key]

    try:
        if key == "packet_inspector":
            return  # has page tabs (分析/构建/重放); covered by its own panel tests
        page_tabs = [
            widget for widget in panel.findChildren(QTabWidget) if widget.count() >= 3
        ]
        assert not page_tabs, (
            f"{key} now has a 3+ tab strip; remove it from PENDING_PAGES and add it to TABBED_PAGES"
        )
    finally:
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