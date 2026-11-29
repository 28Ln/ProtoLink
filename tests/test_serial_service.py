import time
from pathlib import Path

from protolink.application.serial_service import SerialLineEnding, SerialSendEncoding
from protolink.core.bootstrap import bootstrap_app_context
from protolink.core.transport import ConnectionState, MessageDirection


def _wait_until(predicate, timeout: float = 3.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.02)
    raise AssertionError("Timed out waiting for condition.")


def test_serial_session_service_drives_loopback_open_send_and_close(tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    service = context.serial_session_service
    service.set_target("loop://")
    service.set_baudrate("19200")
    service.set_send_mode(SerialSendEncoding.HEX)
    service.set_send_text("01 03 00 01")

    service.open_session()
    _wait_until(lambda: service.snapshot.connection_state == ConnectionState.CONNECTED)

    service.send_current_payload()
    _wait_until(lambda: len([entry for entry in context.log_store.latest(10) if entry.category == "transport.message"]) >= 2)

    service.close_session()
    _wait_until(lambda: service.snapshot.connection_state == ConnectionState.DISCONNECTED)

    message_entries = [entry for entry in context.log_store.latest(10) if entry.category == "transport.message"]
    assert len(message_entries) >= 2
    assert context.packet_inspector.rows()
    service.shutdown()


def test_serial_session_service_requires_open_session_before_send(tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    service = context.serial_session_service
    service.set_target("loop://")
    service.set_send_mode(SerialSendEncoding.HEX)
    service.set_send_text("0")

    service.send_current_payload()

    assert "发送前请先打开串口会话。" == service.snapshot.last_error
    service.shutdown()


def test_serial_session_service_surfaces_open_errors_in_snapshot_and_logs(tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    service = context.serial_session_service
    service.set_target("missing://")

    service.open_session()
    _wait_until(lambda: service.snapshot.connection_state == ConnectionState.ERROR)

    assert service.snapshot.last_error is not None
    assert service.snapshot.last_error.startswith("打开失败：")
    assert any(entry.category == "transport.error" for entry in context.log_store.latest(10))
    service.shutdown()


def test_serial_session_service_persists_presets_and_applies_ascii_line_endings(tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    service = context.serial_session_service
    service.set_target("loop://")
    service.set_baudrate("38400")
    service.set_send_mode(SerialSendEncoding.ASCII)
    service.set_line_ending(SerialLineEnding.CRLF)
    service.set_send_text("PING")
    service.save_preset("Bench Loop")

    reloaded_context = bootstrap_app_context(tmp_path, persist_settings=False)
    reloaded = reloaded_context.serial_session_service
    assert reloaded.snapshot.preset_names == ("Bench Loop",)
    reloaded.load_preset("Bench Loop")

    assert reloaded.snapshot.selected_preset_name == "Bench Loop"
    assert reloaded.snapshot.send_mode == SerialSendEncoding.ASCII
    assert reloaded.snapshot.line_ending == SerialLineEnding.CRLF

    reloaded.open_session()
    _wait_until(lambda: reloaded.snapshot.connection_state == ConnectionState.CONNECTED)
    reloaded.send_current_payload()
    _wait_until(lambda: len([entry for entry in reloaded_context.log_store.latest(10) if entry.category == "transport.message"]) >= 2)

    payloads = [entry.raw_payload for entry in reloaded_context.log_store.latest(10) if entry.category == "transport.message"]
    assert b"PING\r\n" in payloads
    reloaded.close_session()
    _wait_until(lambda: reloaded.snapshot.connection_state == ConnectionState.DISCONNECTED)
    service.shutdown()
    reloaded.shutdown()


def test_serial_session_service_subscribes_to_frames_without_snapshot_churn(tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    service = context.serial_session_service
    service.set_target("loop://")
    messages = []
    unsubscribe = service.subscribe_messages(messages.append)

    service.open_session()
    _wait_until(lambda: service.snapshot.connection_state == ConnectionState.CONNECTED)
    service.send_payload(b"\x01\x03\x00\x01")
    _wait_until(lambda: len(messages) >= 2)

    directions = {message.direction for message in messages}
    assert MessageDirection.OUTBOUND in directions
    assert MessageDirection.INBOUND in directions
    unsubscribe()
    service.close_session()
    _wait_until(lambda: service.snapshot.connection_state == ConnectionState.DISCONNECTED)
    service.shutdown()


# ---- P4-04: DTR/RTS actual levels (SIMULATED_DTR_RTS) ---------------------
class _FakeLineHandle:
    def __init__(self, *, fail_set: bool = False) -> None:
        self.dtr = True
        self.rts = True
        self.calls: list[tuple[str, bool]] = []
        self._fail = fail_set

    def _set(self, name, value):
        if self._fail:
            raise OSError("ioctl failed")
        self.calls.append((name, bool(value)))
        setattr(self, name, bool(value))


def test_transport_set_dtr_rts_records_and_returns_actual() -> None:
    import asyncio

    from protolink.transports.serial import SerialTransportAdapter

    adapter = SerialTransportAdapter()
    handle = _FakeLineHandle()
    adapter._serial_handle = handle
    # setattr path uses pyserial's dtr/rts properties; our fake needs real setattr
    async def run():
        await adapter.set_dtr(False)
        await adapter.set_rts(False)
        return adapter.current_dtr(), adapter.current_rts()

    dtr, rts = asyncio.run(run())
    assert handle.dtr is False and handle.rts is False
    assert dtr is False and rts is False


def test_transport_set_dtr_rollback_on_failure() -> None:
    import asyncio
    import pytest

    from protolink.transports.serial import SerialTransportAdapter

    class _BoomHandle:
        dtr = True
        rts = True

        def __setattr__(self, name, value):
            if name == "dtr":
                raise OSError("denied")
            object.__setattr__(self, name, value)

    adapter = SerialTransportAdapter()
    adapter._serial_handle = _BoomHandle()
    with pytest.raises(OSError):
        asyncio.run(adapter.set_dtr(False))


def test_serial_service_set_dtr_updates_snapshot(tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    service = context.serial_session_service
    service.set_target("loop://")
    service.open_session()
    _wait_until(lambda: service.snapshot.connection_state == ConnectionState.CONNECTED)

    assert service.snapshot.dtr is not None
    service.set_dtr(False)
    _wait_until(lambda: service.snapshot.dtr is False)
    service.set_rts(False)
    _wait_until(lambda: service.snapshot.rts is False)
    assert service.snapshot.dtr is False
    service.close_session()
    _wait_until(lambda: service.snapshot.connection_state == ConnectionState.DISCONNECTED)
    service.shutdown()


def test_serial_service_dtr_requires_open(tmp_path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    service = context.serial_session_service
    service.set_dtr(False)
    assert "无法切换电平" in (service.snapshot.last_error or "") or "未打开" in (service.snapshot.last_error or "")
    service.shutdown()
