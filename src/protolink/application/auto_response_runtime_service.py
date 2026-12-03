from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import Protocol

from protolink.core.auto_response import AutoResponseRule, select_auto_response_action
from protolink.core.app_logging import get_application_logger
from protolink.core.event_bus import EventBus
from protolink.core.evidence import EvidenceKind, EvidenceLedger
from protolink.core.logging import LogLevel, StructuredLogEntry, create_log_entry
from protolink.core.transport import TransportKind

logger = get_application_logger("application.auto_response")


class AutoResponseTarget(Protocol):
    def is_connected(self) -> bool:
        ...

    def send_replay_payload(self, payload: bytes, metadata: Mapping[str, str] | None = None) -> None:
        ...


@dataclass(frozen=True, slots=True)
class AutoResponseRuntimeSnapshot:
    enabled: bool = True
    rule_count: int = 0
    matched_count: int = 0
    last_rule_name: str | None = None
    last_session_id: str | None = None
    last_peer: str | None = None
    last_action_at: datetime | None = None
    last_error: str | None = None


class AutoResponseRuntimeService:
    def __init__(
        self,
        event_bus: EventBus,
        targets: Mapping[TransportKind, object],
        *,
        evidence_ledger: EvidenceLedger | None = None,
    ) -> None:
        self._event_bus = event_bus
        self._targets = dict(targets)
        self._evidence_ledger = evidence_ledger
        self._rules: tuple[AutoResponseRule, ...] = ()
        self._snapshot = AutoResponseRuntimeSnapshot()
        self._listeners: list[Callable[[AutoResponseRuntimeSnapshot], None]] = []
        self._event_bus.subscribe(StructuredLogEntry, self._on_log_entry)

    @property
    def snapshot(self) -> AutoResponseRuntimeSnapshot:
        return self._snapshot

    def subscribe(self, listener: Callable[[AutoResponseRuntimeSnapshot], None]) -> Callable[[], None]:
        self._listeners.append(listener)
        listener(self._snapshot)

        def unsubscribe() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return unsubscribe

    def set_enabled(self, enabled: bool) -> None:
        self._set_snapshot(enabled=enabled, last_error=None)

    def set_rules(self, rules: tuple[AutoResponseRule, ...]) -> None:
        self._rules = tuple(rules)
        self._set_snapshot(rule_count=len(self._rules), last_error=None)

    def clear_rules(self) -> None:
        self.set_rules(())

    def _on_log_entry(self, entry: StructuredLogEntry) -> None:
        if not self._snapshot.enabled:
            return
        if entry.category != "transport.message" or not entry.raw_payload:
            return
        if not _is_inbound_entry(entry):
            return
        if not entry.transport_kind:
            return

        try:
            transport_kind = TransportKind(entry.transport_kind)
        except ValueError:
            return

        target = self._targets.get(transport_kind)
        if target is None:
            return
        if not hasattr(target, "is_connected") or not target.is_connected():
            return
        if not hasattr(target, "send_replay_payload"):
            return
        target_session_id = _target_active_session_id(target)
        if target_session_id and entry.session_id != target_session_id:
            return
        target_peer = _target_selected_peer(target)
        if target_peer and entry.metadata.get("peer") != target_peer:
            return

        action = select_auto_response_action(self._rules, entry.raw_payload)
        if action is None:
            return

        try:
            target.send_replay_payload(
                action.response_payload,
                {
                    "source": "auto_response",
                    "rule_name": action.rule_name,
                    "protocol": action.protocol.value,
                },
            )
        except Exception as exc:
            error_message = f"自动响应发送失败：{exc}"
            self._append_action_evidence(
                action=action,
                entry=entry,
                transport_kind=transport_kind,
                outcome="error",
                error=error_message,
            )
            self._publish_error_log(
                error_message,
                metadata={
                    "rule_name": action.rule_name,
                    "protocol": action.protocol.value,
                    "transport_kind": transport_kind.value,
                },
            )
            self._set_snapshot(last_error=error_message)
            return

        self._set_snapshot(
            matched_count=self._snapshot.matched_count + 1,
            last_rule_name=action.rule_name,
            last_session_id=entry.session_id,
            last_peer=entry.metadata.get("peer"),
            last_action_at=datetime.now(UTC),
            last_error=None,
        )
        self._append_action_evidence(
            action=action,
            entry=entry,
            transport_kind=transport_kind,
            outcome="ok",
            error=None,
        )

    def _append_action_evidence(
        self,
        *,
        action,
        entry: StructuredLogEntry,
        transport_kind: TransportKind,
        outcome: str,
        error: str | None,
    ) -> None:
        if self._evidence_ledger is None:
            return
        metadata = {
            "rule_name": action.rule_name,
            "protocol": action.protocol.value,
            "transport_kind": transport_kind.value,
            "outcome": outcome,
        }
        if error:
            metadata["error"] = error
        try:
            self._evidence_ledger.append(
                kind=EvidenceKind.AUTOMATION_ACTION,
                payload=action.response_payload,
                trace_id=entry.session_id or action.rule_name,
                session_id=entry.session_id,
                metadata=metadata,
            )
        except Exception:
            logger.exception("auto response evidence append failed")

    def _set_snapshot(self, **changes: object) -> None:
        self._snapshot = replace(self._snapshot, **changes)
        self._notify()

    def _publish_error_log(self, message: str, *, metadata: Mapping[str, str] | None = None) -> None:
        self._event_bus.publish(
            create_log_entry(
                level=LogLevel.ERROR,
                category="automation.auto_response.error",
                message=message,
                metadata=metadata,
            )
        )

    def _notify(self) -> None:
        snapshot = self._snapshot
        for listener in list(self._listeners):
            listener(snapshot)


def _target_active_session_id(target: object) -> str | None:
    snapshot = getattr(target, "snapshot", None)
    session_id = getattr(snapshot, "active_session_id", None)
    return session_id if isinstance(session_id, str) and session_id else None


def _target_selected_peer(target: object) -> str | None:
    snapshot = getattr(target, "snapshot", None)
    peer = getattr(snapshot, "selected_client_peer", None)
    return peer if isinstance(peer, str) and peer else None


def _is_inbound_entry(entry: StructuredLogEntry) -> bool:
    direction = str(entry.metadata.get("direction", "")).lower()
    if direction:
        return direction == "inbound"
    message = entry.message.lower()
    return message.startswith("inbound ") or message.startswith("入站")
