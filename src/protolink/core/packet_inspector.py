from __future__ import annotations

import json
from collections import Counter, deque
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum

from protolink.core.logging import (
    LogLevel,
    StructuredLogEntry,
    render_payload_ascii,
    render_payload_hex,
    render_payload_utf8,
)
from protolink.core.modbus_rtu_parser import parse_modbus_rtu_frame, render_modbus_rtu_result
from protolink.core.modbus_tcp_parser import parse_modbus_tcp_frame, render_modbus_tcp_result


class PayloadViewMode(StrEnum):
    HEX = "hex"
    ASCII = "ascii"
    UTF8 = "utf8"


@dataclass(slots=True)
class PacketInspectorFilter:
    level: LogLevel | None = None
    session_id: str | None = None
    category_query: str = ""
    text_query: str = ""


@dataclass(frozen=True, slots=True)
class PacketInspectorRow:
    entry_id: str
    timestamp: datetime
    level: LogLevel
    category: str
    message: str
    session_id: str | None
    payload_size: int


class PacketInspectorState:
    def __init__(self, max_entries: int = 50_000) -> None:
        self._entries: deque[StructuredLogEntry] = deque(maxlen=max_entries)
        self._entry_ids: set[str] = set()
        self._level_counts: Counter[LogLevel] = Counter()
        self._session_counts: Counter[str] = Counter()
        self._listeners: list[Callable[[], None]] = []
        self.filter = PacketInspectorFilter()
        self.payload_view_mode = PayloadViewMode.HEX
        self.selected_entry_id: str | None = None

    def subscribe(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(listener)

        def unsubscribe() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return unsubscribe

    def append(self, entry: StructuredLogEntry) -> None:
        previous_last_id = self._entries[-1].entry_id if self._entries else None
        self._append_entry(entry)
        if not self.filter_is_active() and (
            self.selected_entry_id is None or self.selected_entry_id == previous_last_id
        ):
            self.selected_entry_id = self._entries[-1].entry_id
        else:
            self._sync_selection()
        self._notify()

    def extend(self, entries: Iterable[StructuredLogEntry]) -> None:
        for entry in entries:
            self._append_entry(entry)
        self._sync_selection()
        self._notify()

    def _append_entry(self, entry: StructuredLogEntry) -> None:
        if self._entries.maxlen is not None and len(self._entries) >= self._entries.maxlen:
            if self._entries:
                self._forget_entry(self._entries[0])
                self._entries.popleft()
        self._entries.append(entry)
        self._entry_ids.add(entry.entry_id)
        self._level_counts[entry.level] += 1
        if entry.session_id:
            self._session_counts[entry.session_id] += 1

    def _forget_entry(self, entry: StructuredLogEntry) -> None:
        self._entry_ids.discard(entry.entry_id)
        self._level_counts[entry.level] -= 1
        if entry.session_id:
            self._session_counts[entry.session_id] -= 1
            if self._session_counts[entry.session_id] <= 0:
                del self._session_counts[entry.session_id]

    def set_filter(self, packet_filter: PacketInspectorFilter) -> None:
        self.filter = packet_filter
        self._sync_selection()
        self._notify()

    def clear_filter(self) -> None:
        self.filter = PacketInspectorFilter()
        self._sync_selection()
        self._notify()

    def set_payload_view_mode(self, mode: PayloadViewMode) -> None:
        self.payload_view_mode = mode
        self._notify()

    def select(self, entry_id: str | None) -> None:
        self.selected_entry_id = entry_id
        self._notify()

    def visible_entries(self) -> list[StructuredLogEntry]:
        entries = list(self._entries)
        packet_filter = self.filter
        if not isinstance(packet_filter, PacketInspectorFilter):
            packet_filter = PacketInspectorFilter()
            self.filter = packet_filter

        if packet_filter.level is not None:
            entries = [entry for entry in entries if entry.level == packet_filter.level]

        if packet_filter.session_id:
            entries = [entry for entry in entries if entry.session_id == packet_filter.session_id]

        if packet_filter.category_query.strip():
            query = packet_filter.category_query.strip().lower()
            entries = [entry for entry in entries if query in entry.category.lower()]

        if packet_filter.text_query.strip():
            query = packet_filter.text_query.strip().lower()
            entries = [
                entry
                for entry in entries
                if query in entry.message.lower() or query in self.render_payload(entry).lower()
            ]

        return entries

    def all_entries(self) -> list[StructuredLogEntry]:
        """Every buffered entry, ignoring the active filter (read-only)."""
        return list(self._entries)

    def all_rows(self) -> list[PacketInspectorRow]:
        return [self._row_for_entry(entry) for entry in self._entries]

    def latest_entry(self) -> StructuredLogEntry | None:
        return self._entries[-1] if self._entries else None

    def row_for_entry(self, entry: StructuredLogEntry) -> PacketInspectorRow:
        return self._row_for_entry(entry)

    def rows(self) -> list[PacketInspectorRow]:
        return [self._row_for_entry(entry) for entry in self.visible_entries()]

    @staticmethod
    def _row_for_entry(entry: StructuredLogEntry) -> PacketInspectorRow:
        return PacketInspectorRow(
            entry_id=entry.entry_id,
            timestamp=entry.timestamp,
            level=entry.level,
            category=entry.category,
            message=entry.message,
            session_id=entry.session_id,
            payload_size=len(entry.raw_payload or b""),
        )

    def selected_entry(self) -> StructuredLogEntry | None:
        if self.selected_entry_id is None:
            return None
        for entry in reversed(self._entries):
            if entry.entry_id == self.selected_entry_id:
                return entry
        return None

    def selected_payload_text(self) -> str:
        entry = self.selected_entry()
        if entry is None:
            return ""
        return self.render_payload(entry)

    def selected_metadata_text(self) -> str:
        entry = self.selected_entry()
        if entry is None:
            return ""
        if not entry.metadata:
            return "{}"
        return json.dumps(dict(entry.metadata), ensure_ascii=False, indent=2, sort_keys=True)

    def selected_modbus_rtu_text(self) -> str:
        entry = self.selected_entry()
        if entry is None:
            return "No packet selected."
        return render_modbus_rtu_result(parse_modbus_rtu_frame(entry.raw_payload))

    def selected_protocol_decode_text(self) -> str:
        entry = self.selected_entry()
        if entry is None:
            return "No packet selected."

        tcp_result = parse_modbus_tcp_frame(entry.raw_payload)
        if tcp_result.is_frame:
            return render_modbus_tcp_result(tcp_result)
        return render_modbus_rtu_result(parse_modbus_rtu_frame(entry.raw_payload))

    def counts_by_level(self) -> dict[LogLevel, int]:
        return {level: self._level_counts.get(level, 0) for level in LogLevel}

    def available_session_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._session_counts))

    def filter_is_active(self) -> bool:
        return self.filter != PacketInspectorFilter()

    def render_payload(self, entry: StructuredLogEntry) -> str:
        if self.payload_view_mode == PayloadViewMode.ASCII:
            return render_payload_ascii(entry.raw_payload)
        if self.payload_view_mode == PayloadViewMode.UTF8:
            return render_payload_utf8(entry.raw_payload)
        return render_payload_hex(entry.raw_payload)

    def __len__(self) -> int:
        return len(self._entries)

    def _sync_selection(self) -> None:
        if not self.filter_is_active():
            if not self._entries:
                self.selected_entry_id = None
                return
            if self.selected_entry_id is None or self.selected_entry_id not in self._entry_ids:
                self.selected_entry_id = self._entries[-1].entry_id
            return

        visible_entries = self.visible_entries()
        if not visible_entries:
            self.selected_entry_id = None
            return

        if self.selected_entry_id is None:
            self.selected_entry_id = visible_entries[-1].entry_id
            return

        if any(entry.entry_id == self.selected_entry_id for entry in visible_entries):
            return

        self.selected_entry_id = visible_entries[-1].entry_id

    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()
