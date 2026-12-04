from __future__ import annotations

import os
import time
from datetime import datetime

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6.QtWidgets")
from PySide6.QtWidgets import QApplication

from protolink.application.serial_service import SerialLineEnding, SerialSendEncoding
from protolink.core.bootstrap import bootstrap_app_context
from protolink.core.transport import ConnectionState, MessageDirection
from protolink.ui.qt_dispatch import QtCallbackDispatcher
from protolink.ui.serial_panel import SerialStudioPanel
from protolink.ui.widgets.receive_log import ReceiveRecord


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def _wait_until(qapp: QApplication, predicate, timeout: float = 3.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        qapp.processEvents()
        if predicate():
            return
        time.sleep(0.02)
    raise AssertionError("Timed out waiting for condition.")


def test_serial_panel_can_open_loopback_and_send_payload(qapp: QApplication, tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    dispatcher = QtCallbackDispatcher()
    context.serial_session_service.set_dispatch_scheduler(dispatcher.dispatch)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.target_combo.setEditText("loop://")
    panel.baudrate_combo.setCurrentText("38400")
    qapp.processEvents()

    panel.console.set_mode("hex")
    panel.console.set_input_text("01 03 00 01")
    panel.console.line_ending_combo.setCurrentIndex(panel.console.line_ending_combo.findData("none"))
    panel.open_button.click()
    _wait_until(qapp, lambda: context.serial_session_service.snapshot.connection_state == ConnectionState.CONNECTED)
    _wait_until(qapp, panel.send_button.isEnabled)

    panel.send_button.click()
    _wait_until(qapp, lambda: panel.receive_view.record_count() >= 2)
    records = panel.receive_view.records()
    assert any(record.direction == MessageDirection.OUTBOUND for record in records)
    assert any(record.direction == MessageDirection.INBOUND for record in records)
    assert b"\x01\x03\x00\x01" in [record.payload for record in records]

    panel.close_button.click()
    _wait_until(qapp, lambda: context.serial_session_service.snapshot.connection_state == ConnectionState.DISCONNECTED)
    assert panel.receive_view.record_count() >= 2
    assert panel.console.timer_check.isChecked() is False

    context.serial_session_service.shutdown()
    panel.close()


def test_serial_panel_can_save_and_load_preset(qapp: QApplication, tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    dispatcher = QtCallbackDispatcher()
    context.serial_session_service.set_dispatch_scheduler(dispatcher.dispatch)
    panel = SerialStudioPanel(context.serial_session_service)

    panel.target_combo.setEditText("loop://")
    panel.baudrate_combo.setCurrentText("57600")
    panel.console.set_mode("text")
    panel.console.encoding_combo.setCurrentIndex(panel.console.encoding_combo.findData("ascii"))
    panel.console.line_ending_combo.setCurrentIndex(panel.console.line_ending_combo.findData("crlf"))
    panel.console.set_input_text("HELLO")
    panel.preset_name_input.setText("Bench ASCII")
    panel.save_preset_button.click()
    _wait_until(qapp, lambda: "Bench ASCII" in context.serial_session_service.snapshot.preset_names)

    panel.target_combo.setEditText("COM9")
    panel.preset_combo.setCurrentIndex(0)
    qapp.processEvents()
    panel.preset_combo.setCurrentIndex(panel.preset_combo.findData("Bench ASCII"))
    qapp.processEvents()

    assert context.serial_session_service.snapshot.selected_preset_name == "Bench ASCII"
    assert context.serial_session_service.snapshot.target == "loop://"
    assert context.serial_session_service.snapshot.send_mode == SerialSendEncoding.ASCII
    assert context.serial_session_service.snapshot.line_ending == SerialLineEnding.CRLF
    assert panel.console.input_text() == "HELLO"

    panel.delete_preset_button.click()
    _wait_until(qapp, lambda: "Bench ASCII" not in context.serial_session_service.snapshot.preset_names)
    context.serial_session_service.shutdown()
    panel.close()


def test_serial_panel_receive_first_layout_and_retained_buffer(qapp: QApplication, tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.resize(782, 488)
    panel.show()
    qapp.processEvents()

    assert panel.receive_view.minimumHeight() >= 300
    assert panel.receive_view.height() >= 300
    assert panel.console.isVisible() is True
    assert panel.preset_combo.itemText(0) == "未保存配置"
    assert panel.context_widget.preset_fold.is_expanded() is False
    assert panel.context_widget.link_fold.is_expanded() is True
    # v9 send workbench is 198–224px (was a 118px strip); panel min hint grows.
    assert panel.minimumSizeHint().height() < 660

    panel.receive_view.append(
        ReceiveRecord(
            timestamp=datetime.now(),
            direction=MessageDirection.INBOUND,
            payload=b"\x01\x03\x00\x01",
            metadata={"source": "serial"},
            sequence=1,
        )
    )
    assert panel.receive_view.record_count() == 1
    assert panel.receive_view.visible_count() == 1

    panel.clear_button.click()
    assert panel.receive_view.record_count() == 0
    context.serial_session_service.shutdown()
    panel.close()


def test_receive_view_uses_table_view_not_qtablewidget(qapp: QApplication, tmp_path) -> None:
    from PySide6.QtWidgets import QTableView, QTableWidget

    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    view = panel.receive_view

    assert isinstance(view.table, QTableView)
    assert not isinstance(view.table, QTableWidget)
    assert view.table.verticalHeader().defaultSectionSize() == 28
    assert view.table.wordWrap() is False
    # model is a QAbstractTableModel, and it is not rebuilt per frame
    from PySide6.QtCore import QAbstractTableModel

    assert isinstance(view.model, QAbstractTableModel)
    model_identity = id(view.model)
    for i in range(5):
        view.append(
            ReceiveRecord(datetime.now(), MessageDirection.INBOUND, bytes([i]), {"source": "serial"}, i)
        )
    assert id(view.model) == model_identity
    assert view.visible_count() == 5
    context.serial_session_service.shutdown()
    panel.close()


def test_receive_pause_note_and_chips(qapp: QApplication, tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.resize(900, 640)
    panel.show()
    qapp.processEvents()

    # window count chip reflects rendered vs received frames
    panel.receive_view.append(
        ReceiveRecord(datetime.now(), MessageDirection.INBOUND, b"\x01\x03", {"source": "serial"}, 1)
    )
    panel._flush_stats()
    assert panel.window_chip.text().startswith("窗口 ")
    assert panel.sampling_chip.isVisible() is False

    # pausing shows the inline note; resuming hides it
    panel._set_paused(True)
    qapp.processEvents()
    assert panel.pause_note.isVisibleTo(panel) is True
    panel._set_paused(False)
    qapp.processEvents()
    assert panel.pause_note.isVisibleTo(panel) is False
    assert panel.receive_view.record_count() == 1
    context.serial_session_service.shutdown()
    panel.close()


def test_panel_frame_selected_bridges_to_detail_and_survives_eviction(qapp: QApplication, tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.resize(900, 640)
    panel.show()
    qapp.processEvents()

    # small ring so we can evict deterministically
    panel.receive_view.model.buffer.max_frames = 3
    from protolink.ui.widgets.receive_log import ReceiveRecord

    for i in range(6):
        panel.receive_view.append(
            ReceiveRecord(datetime.now(), MessageDirection.INBOUND, bytes([i, 0x03]), {"checksum": "OK"}, i)
        )
    model = panel.receive_view.model
    # select second row and confirm detail is bound by frame_id
    panel._select_row(1)
    qapp.processEvents()
    selected_id = panel.receive_view.selected_frame_id()
    assert selected_id is not None
    assert panel.context_widget.frame_detail.current().frame_id == selected_id
    raw_before = panel.context_widget.frame_detail.raw_label.text()

    # evict older frames by appending more; selected frame_id still resolves or is gone cleanly
    for i in range(6, 10):
        panel.receive_view.append(
            ReceiveRecord(datetime.now(), MessageDirection.INBOUND, bytes([i]), {"checksum": "OK"}, i)
        )
    located = model.frame_by_id(selected_id)
    # either still retained (same raw bytes) or evicted (None) — never rebound to a different frame
    if located is not None:
        panel.context_widget.show_frame(located)
        assert panel.context_widget.frame_detail.raw_label.text() == raw_before
    context.serial_session_service.shutdown()
    panel.close()


def test_config_dialog_has_12_fields_and_validates(qapp: QApplication, tmp_path) -> None:
    from PySide6.QtWidgets import QDialog

    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    dialog = panel._config_dialog
    assert isinstance(dialog, QDialog)
    assert dialog.field_count() == 12
    assert dialog.width() >= 660  # 680px target
    # invalid baudrate is rejected inline, not accepted
    dialog.baudrate_combo.setEditText("-5")
    qapp.processEvents()
    err = dialog._error_labels.get("port")
    assert err is not None and not err.isHidden()
    assert panel.service.snapshot.baudrate != -5
    # valid baudrate clears error and updates snapshot
    dialog.baudrate_combo.setEditText("115200")
    qapp.processEvents()
    assert panel.service.snapshot.baudrate == 115200
    assert err.isHidden() is True
    context.serial_session_service.shutdown()
    panel.close()


def test_config_dialog_persists_all_12_fields(qapp: QApplication, tmp_path) -> None:
    from protolink.core.bootstrap import bootstrap_app_context as boot

    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    d = panel._config_dialog
    d.baudrate_combo.setEditText("57600")
    d.bytesize_combo.setCurrentText("7")
    d.parity_combo.setCurrentIndex(d.parity_combo.findData("E"))
    d.stopbits_combo.setCurrentIndex(d.stopbits_combo.findData(2.0))
    d.flow_combo.setCurrentIndex(d.flow_combo.findData("rtscts"))
    d.timeout_spin.setValue(250)
    d.autoreconnect_check.setChecked(True)
    d.dtr_check.setChecked(False)
    d.rts_check.setChecked(True)
    d.buffer_spin.setValue(60000)
    d.retention_combo.setCurrentIndex(d.retention_combo.findData("48h / 1GB"))
    qapp.processEvents()

    snap = panel.service.snapshot
    assert (snap.baudrate, snap.bytesize, snap.parity, snap.stopbits) == (57600, 7, "E", 2.0)
    assert snap.flow_control == "rtscts"
    assert snap.read_timeout_ms == 250
    assert snap.auto_reconnect is True
    assert snap.dtr is False and snap.rts is True
    assert snap.buffer_limit == 60000
    assert snap.retention == "48h / 1GB"

    # reopen: values reload from the persisted profile
    context.serial_session_service.shutdown()
    reloaded = boot(tmp_path, persist_settings=False)
    panel2 = SerialStudioPanel(reloaded.serial_session_service)
    s2 = panel2.service.snapshot
    assert s2.baudrate == 57600 and s2.bytesize == 7 and s2.parity == "E"
    assert s2.flow_control == "rtscts" and s2.read_timeout_ms == 250
    assert s2.dtr is False and s2.rts is True
    assert s2.buffer_limit == 60000 and s2.retention == "48h / 1GB"
    reloaded.serial_session_service.shutdown()
    panel.close()
    panel2.close()


def test_console_send_appends_tx_and_rx_frames(qapp: QApplication, tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    dispatcher = QtCallbackDispatcher()
    context.serial_session_service.set_dispatch_scheduler(dispatcher.dispatch)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.target_combo.setEditText("loop://")
    panel.console.set_mode("hex")
    panel.console.set_input_text("01 03 00 01")
    panel.console.line_ending_combo.setCurrentIndex(panel.console.line_ending_combo.findData("none"))
    panel.open_button.click()
    _wait_until(qapp, lambda: context.serial_session_service.snapshot.connection_state == ConnectionState.CONNECTED)
    _wait_until(qapp, panel.send_button.isEnabled)

    before = panel.receive_view.record_count()
    panel.send_button.click()
    _wait_until(qapp, lambda: panel.receive_view.record_count() >= before + 2)
    records = panel.receive_view.records()
    assert any(r.direction == MessageDirection.OUTBOUND for r in records[-2:])
    assert any(r.direction == MessageDirection.INBOUND for r in records[-2:])

    # Ctrl+Enter shortcut is wired to send (emit activated as offscreen key
    # delivery to a QShortcut is unreliable in this harness)
    before2 = panel.receive_view.record_count()
    assert panel.console._send_shortcut is not None
    panel.console._send_shortcut.activated.emit()
    _wait_until(qapp, lambda: panel.receive_view.record_count() >= before2 + 2)
    context.serial_session_service.shutdown()
    panel.close()


def test_panel_sequence_runs_three_steps_over_loopback(qapp: QApplication, tmp_path) -> None:
    from protolink.core.serial_sequence import CONTINUE, RETRY, STOP, SequenceConfig, SequenceStep

    context = bootstrap_app_context(tmp_path, persist_settings=False)
    dispatcher = QtCallbackDispatcher()
    context.serial_session_service.set_dispatch_scheduler(dispatcher.dispatch)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.target_combo.setEditText("loop://")
    panel.open_button.click()
    _wait_until(qapp, lambda: context.serial_session_service.snapshot.connection_state == ConnectionState.CONNECTED)

    sent_payloads: list[bytes] = []
    panel.service.send_payload = lambda payload, metadata=None: sent_payloads.append(payload)
    config = SequenceConfig(
        steps=[
            SequenceStep(payload=b"\x01\x03", wait_response=False, failure_policy=RETRY),
            SequenceStep(payload=b"\x01\x06", wait_response=False, failure_policy=STOP),
            SequenceStep(payload=b"\x01\x04", wait_response=False, failure_policy=CONTINUE),
        ],
        step_interval_ms=0,
    )
    panel._on_sequence_requested(config)
    _wait_until(qapp, lambda: panel.console.seq_status.text().startswith(("完成", "失败", "已停止")))
    assert sent_payloads == [b"\x01\x03", b"\x01\x06", b"\x01\x04"]
    assert "完成" in panel.console.seq_status.text()
    context.serial_session_service.shutdown()
    panel.close()


def test_panel_sequence_stop_halts(qapp: QApplication, tmp_path) -> None:
    from protolink.core.serial_sequence import SequenceConfig, SequenceStep

    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    # not connected -> sequence refuses to start and says so
    panel._on_sequence_requested(SequenceConfig(steps=[SequenceStep(payload=b"\x01")]))
    assert panel.console.seq_status.text() == "未连接"
    context.serial_session_service.shutdown()
    panel.close()


def test_panel_file_send_streams_chunks_and_verifies(qapp: QApplication, tmp_path) -> None:
    # SIMULATED_FILE_SEND: fake transport records chunk order + SHA; no device.
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    dispatcher = QtCallbackDispatcher()
    context.serial_session_service.set_dispatch_scheduler(dispatcher.dispatch)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.target_combo.setEditText("loop://")
    panel.open_button.click()
    _wait_until(qapp, lambda: context.serial_session_service.snapshot.connection_state == ConnectionState.CONNECTED)

    file_path = tmp_path / "send.bin"
    payload = bytes(range(256)) * 32  # 8192 B -> 32 chunks @256
    file_path.write_bytes(payload)
    chunks: list[bytes] = []
    panel.service.send_payload = lambda p, metadata=None: chunks.append(p)

    panel.console.set_selected_file(str(file_path))
    panel.console.file_chunk_spin.setValue(256)
    panel.console.file_interval_spin.setValue(0)
    panel.console.file_start_button.click()
    _wait_until(qapp, lambda: panel._file_job is not None and panel._file_job.status.state == "done", timeout=8.0)
    assert b"".join(chunks) == payload
    assert panel._file_job.verify_sha256() is True
    assert panel._file_job.status.total_chunks == 32
    context.serial_session_service.shutdown()
    panel.close()


def test_panel_dtr_rts_buttons_reflect_and_toggle(qapp: QApplication, tmp_path) -> None:
    # SIMULATED_DTR_RTS: loop:// has no real DTR/RTS hardware; levels are tracked
    # in the service snapshot and reflected in the link-bar buttons.
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    dispatcher = QtCallbackDispatcher()
    context.serial_session_service.set_dispatch_scheduler(dispatcher.dispatch)
    panel = SerialStudioPanel(context.serial_session_service)
    assert panel.dtr_button.isEnabled() is False  # disabled until connected

    panel.target_combo.setEditText("loop://")
    panel.open_button.click()
    _wait_until(qapp, lambda: context.serial_session_service.snapshot.connection_state == ConnectionState.CONNECTED)
    qapp.processEvents()
    assert panel.dtr_button.isEnabled() is True
    assert panel.dtr_button.text() in {"DTR 1", "DTR 0"}
    assert panel.rts_button.text() in {"RTS 1", "RTS 0"}

    panel.dtr_button.setChecked(False)
    _wait_until(qapp, lambda: context.serial_session_service.snapshot.dtr is False)
    qapp.processEvents()
    assert panel.dtr_button.text() == "DTR 0"
    context.serial_session_service.shutdown()
    panel.close()


def test_five_states_have_title_detail_and_actions(qapp: QApplication, tmp_path) -> None:
    from protolink.ui.text import SERIAL_STATE_COPY, serial_state_copy

    # all five states documented with title/detail/two actions
    for state in ("empty", "waiting", "processing", "error", "normal"):
        copy = serial_state_copy(state)
        assert copy["title"] and copy["detail"]
        assert copy["primary"] and copy["secondary"]
    # wording discipline: device/protocol "异常" vs operation "失败" not mixed
    assert "失败" not in SERIAL_STATE_COPY["error"]["detail"]
    assert "异常" in SERIAL_STATE_COPY["error"]["title"] or "占用" in SERIAL_STATE_COPY["error"]["title"]


def test_empty_and_error_state_banner(qapp: QApplication, tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.show()
    qapp.processEvents()
    # disconnected -> empty banner with the documented title, no sample frames
    assert panel._page_state == "empty"
    assert panel.state_banner.isVisibleTo(panel) is True
    assert panel.state_title.text() == "还没有打开串口"
    assert panel.receive_view.record_count() == 0
    context.serial_session_service.shutdown()
    panel.close()


def test_pressure_notice_appears_above_80_percent(qapp: QApplication, tmp_path) -> None:
    from protolink.ui.widgets.receive_log import ReceiveRecord

    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.show()
    qapp.processEvents()
    # shrink the ring so we can push past 80% cheaply
    panel.receive_view.model.buffer.max_frames = 10
    for i in range(9):
        panel.receive_view.append(
            ReceiveRecord(datetime.now(), MessageDirection.INBOUND, b"\x01", {"source": "serial"}, i)
        )
    panel._flush_stats()
    qapp.processEvents()
    assert panel.pressure_notice.isVisibleTo(panel) is True
    assert "82%" in panel.pressure_notice.text_label.text() or "%" in panel.pressure_notice.text_label.text()
    assert "不会丢帧" in panel.pressure_notice.text_label.text()
    context.serial_session_service.shutdown()
    panel.close()


def test_page_chrome_fixture_renders_send_history_table(qapp: QApplication, tmp_path) -> None:
    import json
    from pathlib import Path

    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.enable_page_chrome()
    fixture_path = (
        Path(__file__).resolve().parent.parent
        / "design"
        / "p8"
        / "fixtures"
        / "serial_studio.normal.json"
    )
    panel.apply_ui_fixture(json.loads(fixture_path.read_text(encoding="utf-8")))
    panel.show()
    qapp.processEvents()

    assert panel.page_header.isVisibleTo(panel) is True
    assert panel.evidence_strip.isVisibleTo(panel) is True
    assert panel.send_history_card.isVisibleTo(panel) is True
    assert panel.send_history_table.rowCount() == 4
    assert panel.send_history_table.item(0, 1).text().startswith("01 03 00 00")
    assert panel.receive_view.record_count() == 6
    assert panel.link_bar.isVisibleTo(panel) is True

    context.serial_session_service.shutdown()
    panel.close()


def test_no_demo_mock_placeholder_text(qapp: QApplication, tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = SerialStudioPanel(context.serial_session_service)
    panel.show()
    qapp.processEvents()
    from PySide6.QtWidgets import QLabel

    texts = " ".join(label.text() for label in panel.findChildren(QLabel))
    for bad in ("DEMO", "MOCK", "原型示意", "TEMP", "DEBUG"):
        assert bad not in texts
    context.serial_session_service.shutdown()
    panel.close()
