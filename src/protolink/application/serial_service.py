from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from protolink.application.connection_service import MappedProfileSessionServiceBase, SnapshotValueMapping
from protolink.core.event_bus import EventBus
from protolink.core.serial_profiles import (
    SerialStudioDraft,
    SerialStudioPreset,
    default_serial_studio_profile_path,
    load_serial_studio_profile,
    save_serial_studio_profile,
)
from protolink.core.transport import ConnectionState, TransportConfig, TransportKind, TransportRegistry
from protolink.core.workspace import WorkspaceLayout
from protolink.presentation import display_transport_name
from protolink.transports.serial import SerialPortSummary, list_serial_ports


class SerialSendEncoding(StrEnum):
    HEX = "hex"
    ASCII = "ascii"
    UTF8 = "utf8"


class SerialLineEnding(StrEnum):
    NONE = "none"
    CR = "cr"
    LF = "lf"
    CRLF = "crlf"


@dataclass(frozen=True, slots=True)
class SerialSessionSnapshot:
    available_ports: tuple[SerialPortSummary, ...] = ()
    target: str = ""
    baudrate: int = 9600
    send_mode: SerialSendEncoding = SerialSendEncoding.HEX
    line_ending: SerialLineEnding = SerialLineEnding.NONE
    send_text: str = ""
    connection_state: ConnectionState = ConnectionState.DISCONNECTED
    active_session_id: str | None = None
    last_error: str | None = None
    preset_names: tuple[str, ...] = ()
    selected_preset_name: str | None = None
    # v9 session parameters (DESIGN_SPEC §4.5)
    bytesize: int = 8
    parity: str = "N"
    stopbits: float = 1.0
    flow_control: str = "none"
    read_timeout_ms: int = 100
    auto_reconnect: bool = False
    dtr: bool = True
    rts: bool = True
    buffer_limit: int = 50000
    retention: str = "24h / 500MB"


class SerialSessionService(MappedProfileSessionServiceBase[SerialSessionSnapshot, SerialStudioDraft, SerialStudioPreset]):
    PROFILE_MAPPINGS = (
        SnapshotValueMapping("target", "target"),
        SnapshotValueMapping("baudrate", "baudrate"),
        SnapshotValueMapping("send_mode", "send_mode", encode=lambda value: value.value, decode=SerialSendEncoding),
        SnapshotValueMapping("line_ending", "line_ending", encode=lambda value: value.value, decode=SerialLineEnding),
        SnapshotValueMapping("send_text", "send_text"),
        SnapshotValueMapping("bytesize", "bytesize"),
        SnapshotValueMapping("parity", "parity"),
        SnapshotValueMapping("stopbits", "stopbits"),
        SnapshotValueMapping("flow_control", "flow_control"),
        SnapshotValueMapping("read_timeout_ms", "read_timeout_ms"),
        SnapshotValueMapping("auto_reconnect", "auto_reconnect"),
        SnapshotValueMapping("dtr", "dtr"),
        SnapshotValueMapping("rts", "rts"),
        SnapshotValueMapping("buffer_limit", "buffer_limit"),
        SnapshotValueMapping("retention", "retention"),
    )

    VALID_PARITY = {"N", "E", "O"}
    VALID_FLOW = {"none", "rtscts", "xonxoff"}
    MIN_BAUD, MAX_BAUD = 300, 4_000_000
    MIN_TIMEOUT_MS, MAX_TIMEOUT_MS = 1, 60_000

    def __init__(
        self,
        transport_registry: TransportRegistry,
        event_bus: EventBus,
        workspace: WorkspaceLayout,
    ) -> None:
        super().__init__(
            transport_registry,
            event_bus,
            transport_kind=TransportKind.SERIAL,
            initial_snapshot=SerialSessionSnapshot(),
            unknown_error_message="串口传输出现未知异常。",
            profile_path=default_serial_studio_profile_path(workspace.profiles),
            profile_loader=load_serial_studio_profile,
            profile_saver=save_serial_studio_profile,
            draft_type=SerialStudioDraft,
            preset_type=SerialStudioPreset,
            profile_mappings=self.PROFILE_MAPPINGS,
        )
        self.refresh_ports()

    def send_payload(self, payload: bytes, metadata: dict[str, str] | None = None) -> None:
        if not payload:
            self._set_snapshot(last_error="发送前请输入报文内容。")
            return
        self._send_payload(
            payload,
            {"source": "serial_studio", **(metadata or {})},
            not_connected_error="发送前请先打开串口会话。",
        )

    def refresh_ports(self) -> None:
        available_ports = tuple(list_serial_ports())
        target = self._snapshot.target
        if not target and available_ports:
            target = available_ports[0].device
        self._set_snapshot(available_ports=available_ports, target=target)

    def set_target(self, target: str) -> None:
        self._set_snapshot(target=target.strip(), selected_preset_name=None)

    def set_baudrate(self, baudrate: int | str) -> None:
        try:
            value = int(str(baudrate).strip())
        except ValueError:
            self._set_snapshot(last_error="波特率必须是整数。")
            return
        self._set_snapshot(baudrate=value, last_error=None, selected_preset_name=None)

    def set_send_mode(self, mode: SerialSendEncoding) -> None:
        self._set_snapshot(send_mode=mode, last_error=None, selected_preset_name=None)

    def set_line_ending(self, line_ending: SerialLineEnding) -> None:
        self._set_snapshot(line_ending=line_ending, last_error=None, selected_preset_name=None)

    def set_send_text(self, text: str) -> None:
        self._set_snapshot(send_text=text, selected_preset_name=None)

    # ------------------------------------------------------- DTR / RTS levels
    def set_dtr(self, value: bool) -> None:
        self._set_line_level("dtr", value)

    def set_rts(self, value: bool) -> None:
        self._set_line_level("rts", value)

    def _set_line_level(self, line: str, value: bool) -> None:
        if self._snapshot.connection_state != ConnectionState.CONNECTED or self._adapter is None:
            self._set_snapshot(last_error="串口未打开，无法切换电平。")
            return
        adapter = self._adapter
        setter = getattr(adapter, f"set_{line}", None)
        previous = getattr(self._snapshot, line)
        # optimistic UI switch; rolled back if the ioctl fails
        self._set_snapshot(**{line: bool(value), "last_error": None})
        if setter is None:
            return

        async def apply() -> bool:
            return await setter(bool(value))

        future = self._ensure_runtime().submit(apply())

        def done(completed) -> None:
            try:
                actual = completed.result()
            except Exception as exc:  # rollback to previous level
                self._dispatch(
                    lambda: self._set_snapshot(**{line: previous, "last_error": f"{line.upper()} 切换失败：{exc}"})
                )
                return
            level = bool(actual) if actual is not None else bool(value)
            self._dispatch(lambda: self._set_snapshot(**{line: level, "last_error": None}))

        future.add_done_callback(done)

    def sync_line_levels_from_adapter(self) -> None:
        """Read the actual DTR/RTS levels after open so the UI shows truth."""
        adapter = self._adapter
        if adapter is None:
            return
        dtr = adapter.current_dtr() if hasattr(adapter, "current_dtr") else None
        rts = adapter.current_rts() if hasattr(adapter, "current_rts") else None
        changes: dict[str, object] = {}
        if dtr is not None:
            changes["dtr"] = bool(dtr)
        if rts is not None:
            changes["rts"] = bool(rts)
        if changes:
            self._set_snapshot(**changes)

    def set_baudrate_checked(self, baudrate: int | str) -> bool:
        """Validate then set the baudrate. Returns False (and records an inline
        error) when the value is not a positive integer in range."""
        try:
            value = int(str(baudrate).strip())
        except (TypeError, ValueError):
            self._set_snapshot(last_error="波特率必须是整数。")
            return False
        if not (self.MIN_BAUD <= value <= self.MAX_BAUD):
            self._set_snapshot(last_error=f"波特率需在 {self.MIN_BAUD}–{self.MAX_BAUD} 之间。")
            return False
        self._set_snapshot(baudrate=value, last_error=None, selected_preset_name=None)
        return True

    def set_read_timeout_checked(self, timeout_ms: int | str) -> bool:
        try:
            value = int(str(timeout_ms).strip())
        except (TypeError, ValueError):
            self._set_snapshot(last_error="读取超时必须是整数毫秒。")
            return False
        if not (self.MIN_TIMEOUT_MS <= value <= self.MAX_TIMEOUT_MS):
            self._set_snapshot(last_error=f"读取超时需在 {self.MIN_TIMEOUT_MS}–{self.MAX_TIMEOUT_MS} ms 之间。")
            return False
        self._set_snapshot(read_timeout_ms=value, last_error=None, selected_preset_name=None)
        return True

    def set_session_params(
        self,
        *,
        bytesize: int | None = None,
        parity: str | None = None,
        stopbits: float | None = None,
        flow_control: str | None = None,
        read_timeout_ms: int | None = None,
        auto_reconnect: bool | None = None,
        dtr: bool | None = None,
        rts: bool | None = None,
        buffer_limit: int | None = None,
        retention: str | None = None,
    ) -> None:
        changes: dict[str, object] = {"selected_preset_name": None, "last_error": None}
        if bytesize is not None:
            changes["bytesize"] = 5 if int(bytesize) <= 5 else 6 if int(bytesize) == 6 else 7 if int(bytesize) == 7 else 8
        if parity is not None:
            changes["parity"] = parity.upper() if parity.upper() in self.VALID_PARITY else "N"
        if stopbits is not None:
            changes["stopbits"] = 2.0 if float(stopbits) >= 2 else 1.5 if float(stopbits) > 1 else 1.0
        if flow_control is not None:
            changes["flow_control"] = flow_control if flow_control in self.VALID_FLOW else "none"
        if read_timeout_ms is not None:
            changes["read_timeout_ms"] = max(self.MIN_TIMEOUT_MS, min(self.MAX_TIMEOUT_MS, int(read_timeout_ms)))
        if auto_reconnect is not None:
            changes["auto_reconnect"] = bool(auto_reconnect)
        if dtr is not None:
            changes["dtr"] = bool(dtr)
        if rts is not None:
            changes["rts"] = bool(rts)
        if buffer_limit is not None:
            changes["buffer_limit"] = max(1000, int(buffer_limit))
        if retention is not None:
            changes["retention"] = str(retention)
        self._set_snapshot(**changes)

    def open_session(self) -> None:
        if not self._snapshot.target:
            self._set_snapshot(last_error="打开前请先选择或输入串口目标。")
            return

        snap = self._snapshot
        options: dict[str, object] = {
            "baudrate": snap.baudrate,
            "bytesize": snap.bytesize,
            "parity": snap.parity,
            "stopbits": snap.stopbits,
            "timeout": max(1, snap.read_timeout_ms) / 1000.0,
        }
        if snap.flow_control == "rtscts":
            options["rtscts"] = True
        elif snap.flow_control == "xonxoff":
            options["xonxoff"] = True

        self._open_transport(
            TransportConfig(
                kind=TransportKind.SERIAL,
                name=display_transport_name(TransportKind.SERIAL),
                target=snap.target,
                options=options,
            )
        )

    def close_session(self) -> None:
        self._close_transport()

    def _after_snapshot_updated(self) -> None:
        # read actual DTR/RTS once the port is reported connected (guard against
        # recursion: sync_line_levels_from_adapter itself calls _set_snapshot)
        super()._after_snapshot_updated()
        if getattr(self, "_reading_levels", False):
            return
        if self._snapshot.connection_state == ConnectionState.CONNECTED and self._adapter is not None:
            if not getattr(self, "_line_levels_synced", False):
                self._line_levels_synced = True
                self._reading_levels = True
                try:
                    self.sync_line_levels_from_adapter()
                finally:
                    self._reading_levels = False
        elif self._snapshot.connection_state in {ConnectionState.DISCONNECTED, ConnectionState.ERROR}:
            self._line_levels_synced = False

    def send_current_payload(self) -> None:
        if self._adapter is None or self._snapshot.connection_state != ConnectionState.CONNECTED:
            self._set_snapshot(last_error="发送前请先打开串口会话。")
            return

        try:
            payload = self._encode_payload(self._snapshot.send_text, self._snapshot.send_mode)
        except ValueError as exc:
            self._set_snapshot(last_error=str(exc))
            return

        self._send_payload(
            payload,
            {"encoding": self._snapshot.send_mode.value},
            not_connected_error="发送前请先打开串口会话。",
        )

    def _encode_payload(self, text: str, mode: SerialSendEncoding) -> bytes:
        if not text.strip():
            raise ValueError("发送前请输入报文内容。")
        payload: bytes
        if mode == SerialSendEncoding.UTF8:
            payload = text.encode("utf-8")
        elif mode == SerialSendEncoding.ASCII:
            try:
                payload = text.encode("ascii")
            except UnicodeEncodeError as exc:
                raise ValueError("ASCII 报文只能包含 7 位 ASCII 字符。") from exc
        else:
            try:
                payload = bytes.fromhex(text)
            except ValueError as exc:
                raise ValueError("HEX 报文必须由完整的十六进制字节组成。") from exc
        return payload + self._line_ending_bytes(self._snapshot.line_ending)

    def _line_ending_bytes(self, line_ending: SerialLineEnding) -> bytes:
        return {
            SerialLineEnding.NONE: b"",
            SerialLineEnding.CR: b"\r",
            SerialLineEnding.LF: b"\n",
            SerialLineEnding.CRLF: b"\r\n",
        }[line_ending]
