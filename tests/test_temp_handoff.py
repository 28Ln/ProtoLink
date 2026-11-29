from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from protolink.core.logging import LogLevel, create_log_entry
from protolink.core.packet_inspector import PacketInspectorState
from protolink.core.temp_handoff import HandoffOptions, build_handoff_document, write_handoff_bundle
from protolink.core.workspace import ensure_workspace_layout


def _make_inspector() -> PacketInspectorState:
    inspector = PacketInspectorState()
    inspector.append(
        create_log_entry(
            level=LogLevel.ERROR,
            category="transport.error",
            message="connect failed: token=supersecret password=hunter2",
            session_id="session-a",
            transport_kind="tcp_client",
            raw_payload=b"\x01\x02\x03",
            metadata={"authorization": "Bearer abc.def.ghi", "function_code": "0x03"},
        )
    )
    return inspector


def test_handoff_is_local_redacted_and_omits_payload_by_default(tmp_path: Path) -> None:
    workspace = ensure_workspace_layout(tmp_path)
    now = datetime(2026, 11, 28, 12, 0, tzinfo=UTC)
    document = build_handoff_document(
        workspace,
        _make_inspector(),
        module_names=("Modbus TCP 调试台",),
        now=now,
    )

    assert document["credentials_included"] is False
    assert document["redacted"] is True
    assert document["entry_count"] == 1
    assert document["payload_count"] == 0
    serialized = json.dumps(document, ensure_ascii=False)
    assert "supersecret" not in serialized
    assert "hunter2" not in serialized
    assert "abc.def.ghi" not in serialized
    assert "[REDACTED]" in serialized
    assert document["expires_at"] == (now + timedelta(hours=24)).isoformat()


def test_handoff_writes_to_workspace_exports_and_can_include_payload(tmp_path: Path) -> None:
    workspace = ensure_workspace_layout(tmp_path)
    result = write_handoff_bundle(
        workspace,
        _make_inspector(),
        options=HandoffOptions(include_raw_payload=True),
    )

    assert result.path.is_file()
    assert result.path.parent == workspace.exports / "handoff"
    assert result.entry_count == 1
    assert result.payload_count == 1
    payload = json.loads(result.path.read_text(encoding="utf-8"))
    assert payload["entries"][0]["raw_payload_hex"] == "01 02 03"
    assert "hunter2" not in result.path.read_text(encoding="utf-8")
