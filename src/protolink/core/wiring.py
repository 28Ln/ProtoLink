from __future__ import annotations

from collections.abc import Callable

from protolink.core.app_logging import get_application_logger
from protolink.core.event_bus import EventBus
from protolink.core.evidence import EvidenceKind, EvidenceLedger
from protolink.core.logging import InMemoryLogStore, StructuredLogEntry, create_log_entry_from_transport_event
from protolink.core.packet_inspector import PacketInspectorState
from protolink.core.transport import (
    ConnectionState,
    MessageDirection,
    TransportAdapter,
    TransportEvent,
    TransportEventType,
)

logger = get_application_logger("core.wiring")


def _evidence_kind_for_event(event: TransportEvent) -> EvidenceKind:
    if event.event_type == TransportEventType.STATE_CHANGED:
        if event.session.state == ConnectionState.CONNECTED:
            return EvidenceKind.SESSION_START
        if event.session.state == ConnectionState.DISCONNECTED:
            return EvidenceKind.SESSION_END
        return EvidenceKind.TRANSPORT_INTERNAL
    if event.event_type == TransportEventType.ERROR:
        return EvidenceKind.TRANSPORT_ERROR
    if event.message is not None:
        if event.message.direction == MessageDirection.OUTBOUND:
            return EvidenceKind.TRANSPORT_TX
        if event.message.direction == MessageDirection.INBOUND:
            return EvidenceKind.TRANSPORT_RX
    return EvidenceKind.TRANSPORT_INTERNAL


def wire_transport_logging(
    event_bus: EventBus,
    log_store: InMemoryLogStore,
    evidence_ledger: EvidenceLedger | None = None,
) -> None:
    def handle_transport_event(event: TransportEvent) -> None:
        entry = create_log_entry_from_transport_event(event)
        log_store.append(entry)
        event_bus.publish(entry)
        if evidence_ledger is None:
            return
        payload = b""
        metadata = {
            "target": event.session.target,
            "transport_kind": event.session.kind.value,
            "event_type": event.event_type.value,
            "state": event.session.state.value,
        }
        if event.message is not None:
            payload = event.message.payload
            metadata["direction"] = event.message.direction.value
        if event.error:
            payload = event.error.encode("utf-8")
            metadata["error"] = event.error
        try:
            evidence_ledger.append(
                kind=_evidence_kind_for_event(event),
                payload=payload,
                trace_id=event.session.session_id,
                session_id=event.session.session_id,
                metadata=metadata,
            )
        except Exception:
            logger.exception("evidence ledger append failed")

    event_bus.subscribe(TransportEvent, handle_transport_event)


def wire_packet_inspector(event_bus: EventBus, inspector: PacketInspectorState) -> None:
    event_bus.subscribe(StructuredLogEntry, inspector.append)


def bind_transport_to_event_bus(
    adapter: TransportAdapter,
    event_bus: EventBus,
    dispatch: Callable[[Callable[[], None]], None] | None = None,
) -> None:
    if dispatch is None:
        adapter.set_event_handler(event_bus.publish)
        return

    def publish_transport_event(event: TransportEvent) -> None:
        dispatch(lambda: event_bus.publish(event))

    adapter.set_event_handler(publish_transport_event)
