"""Qt tests for the ``event_waveform`` page and its canvas.

Covers the page contract: three real tabs, six states, lane toggles, window
ops, selection sync, expired evidence, keyboard navigation, and the
capture/replay/example provenance label.
"""
from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    _fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if _fonts.exists():
        os.environ["QT_QPA_FONTDIR"] = str(_fonts)

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from protolink.core.bootstrap import AppContext, bootstrap_app_context  # noqa: E402
from protolink.core.event_waveform import (  # noqa: E402
    BUFFER_OVERFLOW,
    CAPTURE_GAP,
    LANE_ERROR,
    LANE_LINK,
    LANE_RULE,
    LANE_SCRIPT,
    SOURCE_CAPTURE,
    SOURCE_EXAMPLE,
    SOURCE_REPLAY,
)
from protolink.core.logging import LogLevel, StructuredLogEntry  # noqa: E402
from protolink.core.packet_inspector import PacketInspectorState  # noqa: E402
from protolink.core.register_monitor import (  # noqa: E402
    RegisterByteOrder,
    RegisterDataType,
    RegisterPoint,
)
from protolink.ui.event_waveform_panel import EventWaveformPanel  # noqa: E402


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


@pytest.fixture()
def inspector() -> PacketInspectorState:
    return PacketInspectorState()


def _entry(index: int, *, session: str = "sess-1", level: LogLevel = LogLevel.INFO,
           category: str = "transport.message") -> StructuredLogEntry:
    base = datetime.now(UTC) - timedelta(seconds=30)
    return StructuredLogEntry(
        entry_id=f"e{index}",
        timestamp=base + timedelta(seconds=index),
        level=level,
        category=category,
        message=f"事件 {index}",
        session_id=session,
        raw_payload=bytes([0x01, 0x03, 0x00, index & 0xFF]),
    )


def _panel(inspector: PacketInspectorState, count: int = 8) -> EventWaveformPanel:
    inspector.extend([_entry(i) for i in range(count)])
    panel = EventWaveformPanel(inspector, None)
    panel.resize(1100, 760)
    panel.show()
    QApplication.processEvents()
    return panel


def test_panel_has_three_real_tabs(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        assert panel.tabs.count() == 3
        assert [panel.tabs.tabText(i) for i in range(3)] == ["事件波形", "信号波形", "事件表"]
        # switching tabs swaps the content widget, not just a highlight
        assert panel.tabs.widget(0) is panel.overview_tab
        assert panel.tabs.widget(1) is panel.signal_tab
        assert panel.tabs.widget(2) is panel.table_tab
    finally:
        panel.close()


def test_panel_empty_state_without_evidence(qapp: QApplication) -> None:
    panel = EventWaveformPanel(PacketInspectorState(), None)
    panel.show()
    QApplication.processEvents()
    try:
        assert panel.state_name() == "empty"
        assert panel.state_view.isVisible()
        assert not panel.tabs.isVisible()
        assert "打开采集源" in panel.state_view.primary_button.text()
    finally:
        panel.close()


@pytest.mark.parametrize(
    ("state", "code"),
    [("loading", ""), ("waiting", ""), ("error", CAPTURE_GAP), ("fault", BUFFER_OVERFLOW)],
)
def test_panel_states_have_copy_and_error_code(
    qapp: QApplication, inspector: PacketInspectorState, state: str, code: str
) -> None:
    panel = _panel(inspector)
    try:
        panel.set_state(state)
        QApplication.processEvents()
        assert panel.state_name() == state
        assert panel.state_view.isVisible()
        detail = panel.state_view.detail_label.text()
        if code:
            assert f"[{code}]" in detail
            assert code in panel.context_widget.error_label.text()
        # the rail must never claim LIVE while anomalous
        assert panel.context_widget.state_badge.text() != "LIVE"
    finally:
        panel.close()


def test_panel_normal_shows_events_and_selection(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        assert panel.state_name() == "normal"
        assert panel.event_table.row_count() == 8
        assert panel.selected_event_id() == "e0"
        assert "LIVE" in panel.context_widget.state_badge.text()
    finally:
        panel.close()


def test_lane_toggle_updates_state_and_legend(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        assert panel.lanes_state()["rule"] is True
        panel.toggle_lane("rule")
        assert panel.lanes_state()["rule"] is False
        assert panel.context_widget._lane_buttons["rule"].isChecked() is False
        label = panel._legend_labels["rule"]
        assert label.text().startswith("□")
        panel.toggle_lane("rule")
        assert panel.lanes_state()["rule"] is True
        assert panel._legend_labels["rule"].text().startswith("■")
    finally:
        panel.close()


def test_hiding_every_lane_is_safe(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        for lane_id in (LANE_LINK, LANE_ERROR, LANE_RULE, LANE_SCRIPT):
            panel.toggle_lane(lane_id)
        assert all(value is False for value in panel.lanes_state().values())
        # the page still reports the events; the canvas just has nothing to draw
        assert panel.event_table.row_count() == 8
    finally:
        panel.close()


def test_window_zoom_and_fit_stay_in_bounds(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        start, end, _cursor = panel.window_state()
        assert end - start == pytest.approx(60.0)
        panel._zoom(3.0)
        start, end, _cursor = panel.window_state()
        assert end - start == pytest.approx(20.0)
        for _ in range(40):
            panel._zoom(3.0)
        _start, end, _cursor = panel.window_state()
        assert end - _start >= 0.1 - 1e-9
        panel.fit()
        start, end, cursor = panel.window_state()
        assert end - start <= 300.0
        assert start <= cursor <= end
    finally:
        panel.close()


def test_window_combo_changes_span(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        panel.window_combo.setCurrentIndex(0)  # 1s
        QApplication.processEvents()
        start, end, _cursor = panel.window_state()
        assert end - start == pytest.approx(1.0)
        panel.window_combo.setCurrentIndex(3)  # 5min
        QApplication.processEvents()
        start, end, _cursor = panel.window_state()
        assert end - start == pytest.approx(300.0)
    finally:
        panel.close()


def test_table_selection_syncs_canvas(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        panel._on_table_row_selected({"event_id": "e5"})
        QApplication.processEvents()
        assert panel.selected_event_id() == "e5"
        assert panel.canvas.selected_event_id == "e5"
        assert "sess-1" in panel.context_widget.cursor_session.text()
    finally:
        panel.close()


def test_expired_evidence_shows_expired_not_crash(qapp: QApplication) -> None:
    inspector = PacketInspectorState(max_entries=4)
    inspector.extend([_entry(i) for i in range(4)])
    panel = EventWaveformPanel(inspector, None)
    panel.show()
    QApplication.processEvents()
    try:
        first_id = panel.selected_event_id()
        assert first_id == "e0"
        # evict the frame from the ring buffer, then keep the selection alive
        inspector.extend([_entry(10 + i) for i in range(6)])
        panel._on_event_activated("e0")
        QApplication.processEvents()
        assert panel.selected_event_id() == "e0"
        assert panel.context_widget.detail.title_label.text() == "证据已过期"
    finally:
        panel.close()


def test_keyboard_navigation_moves_selection(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        panel.canvas.setFocus()
        assert panel.selected_event_id() == "e0"
        panel.canvas.keyPressEvent(_key_event(Qt.Key.Key_Right))
        QApplication.processEvents()
        ids = [event.event_id for event in panel._current_events()]
        assert panel.selected_event_id() == ids[1]
        panel.canvas.keyPressEvent(_key_event(Qt.Key.Key_Left))
        QApplication.processEvents()
        assert panel.selected_event_id() == ids[0]
    finally:
        panel.close()


def test_source_provenance_label(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        assert "真实采集" in panel.evidence.note_label.text()
        panel.set_source(SOURCE_REPLAY)
        assert "回放" in panel.evidence.note_label.text()
        panel.set_source(SOURCE_EXAMPLE)
        assert "示例采集" in panel.evidence.note_label.text()
        assert "示例采集" in panel.context_widget.source_label.text()
        with pytest.raises(ValueError):
            panel.set_source("not-a-source")
    finally:
        panel.close()


def test_record_gap_is_explicit_and_dropped_on_retry(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        panel.record_gap(0.0, 5.0)
        QApplication.processEvents()
        assert "缺口 1" in panel.context_widget.gap_label.text()
        panel.set_state("error")
        assert panel.context_widget.error_label.text().endswith(CAPTURE_GAP)
        panel._retry()
        QApplication.processEvents()
        assert panel.state_name() == "normal"
        assert "缺口 0" in panel.context_widget.gap_label.text()
    finally:
        panel.close()


def test_record_overflow_sets_fault(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        panel.record_overflow(0.0, 1.0)
        QApplication.processEvents()
        assert panel.state_name() == "fault"
        assert BUFFER_OVERFLOW in panel.context_widget.error_label.text()
    finally:
        panel.close()


def test_signal_samples_render_on_signal_tab(qapp: QApplication, inspector: PacketInspectorState) -> None:
    point = RegisterPoint(
        name="入口压力",
        address=40001,
        data_type=RegisterDataType.FLOAT32,
        byte_order=RegisterByteOrder.CDAB,
        scale=0.1,
        unit="MPa",
    )
    panel = _panel(inspector)
    try:
        for index in range(5):
            panel.add_signal_sample(point, 1.1 + index * 0.02)
        panel.tabs.setCurrentIndex(1)
        QApplication.processEvents()
        build = panel.signal_canvas.signals
        assert build is not None
        assert build.series and build.series[0].signal_id == "入口压力"
        assert len(build.series[0].points) > 0
    finally:
        panel.close()


def test_narrow_width_hides_session_column(qapp: QApplication, inspector: PacketInspectorState) -> None:
    panel = _panel(inspector)
    try:
        panel.resize(1200, 760)
        QApplication.processEvents()
        columns = [column["key"] for column in panel.event_table.model.columns()]
        assert "session" not in columns
        panel.resize(1400, 760)
        QApplication.processEvents()
        columns = [column["key"] for column in panel.event_table.model.columns()]
        assert "session" in columns
    finally:
        panel.close()


def test_window_snapshot_for_export_is_serialisable(qapp: QApplication, inspector: PacketInspectorState) -> None:
    import json

    panel = _panel(inspector)
    try:
        snapshot = panel.window_snapshot_for_export()
        json.dumps(snapshot)
        assert snapshot["page"] == "event_waveform"
        assert snapshot["source"] == SOURCE_CAPTURE
        assert snapshot["events"] == 8
    finally:
        panel.close()


def _key_event(key) -> object:
    from PySide6.QtGui import QKeyEvent

    return QKeyEvent(QKeyEvent.Type.KeyPress, key, Qt.KeyboardModifier.NoModifier)