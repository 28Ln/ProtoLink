import asyncio
import json

from protolink.core.event_bus import EventBus
from protolink.core.evidence import (
    EVIDENCE_FILE_NAME,
    EVIDENCE_MANIFEST_FILE,
    EvidenceKind,
    EvidenceLedger,
    read_evidence_bundle_summary,
    verify_evidence_bundle,
)
from protolink.core.logging import InMemoryLogStore
from protolink.core.transport import (
    ConnectionState,
    MessageDirection,
    RawTransportMessage,
    TransportConfig,
    TransportEvent,
    TransportEventType,
    TransportKind,
    TransportSession,
)
from protolink.core.wiring import bind_transport_to_event_bus, wire_transport_logging
from protolink.transports.tcp_client import TcpClientTransportAdapter
from tests.support import TcpEchoServer


def _ledger(tmp_path):
    return EvidenceLedger(tmp_path / "logs" / "evidence-ledger.jsonl")


def test_evidence_ledger_appends_and_verifies_chain(tmp_path) -> None:
    ledger = _ledger(tmp_path)

    ledger.append(kind=EvidenceKind.SESSION_START, payload=b"start", session_id="s1")
    ledger.append(kind=EvidenceKind.TRANSPORT_TX, payload=b"\x01\x03", session_id="s1")
    ledger.append(kind=EvidenceKind.SESSION_END, payload=b"end", session_id="s1")

    result = ledger.verify()

    assert result.ok is True
    assert result.record_count == 3
    assert result.head_hash == ledger.head_hash
    assert ledger.read_summary()["sessions"] == ["s1"]
    assert ledger.read_summary()["kinds"]["transport.tx"] == 1


def test_evidence_ledger_detects_payload_tampering(tmp_path) -> None:
    ledger = _ledger(tmp_path)
    ledger.append(kind=EvidenceKind.TRANSPORT_RX, payload=b"abc", session_id="s1")

    lines = ledger.path.read_text(encoding="utf-8").splitlines()
    payload = json.loads(lines[0])
    payload["payload_ref"] = "inline:00"
    lines[0] = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    ledger.path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    result = ledger.verify()

    assert result.ok is False
    assert "record_hash mismatch" in result.error


def test_evidence_ledger_detects_metadata_tampering(tmp_path) -> None:
    ledger = _ledger(tmp_path)
    ledger.append(kind=EvidenceKind.TRANSPORT_RX, payload=b"abc", session_id="s1")

    lines = ledger.path.read_text(encoding="utf-8").splitlines()
    payload = json.loads(lines[0])
    payload["metadata"] = {"tampered": "true"}
    lines[0] = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    ledger.path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    result = ledger.verify()

    assert result.ok is False
    assert "record_hash mismatch" in result.error


def test_evidence_ledger_reloads_and_continues_chain(tmp_path) -> None:
    path = tmp_path / "logs" / "evidence-ledger.jsonl"
    first = EvidenceLedger(path)
    first.append(kind=EvidenceKind.SESSION_START, payload=b"a", session_id="s1")
    second = EvidenceLedger(path)
    second.append(kind=EvidenceKind.SESSION_END, payload=b"b", session_id="s1")

    result = second.verify()

    assert result.ok is True
    assert result.record_count == 2
    assert second.head_hash != first.head_hash


def test_evidence_export_bundle_roundtrip(tmp_path) -> None:
    ledger = _ledger(tmp_path)
    ledger.append(kind=EvidenceKind.SESSION_START, payload=b"start", session_id="s1")
    ledger.append(kind=EvidenceKind.TRANSPORT_RX, payload=b"\x01\x03", session_id="s1")
    bundle = tmp_path / "exports" / "bundle"

    result = ledger.export_bundle(bundle, app_version="0.2.5")

    assert result.record_count == 2
    assert (bundle / EVIDENCE_FILE_NAME).exists()
    manifest = json.loads((bundle / EVIDENCE_MANIFEST_FILE).read_text(encoding="utf-8"))
    assert manifest["schema_version"] == "protolink-evidence-v1"
    assert manifest["record_count"] == 2
    assert manifest["session_ids"] == ["s1"]
    assert verify_evidence_bundle(bundle)["ok"] is True


def test_evidence_export_detects_file_tampering(tmp_path) -> None:
    ledger = _ledger(tmp_path)
    ledger.append(kind=EvidenceKind.SESSION_START, payload=b"start", session_id="s1")
    bundle = tmp_path / "exports" / "bundle"
    ledger.export_bundle(bundle, app_version="0.2.5")

    with (bundle / EVIDENCE_FILE_NAME).open("a", encoding="utf-8") as handle:
        handle.write("{}\n")

    result = verify_evidence_bundle(bundle)

    assert result["ok"] is False
    assert "sha256 mismatch" in result["error"]


def test_evidence_read_summary(tmp_path) -> None:
    ledger = _ledger(tmp_path)
    ledger.append(kind=EvidenceKind.SESSION_START, payload=b"start", session_id="s1")
    ledger.append(kind=EvidenceKind.AUTOMATION_ACTION, payload=b"\x01", session_id="s1")
    bundle = tmp_path / "exports" / "bundle"
    ledger.export_bundle(bundle, app_version="0.2.5")

    summary = read_evidence_bundle_summary(bundle)

    assert summary["record_count"] == 2
    assert summary["kinds"]["automation.action"] == 1
    assert summary["sessions"] == ["s1"]


def test_wire_transport_logging_feeds_evidence_ledger(tmp_path) -> None:
    bus = EventBus()
    store = InMemoryLogStore()
    ledger = _ledger(tmp_path)
    wire_transport_logging(bus, store, ledger)
    session = TransportSession.new(TransportKind.TCP_CLIENT, "Bench", "127.0.0.1:502")
    bus.publish(TransportEvent(event_type=TransportEventType.STATE_CHANGED, session=session))
    bus.publish(
        TransportEvent(
            event_type=TransportEventType.STATE_CHANGED,
            session=session.with_state(ConnectionState.CONNECTED),
        )
    )
    connected = session.with_state(ConnectionState.CONNECTED)
    bus.publish(
        TransportEvent(
            event_type=TransportEventType.MESSAGE,
            session=connected,
            message=RawTransportMessage(
                session_id=connected.session_id,
                kind=TransportKind.TCP_CLIENT,
                direction=MessageDirection.OUTBOUND,
                payload=b"\x01\x03\x00\x00",
            ),
        )
    )

    summary = ledger.read_summary()

    assert summary["kinds"]["session.start"] == 1
    assert summary["kinds"]["transport.tx"] == 1
    assert len(store) == 3


def test_tcp_loopback_roundtrip_writes_full_evidence_chain(tmp_path) -> None:
    with TcpEchoServer() as server:
        bus = EventBus()
        ledger = EvidenceLedger(tmp_path / "logs" / "evidence-ledger.jsonl")
        wire_transport_logging(bus, InMemoryLogStore(), ledger)
        adapter = TcpClientTransportAdapter()
        bind_transport_to_event_bus(adapter, bus)

        async def scenario() -> None:
            await adapter.open(
                TransportConfig(
                    kind=TransportKind.TCP_CLIENT,
                    name="Bench TCP",
                    target=server.target,
                )
            )
            await adapter.send(b"PING")
            await asyncio.sleep(0.2)
            await adapter.close()

        asyncio.run(scenario())

        summary = ledger.read_summary()

        assert summary["kinds"]["session.start"] == 1
        assert summary["kinds"]["transport.tx"] == 1
        assert summary["kinds"]["transport.rx"] == 1
        assert summary["kinds"]["session.end"] == 1
        assert ledger.verify().ok is True
