from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from protolink.core.transport_profile_codec import load_transport_profile, save_transport_profile

# v9 session parameters beyond target/baudrate (DESIGN_SPEC §4.5). All are part
# of the draft so the 680px / 12-field dialog can persist and reload them.
SESSION_DEFAULT_VALUES = {
    "target": "",
    "baudrate": 9600,
    "send_mode": "hex",
    "line_ending": "none",
    "send_text": "",
    "bytesize": 8,
    "parity": "N",
    "stopbits": 1,
    "flow_control": "none",
    "read_timeout_ms": 100,
    "auto_reconnect": False,
    "dtr": True,
    "rts": True,
    "buffer_limit": 50000,
    "retention": "24h / 500MB",
}


@dataclass(frozen=True, slots=True)
class SerialStudioPreset:
    name: str
    target: str
    baudrate: int
    send_mode: str
    line_ending: str
    send_text: str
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


@dataclass(frozen=True, slots=True)
class SerialStudioDraft:
    target: str = ""
    baudrate: int = 9600
    send_mode: str = "hex"
    line_ending: str = "none"
    send_text: str = ""
    selected_preset_name: str | None = None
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


@dataclass(slots=True)
class SerialStudioProfile:
    format_version: str = "protolink-serial-studio-v1"
    selected_preset_name: str | None = None
    draft: SerialStudioDraft = field(default_factory=SerialStudioDraft)
    presets: list[SerialStudioPreset] = field(default_factory=list)


def default_serial_studio_profile_path(profiles_dir: Path) -> Path:
    return profiles_dir / "serial_studio.json"


def load_serial_studio_profile(path: Path) -> SerialStudioProfile:
    return load_transport_profile(
        path,
        format_version="protolink-serial-studio-v1",
        default_values=dict(SESSION_DEFAULT_VALUES),
        build_draft=lambda values, selected: SerialStudioDraft(
            target=str(values.get("target", "")),
            baudrate=int(values.get("baudrate", 9600)),
            send_mode=str(values.get("send_mode", "hex")),
            line_ending=str(values.get("line_ending", "none")),
            send_text=str(values.get("send_text", "")),
            selected_preset_name=selected,
            bytesize=int(values.get("bytesize", 8)),
            parity=str(values.get("parity", "N")),
            stopbits=float(values.get("stopbits", 1)),
            flow_control=str(values.get("flow_control", "none")),
            read_timeout_ms=int(values.get("read_timeout_ms", 100)),
            auto_reconnect=_as_bool(values.get("auto_reconnect", False)),
            dtr=_as_bool(values.get("dtr", True)),
            rts=_as_bool(values.get("rts", True)),
            buffer_limit=int(values.get("buffer_limit", 50000)),
            retention=str(values.get("retention", "24h / 500MB")),
        ),
        build_preset=lambda name, values: SerialStudioPreset(
            name=name,
            target=str(values.get("target", "")),
            baudrate=int(values.get("baudrate", 9600)),
            send_mode=str(values.get("send_mode", "hex")),
            line_ending=str(values.get("line_ending", "none")),
            send_text=str(values.get("send_text", "")),
            bytesize=int(values.get("bytesize", 8)),
            parity=str(values.get("parity", "N")),
            stopbits=float(values.get("stopbits", 1)),
            flow_control=str(values.get("flow_control", "none")),
            read_timeout_ms=int(values.get("read_timeout_ms", 100)),
            auto_reconnect=_as_bool(values.get("auto_reconnect", False)),
            dtr=_as_bool(values.get("dtr", True)),
            rts=_as_bool(values.get("rts", True)),
            buffer_limit=int(values.get("buffer_limit", 50000)),
            retention=str(values.get("retention", "24h / 500MB")),
        ),
        build_profile=lambda version, selected, draft, presets: SerialStudioProfile(
            format_version=version,
            selected_preset_name=selected,
            draft=draft,
            presets=presets,
        ),
    )


def save_serial_studio_profile(path: Path, profile: SerialStudioProfile) -> None:
    save_transport_profile(
        path,
        profile_format_version=profile.format_version,
        profile_selected_preset_name=profile.selected_preset_name,
        draft_values={
            "target": profile.draft.target,
            "baudrate": profile.draft.baudrate,
            "send_mode": profile.draft.send_mode,
            "line_ending": profile.draft.line_ending,
            "send_text": profile.draft.send_text,
            "bytesize": profile.draft.bytesize,
            "parity": profile.draft.parity,
            "stopbits": profile.draft.stopbits,
            "flow_control": profile.draft.flow_control,
            "read_timeout_ms": profile.draft.read_timeout_ms,
            "auto_reconnect": profile.draft.auto_reconnect,
            "dtr": profile.draft.dtr,
            "rts": profile.draft.rts,
            "buffer_limit": profile.draft.buffer_limit,
            "retention": profile.draft.retention,
        },
        draft_selected_preset_name=profile.draft.selected_preset_name,
        presets=profile.presets,
        preset_name_getter=lambda preset: preset.name,
        preset_values_getter=lambda preset: {
            "target": preset.target,
            "baudrate": preset.baudrate,
            "send_mode": preset.send_mode,
            "line_ending": preset.line_ending,
            "send_text": preset.send_text,
            "bytesize": preset.bytesize,
            "parity": preset.parity,
            "stopbits": preset.stopbits,
            "flow_control": preset.flow_control,
            "read_timeout_ms": preset.read_timeout_ms,
            "auto_reconnect": preset.auto_reconnect,
            "dtr": preset.dtr,
            "rts": preset.rts,
            "buffer_limit": preset.buffer_limit,
            "retention": preset.retention,
        },
    )


def _as_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return bool(value)
