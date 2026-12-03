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

from PySide6.QtWidgets import QApplication

from protolink.core.bootstrap import bootstrap_app_context
from protolink.core.demo_fixture import load_demo_session
from protolink.ui.main_window import ProtoLinkMainWindow


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_demo_fixture_matches_prototype_values() -> None:
    fixture = load_demo_session()

    assert fixture.metrics.active_sessions == 3
    assert fixture.metrics.today_frames == 184320
    assert fixture.metrics.anomalies == 1
    assert fixture.metrics.evidence_percent == 100
    assert sum(fixture.chart_buckets) == 184320
    assert sum(group.count for group in fixture.module_health) == 16
    assert len(fixture.sessions) == 4
    assert len(fixture.risks) == 3


def test_dashboard_demo_mode_renders_fixture(
    qapp: QApplication,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("PROTOLINK_DEMO", "1")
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
    try:
        assert window._dashboard_metrics["sessions"].text() == "3"
        assert window._dashboard_metrics["frames"].text() == "184,320"
        assert window._dashboard_metrics["errors"].text() == "1"
        assert window._dashboard_metrics["integrity"].text() == "100%"
        assert window.dashboard_sessions.row_count() == 4
        assert window.dashboard_risk_preview.row_count() == 3
        assert window.dashboard_link_value.text() == "已连接"
        assert "209 MB" in window.dashboard_evidence.text()
    finally:
        window.close()
