from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from protolink.ui.widgets.tx_console import (
    PayloadError,
    TxConsole,
    checksum_bytes,
    encode_text,
    parse_hex,
)


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_hex_parser_accepts_spaces_prefixes_and_newlines() -> None:
    assert parse_hex("01 03 0A 0B") == b"\x01\x03\x0a\x0b"
    assert parse_hex("0x01,0x03\n0x0A") == b"\x01\x03\x0a"


def test_hex_parser_rejects_odd_or_non_hex() -> None:
    with pytest.raises(PayloadError, match="奇数"):
        parse_hex("01 0")
    with pytest.raises(PayloadError, match="0–9"):
        parse_hex("01 ZZ")


def test_text_encoding_appends_checksum_and_line_ending() -> None:
    assert encode_text("你好", "utf-8", "crlf", "none") == "你好".encode("utf-8") + b"\r\n"
    payload = b"\x01\x03\x00\x01"
    assert checksum_bytes(payload, "crc16") == b"\x30\x18"
    assert len(checksum_bytes(payload, "crc32")) == 4


def test_console_sends_hex_bytes(qapp: QApplication) -> None:
    console = TxConsole()
    sent: list[bytes] = []
    console.sendRequested.connect(sent.append)
    console.set_mode("hex")
    console.line_ending_combo.setCurrentIndex(0)
    console.set_input_text("01 03 0A 0B")
    console.send_button.click()
    qapp.processEvents()

    assert sent == [b"\x01\x03\x0a\x0b"]
    assert console.sent_count() == 1
    console.close()


def test_console_blocks_invalid_hex_and_does_not_emit(qapp: QApplication) -> None:
    console = TxConsole()
    sent: list[bytes] = []
    console.sendRequested.connect(sent.append)
    console.set_mode("hex")
    console.set_input_text("01 0")
    assert console.send_button.isEnabled() is False
    console.send_button.click()
    qapp.processEvents()

    assert sent == []
    assert "奇数" in console.status_label.text()
    console.close()


def test_console_dual_mode_syncs_text_and_hex(qapp: QApplication) -> None:
    console = TxConsole()
    console.set_mode("dual")
    # hex -> text decodes bytes (01 03 41 -> "\\x01\\x03A")
    console.set_input_text("01 03 41")
    qapp.processEvents()
    assert console.dual_text_editor.toPlainText() == "\x01\x03A"
    assert console.dual_hex_editor.toPlainText() == "01 03 41"
    # editing text pushes new HEX back
    console.dual_text_editor.setPlainText("AB")
    qapp.processEvents()
    assert console.dual_hex_editor.toPlainText() == "41 42"
    console.close()


def test_console_bidirectional_sync_hex_and_text_modes(qapp: QApplication) -> None:
    console = TxConsole()
    sent: list[bytes] = []
    console.sendRequested.connect(sent.append)
    # text mode: text -> payload honours encoding + line ending
    console.set_mode("text")
    console.encoding_combo.setCurrentIndex(console.encoding_combo.findData("ascii"))
    console.line_ending_combo.setCurrentIndex(console.line_ending_combo.findData("crlf"))
    console.text_editor.setPlainText("PING")
    qapp.processEvents()
    assert console.payload_bytes() == b"PING\r\n"
    assert "50 49 4E 47 0D 0A" in console.final_preview.text()
    assert "6 B" in console.final_preview.text()

    # hex mode: hex -> payload
    console.set_mode("hex")
    console.line_ending_combo.setCurrentIndex(console.line_ending_combo.findData("none"))
    console.hex_editor.setPlainText("DE AD BE EF")
    qapp.processEvents()
    assert console.payload_bytes() == b"\xde\xad\xbe\xef"
    assert "DE AD BE EF" in console.final_preview.text()
    console.close()


def test_console_invalid_hex_disables_send_and_blocks_signal(qapp: QApplication) -> None:
    console = TxConsole()
    sent: list[bytes] = []
    console.sendRequested.connect(sent.append)
    console.set_mode("hex")
    console.hex_editor.setPlainText("01 ZZ")
    qapp.processEvents()
    assert console.send_button.isEnabled() is False
    console.send_button.click()
    console._start_send()  # direct call must also be gated
    qapp.processEvents()
    assert sent == []
    # valid again re-enables
    console.hex_editor.setPlainText("01 03")
    qapp.processEvents()
    assert console.send_button.isEnabled() is True
    console.close()


def test_console_copy_final_bytes_not_raw_editor(qapp: QApplication) -> None:
    from PySide6.QtGui import QGuiApplication

    console = TxConsole()
    console.set_mode("text")
    console.line_ending_combo.setCurrentIndex(console.line_ending_combo.findData("none"))
    console.text_editor.setPlainText("HI")
    qapp.processEvents()
    console._copy_current()
    assert QGuiApplication.clipboard().text() == "48 49"
    console.close()


def test_console_timer_and_sequence_stop_after_count(qapp: QApplication) -> None:
    console = TxConsole()
    sent: list[bytes] = []
    console.sendRequested.connect(sent.append)
    console.set_mode("hex")
    console.set_input_text("AA")
    console.interval_spin.setValue(100)
    console.sequence_spin.setValue(3)
    console.timer_check.setChecked(True)
    console.send_button.click()
    assert len(sent) == 1
    assert console.timer_check.isChecked() is True
    assert console._timer.isActive() is True
    # Drive the exact slot the QTimer drives. This keeps the sequence-count
    # contract deterministic; whether the platform timer fires is covered by
    # the Qt event loop, not by a wall-clock race in this assertion.
    console._on_timer_tick()
    assert len(sent) == 2
    assert console.timer_check.isChecked() is True
    console._on_timer_tick()
    assert len(sent) == 3
    assert console.timer_check.isChecked() is False
    assert console._timer.isActive() is False
    console.close()


# ---- P4-02: sequence runner ------------------------------------------------
def test_sequence_runner_executes_steps_in_order() -> None:
    from protolink.core.serial_sequence import SequenceConfig, SequenceRunner, SequenceStep

    sent: list[bytes] = []
    runner = SequenceRunner(send=sent.append, sleep=lambda ms: None)
    config = SequenceConfig(
        steps=[
            SequenceStep(payload=b"\x01", label="a"),
            SequenceStep(payload=b"\x02", label="b"),
            SequenceStep(payload=b"\x03", label="c"),
        ]
    )
    report = runner.run(config)
    assert sent == [b"\x01", b"\x02", b"\x03"]
    assert report.ok and len(report.executed) == 3


def test_sequence_runner_waits_for_response() -> None:
    from protolink.core.serial_sequence import SequenceConfig, SequenceRunner, SequenceStep

    sent: list[bytes] = []
    waits: list[int] = []

    def await_response(timeout_ms: int) -> bool:
        waits.append(timeout_ms)
        return True

    runner = SequenceRunner(send=sent.append, await_response=await_response, sleep=lambda ms: None)
    config = SequenceConfig(steps=[SequenceStep(payload=b"\x01", wait_response=True, response_timeout_ms=300)])
    report = runner.run(config)
    assert report.ok
    assert waits == [300]


def test_sequence_runner_timeout_stop_policy_halts() -> None:
    from protolink.core.serial_sequence import STOP, SequenceConfig, SequenceRunner, SequenceStep

    sent: list[bytes] = []
    runner = SequenceRunner(send=sent.append, await_response=lambda ms: False, sleep=lambda ms: None)
    config = SequenceConfig(
        steps=[
            SequenceStep(payload=b"\x01", wait_response=True, failure_policy=STOP, response_timeout_ms=100),
            SequenceStep(payload=b"\x02"),
        ]
    )
    report = runner.run(config)
    assert sent == [b"\x01"]  # second step never sent
    assert report.exhausted is True
    assert report.executed[0].timed_out is True


def test_sequence_runner_retry_policy_retries_then_succeeds() -> None:
    from protolink.core.serial_sequence import RETRY, SequenceConfig, SequenceRunner, SequenceStep

    sent: list[bytes] = []
    calls = {"n": 0}

    def await_response(timeout_ms: int) -> bool:
        calls["n"] += 1
        return calls["n"] >= 2  # fail once, then respond

    runner = SequenceRunner(send=sent.append, await_response=await_response, sleep=lambda ms: None)
    config = SequenceConfig(
        steps=[SequenceStep(payload=b"\xAA", wait_response=True, failure_policy=RETRY, retries=2)]
    )
    report = runner.run(config)
    assert report.ok
    assert sent == [b"\xAA", b"\xAA"]
    assert report.executed[0].attempts == 2


def test_sequence_runner_continue_policy_skips_failed_step() -> None:
    from protolink.core.serial_sequence import CONTINUE, SequenceConfig, SequenceRunner, SequenceStep

    sent: list[bytes] = []
    runner = SequenceRunner(send=sent.append, await_response=lambda ms: False, sleep=lambda ms: None)
    config = SequenceConfig(
        steps=[
            SequenceStep(payload=b"\x01", wait_response=True, failure_policy=CONTINUE, response_timeout_ms=50),
            SequenceStep(payload=b"\x02"),
        ]
    )
    report = runner.run(config)
    assert sent == [b"\x01", b"\x02"]  # moved on after the timeout
    assert report.ok is True


def test_sequence_runner_stop_prevents_next_step() -> None:
    from protolink.core.serial_sequence import SequenceConfig, SequenceRunner, SequenceStep

    sent: list[bytes] = []
    runner_box = {}

    def send(payload: bytes) -> None:
        sent.append(payload)
        runner_box["runner"].stop()

    runner = SequenceRunner(send=send, sleep=lambda ms: None)
    runner_box["runner"] = runner
    config = SequenceConfig(steps=[SequenceStep(payload=b"\x01"), SequenceStep(payload=b"\x02")])
    report = runner.run(config)
    assert sent == [b"\x01"]
    assert report.stopped is True


def test_console_sequence_drawer_has_three_steps(qapp: QApplication) -> None:
    from protolink.core.serial_sequence import CONTINUE, RETRY, STOP

    console = TxConsole()
    console.load_example_sequence()
    assert console.seq_table.rowCount() == 3
    config = console.sequence_config()
    assert len(config.steps) == 3
    assert all(step.wait_response for step in config.steps)
    assert config.steps[0].failure_policy == RETRY
    assert config.steps[1].failure_policy == STOP
    assert config.steps[2].failure_policy == CONTINUE
    # drawer hidden by default; toggle reveals it
    assert console.sequence_drawer.isVisible() is False
    console.sequence_button.setChecked(True)
    assert console.sequence_drawer.isVisibleTo(console) is True
    console.close()


# ---- P4-03: file chunked send ---------------------------------------------
def test_file_send_chunks_1_8mb_with_sha256(tmp_path) -> None:
    from protolink.core.file_send import FileSendJob

    path = tmp_path / "payload.bin"
    data = bytes(range(256)) * (int(1.8 * 1024 * 1024) // 256 + 1)
    data = data[: int(1.8 * 1024 * 1024)]
    path.write_bytes(data)
    job = FileSendJob(path, chunk_size=256, chunk_interval_ms=0, sleep=lambda s: None)
    sent: list[bytes] = []
    status = job.run(sent.append)
    assert status.state == "done"
    assert status.confirmed_bytes == len(data)
    assert status.total_chunks == (len(data) + 255) // 256
    # every chunk is 256 bytes except possibly the last
    assert all(len(c) == 256 for c in sent[:-1])
    assert b"".join(sent) == data
    assert job.verify_sha256() is True


def test_file_send_pause_resume_does_not_lose_chunks(tmp_path) -> None:
    from protolink.core.file_send import FileSendJob

    path = tmp_path / "p.bin"
    path.write_bytes(bytes(range(256)) * 4)  # 1024 B -> 4 chunks @256
    job = FileSendJob(path, chunk_size=256, chunk_interval_ms=0, sleep=lambda s: None)
    sent: list[bytes] = []

    def sender(chunk: bytes) -> None:
        sent.append(chunk)
        if len(sent) == 2:
            job.pause()  # pause mid-stream

    import threading

    def resume_soon() -> None:
        import time as _t

        _t.sleep(0.15)
        job.resume()

    threading.Thread(target=resume_soon, daemon=True).start()
    status = job.run(sender)
    assert status.state == "done"
    assert b"".join(sent) == path.read_bytes()


def test_file_send_retry_does_not_duplicate_confirmed_chunks(tmp_path) -> None:
    from protolink.core.file_send import FileSendJob

    path = tmp_path / "r.bin"
    path.write_bytes(b"ABCD" * 64)  # 256 B -> 1 chunk
    job = FileSendJob(path, chunk_size=256, chunk_interval_ms=0, retries=2, sleep=lambda s: None)
    attempts = {"n": 0}

    def flaky(chunk: bytes) -> None:
        attempts["n"] += 1
        if attempts["n"] == 1:
            raise RuntimeError("transient")
        # second attempt succeeds

    status = job.run(flaky)
    assert status.state == "done"
    assert attempts["n"] == 2  # retried the same chunk once, not a whole-file resend
    assert status.confirmed_bytes == 256


def test_file_send_cancel_stops_early(tmp_path) -> None:
    from protolink.core.file_send import FileSendJob

    path = tmp_path / "c.bin"
    path.write_bytes(bytes(1024))
    job = FileSendJob(path, chunk_size=64, chunk_interval_ms=0, sleep=lambda s: None)
    sent: list[bytes] = []

    def sender(chunk: bytes) -> None:
        sent.append(chunk)
        if len(sent) == 2:
            job.cancel()

    status = job.run(sender)
    assert status.state == "cancelled"
    assert len(sent) < 16


def test_console_file_drawer_exposes_controls(qapp: QApplication, tmp_path) -> None:
    path = tmp_path / "x.bin"
    path.write_bytes(b"12345")
    console = TxConsole()
    console.set_selected_file(str(path))
    assert console.file_meta_label.text().startswith("5 B")
    received = []
    console.fileSendRequested.connect(received.append)
    console.file_start_button.click()
    assert received and received[0]["path"] == str(path)
    assert received[0]["chunk_size"] == 256
    console.close()
