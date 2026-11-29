from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Iterable

from protolink.core.packet_inspector import PacketInspectorState
from protolink.core.workspace import WorkspaceLayout

_SECRET_PATTERN = re.compile(
    r"(?i)\b(password|passwd|pwd|token|secret|api[_-]?key|authorization)\b(\s*[:=]\s*)([^\s,;]+)"
)
_BEARER_PATTERN = re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._~+/=-]+")


def redact_secrets(value: str) -> str:
    """Keep evidence useful while removing common credential values."""
    redacted = _SECRET_PATTERN.sub(r"\1\2[REDACTED]", value)
    return _BEARER_PATTERN.sub(r"\1 [REDACTED]", redacted)


@dataclass(frozen=True, slots=True)
class HandoffOptions:
    include_recent_entries: bool = True
    include_raw_payload: bool = False
    max_entries: int = 30
    expiration_hours: int = 24


@dataclass(frozen=True, slots=True)
class HandoffBundle:
    path: Path
    generated_at: datetime
    expires_at: datetime
    entry_count: int
    payload_count: int


def build_handoff_document(
    workspace: WorkspaceLayout,
    inspector: PacketInspectorState,
    *,
    module_names: Iterable[str] = (),
    options: HandoffOptions | None = None,
    now: datetime | None = None,
) -> dict[str, object]:
    options = options or HandoffOptions()
    generated_at = now or datetime.now(UTC)
    expires_at = generated_at + timedelta(hours=max(1, options.expiration_hours))

    entries: list[dict[str, object]] = []
    payload_count = 0
    if options.include_recent_entries:
        visible = inspector.visible_entries()
        for entry in visible[-max(1, options.max_entries) :]:
            item: dict[str, object] = {
                "timestamp": entry.timestamp.isoformat(),
                "level": entry.level.value,
                "category": redact_secrets(entry.category),
                "message": redact_secrets(entry.message),
                "session_id": redact_secrets(entry.session_id or ""),
                "transport": entry.transport_kind or "",
                "metadata": {
                    redact_secrets(str(key)): redact_secrets(str(value))
                    for key, value in entry.metadata.items()
                },
            }
            if options.include_raw_payload and entry.raw_payload:
                item["raw_payload_hex"] = entry.raw_payload[:64].hex(" ")
                payload_count += 1
            entries.append(item)

    return {
        "format": "protolink-handoff/v1",
        "generated_at": generated_at.isoformat(),
        "expires_at": expires_at.isoformat(),
        "workspace": workspace.root.name,
        "scope": "本机生成，不上传云端、不依赖账号。",
        "credentials_included": False,
        "redacted": True,
        "modules": [redact_secrets(str(name)) for name in module_names],
        "entry_count": len(entries),
        "payload_count": payload_count,
        "entries": entries,
    }


def write_handoff_bundle(
    workspace: WorkspaceLayout,
    inspector: PacketInspectorState,
    *,
    module_names: Iterable[str] = (),
    options: HandoffOptions | None = None,
    now: datetime | None = None,
) -> HandoffBundle:
    options = options or HandoffOptions()
    generated_at = now or datetime.now(UTC)
    document = build_handoff_document(
        workspace,
        inspector,
        module_names=module_names,
        options=options,
        now=generated_at,
    )
    bundle_dir = workspace.exports / "handoff"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    path = bundle_dir / f"protolink-handoff-{generated_at.strftime('%Y%m%d-%H%M%S')}.json"
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
    expires_at = generated_at + timedelta(hours=max(1, options.expiration_hours))
    return HandoffBundle(
        path=path,
        generated_at=generated_at,
        expires_at=expires_at,
        entry_count=int(document["entry_count"]),
        payload_count=int(document["payload_count"]),
    )
