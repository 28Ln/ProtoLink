"""Event waveform data layer.

Pure, side-effect free model that turns real ProtoLink evidence (transport
events, structured log entries, packet-inspector rows, register samples) into a
single time axis for the event waveform page.

Design rules enforced here (see ``design/p8/CLAUDE-CODE-PROMPT.md`` §5):

* No fabricated data. Adapters require the caller to declare provenance
  (``capture`` / ``replay`` / ``example``); payloads are never copied, only a
  short SHA-256 digest is kept.
* Gaps come from the capture source as explicit :class:`WaveGap` spans. This
  module never infers a gap by interpolating or by guessing from idle links.
* Every window operation clamps to a legal span so a ``zoom 0`` or an
  out-of-range pan can not crash the UI or move the cursor by surprise.
* Scaling / units / byte order of a register sample are taken from the real
  :class:`RegisterPoint`, never recomputed downstream.

This module imports nothing from Qt or the UI layer.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from protolink.core.logging import LogLevel, StructuredLogEntry
from protolink.core.packet_inspector import PacketInspectorRow
from protolink.core.register_monitor import RegisterPoint
from protolink.core.transport import MessageDirection, TransportEvent, TransportEventType

# --------------------------------------------------------------------------- #
# Vocabulary
# --------------------------------------------------------------------------- #

LANE_LINK = "link"
LANE_ERROR = "error"
LANE_RULE = "rule"
LANE_SCRIPT = "script"

LANE_IDS: tuple[str, ...] = (LANE_LINK, LANE_ERROR, LANE_RULE, LANE_SCRIPT)

SOURCE_CAPTURE = "capture"
SOURCE_REPLAY = "replay"
SOURCE_EXAMPLE = "example"
SOURCE_LABELS: tuple[str, ...] = (SOURCE_CAPTURE, SOURCE_REPLAY, SOURCE_EXAMPLE)

CAPTURE_GAP = "CAPTURE_GAP"
BUFFER_OVERFLOW = "BUFFER_OVERFLOW"

# Legal zoom span bounds, matching the UI window set (1s / 10s / 60s / 5min).
MIN_SPAN = 0.1
MAX_SPAN = 300.0
BASE_SPAN = 60.0
DEFAULT_PIXEL_BUDGET = 2048


class Severity(StrEnum):
    INFO = "info"
    WARN = "warn"
    ERR = "err"
    RULE = "rule"


SEVERITY_RANK: dict[str, int] = {
    Severity.INFO.value: 0,
    Severity.WARN.value: 1,
    Severity.RULE.value: 2,
    Severity.ERR.value: 3,
}


class LaneKind(StrEnum):
    DIGITAL = "digital"
    ANALOG = "analog"


# --------------------------------------------------------------------------- #
# Records
# --------------------------------------------------------------------------- #


@dataclass(frozen=True, slots=True)
class WaveEvent:
    """One discrete event placed on the shared time axis."""

    event_id: str
    t_monotonic: float
    t_utc: datetime
    lane: str
    kind: str
    severity: str
    label: str
    session_id: str
    frame_ref: str | None = None
    payload_digest: str | None = None
    source: str = SOURCE_CAPTURE


@dataclass(frozen=True, slots=True)
class WaveLane:
    id: str
    label: str
    color_token: str
    visible: bool = True
    kind: LaneKind = LaneKind.DIGITAL


DEFAULT_LANES: tuple[WaveLane, ...] = (
    WaveLane(LANE_LINK, "链路", "blue"),
    WaveLane(LANE_ERROR, "错误", "red"),
    WaveLane(LANE_RULE, "规则", "violet"),
    WaveLane(LANE_SCRIPT, "脚本", "green"),
)


@dataclass(frozen=True, slots=True)
class WaveGap:
    """A span with no capture. Rendered as a hole, never interpolated."""

    start: float
    end: float
    code: str = CAPTURE_GAP


@dataclass(frozen=True, slots=True)
class WaveWindow:
    """Visible time window. All boundary math is clamped and total."""

    start: float
    end: float
    cursor: float
    live: bool = False

    def __post_init__(self) -> None:
        start = _finite(self.start, 0.0)
        end = _finite(self.end, start + BASE_SPAN)
        if end < start:
            start, end = end, start
        span = end - start
        if span < MIN_SPAN:
            end = start + MIN_SPAN
            span = MIN_SPAN
        elif span > MAX_SPAN:
            end = start + MAX_SPAN
            span = MAX_SPAN
        cursor = min(max(_finite(self.cursor, end), start), end)
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)
        object.__setattr__(self, "cursor", cursor)

    @property
    def span(self) -> float:
        return self.end - self.start

    @property
    def zoom(self) -> float:
        """Relative zoom, 1.0 at the 60s default window."""
        return BASE_SPAN / self.span

    def contains(self, t: float) -> bool:
        return self.start <= t <= self.end

    def with_cursor(self, t: float) -> "WaveWindow":
        return WaveWindow(self.start, self.end, t, self.live)

    def zoom_at(self, t: float, factor: float) -> "WaveWindow":
        """Zoom around ``t``; cursor keeps its absolute time when still visible."""
        factor = _finite(factor, 1.0)
        if factor <= 0.0:
            factor = 0.01
        span = _clamp(self.span / factor, MIN_SPAN, MAX_SPAN)
        anchor = _clamp(_finite(t, self.cursor), self.start, self.end)
        fraction = 0.0 if self.span <= 0 else (anchor - self.start) / self.span
        start = anchor - fraction * span
        cursor = _clamp(self.cursor, start, start + span)
        return WaveWindow(start, start + span, cursor, self.live)

    def pan(self, delta: float, bounds: tuple[float, float] | None = None) -> "WaveWindow":
        """Shift the window; span is preserved and cursor stays at absolute time."""
        delta = _finite(delta, 0.0)
        start = self.start + delta
        end = self.end + delta
        if bounds is not None:
            low, high = bounds
            if high < low:
                low, high = high, low
            if high - low >= self.span:
                start = _clamp(start, low, high - self.span)
                end = start + self.span
            else:
                start, end = low, low + self.span
        return WaveWindow(start, end, self.cursor, self.live)

    def fit(self, extent: tuple[float, float] | None) -> "WaveWindow":
        """Fit the window to a data extent; empty extent keeps the cursor."""
        if extent is None:
            return self
        low = _finite(extent[0], self.start)
        high = _finite(extent[1], self.end)
        if high < low:
            low, high = high, low
        span = high - low
        if span < MIN_SPAN:
            high = low + MIN_SPAN
            span = MIN_SPAN
        elif span > MAX_SPAN:
            low = high - MAX_SPAN
            span = MAX_SPAN
        return WaveWindow(low, high, high, False)


@dataclass(frozen=True, slots=True)
class DensityBucket:
    """Aggregated event count for one horizontal pixel when zoomed out."""

    index: int
    start: float
    end: float
    count: int
    severity: str
    first_event_id: str


@dataclass(frozen=True, slots=True)
class Waveform:
    window: WaveWindow
    events: tuple[WaveEvent, ...]
    lanes: tuple[WaveLane, ...]
    gaps: tuple[WaveGap, ...]
    density: tuple[DensityBucket, ...]
    total_input: int
    dropped_out_of_range: int
    dropped_duplicate: int
    dropped_invalid: int
    clock_rollbacks: int
    sample_ratio: int

    @property
    def downsampled(self) -> bool:
        return self.sample_ratio > 1

    @property
    def visible_lane_count(self) -> int:
        return sum(1 for lane in self.lanes if lane.visible and lane.kind == LaneKind.DIGITAL)

    @property
    def lane_ids(self) -> tuple[str, ...]:
        return tuple(lane.id for lane in self.lanes if lane.visible)

    def select_at(self, t: float, tolerance: float) -> WaveEvent | None:
        return select_at(self.events, t, tolerance)


@dataclass(frozen=True, slots=True)
class SignalSample:
    """One decoded register sample bound to a real :class:`RegisterPoint`."""

    sample_id: str
    t_monotonic: float
    t_utc: datetime
    signal_id: str
    value: float
    unit: str
    point_name: str
    byte_order: str
    scale: float
    source: str = SOURCE_CAPTURE


@dataclass(frozen=True, slots=True)
class SignalSeries:
    signal_id: str
    label: str
    unit: str
    color_token: str
    points: tuple[tuple[float, float], ...]
    min_value: float | None
    max_value: float | None
    decimated: bool
    sample_ratio: int
    threshold: float | None = None

    @property
    def empty(self) -> bool:
        return not self.points


@dataclass(frozen=True, slots=True)
class SignalTrack:
    """A register point promoted to a waveform signal (analog lane)."""

    id: str
    label: str
    unit: str = ""
    color_token: str = "gold"
    threshold: float | None = None
    kind: LaneKind = LaneKind.ANALOG


@dataclass(frozen=True, slots=True)
class SignalBuild:
    window: WaveWindow
    series: tuple[SignalSeries, ...]
    total_input: int
    dropped_out_of_range: int
    dropped_invalid: int
    sample_ratio: int


# --------------------------------------------------------------------------- #
# Small pure helpers
# --------------------------------------------------------------------------- #


def _finite(value: Any, fallback: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return fallback
    if math.isnan(number) or math.isinf(number):
        return fallback
    return number


def _clamp(value: float, low: float, high: float) -> float:
    if high < low:
        low, high = high, low
    return min(max(value, low), high)


def _to_utc(value: datetime | None) -> datetime:
    if value is None:
        return datetime.now(UTC)
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def payload_digest(payload: bytes | None) -> str | None:
    """Short SHA-256 prefix; the payload itself is never stored on the axis."""
    if not payload:
        return None
    return hashlib.sha256(bytes(payload)).hexdigest()[:16]


def highest_severity(severities: list[str]) -> str:
    if not severities:
        return Severity.INFO.value
    return max(severities, key=lambda item: SEVERITY_RANK.get(item, 0))


# --------------------------------------------------------------------------- #
# Adapters (real data -> axis records). ``source`` is mandatory by design so a
# replay or an example can never be reported as a live capture.
# --------------------------------------------------------------------------- #

_LOG_LANE_RULES: tuple[tuple[str, str], ...] = (
    ("script", LANE_SCRIPT),
    ("rule", LANE_RULE),
    ("automation", LANE_RULE),
    ("channel", LANE_RULE),
    ("transport.error", LANE_ERROR),
    ("transport.state", LANE_LINK),
    ("transport", LANE_LINK),
)


def _lane_for_category(category: str, level: LogLevel) -> str:
    lowered = (category or "").lower()
    for prefix, lane in _LOG_LANE_RULES:
        if lowered.startswith(prefix):
            return lane
    if level in {LogLevel.ERROR}:
        return LANE_ERROR
    if level == LogLevel.WARNING:
        return LANE_ERROR
    return LANE_LINK


def _severity_for_level(level: LogLevel, lane: str) -> str:
    if lane == LANE_RULE:
        return Severity.RULE.value
    return {
        LogLevel.DEBUG: Severity.INFO.value,
        LogLevel.INFO: Severity.INFO.value,
        LogLevel.WARNING: Severity.WARN.value,
        LogLevel.ERROR: Severity.ERR.value,
    }.get(level, Severity.INFO.value)


def from_transport_event(
    event: TransportEvent,
    *,
    t_monotonic: float,
    source: str,
    frame_ref: str | None = None,
) -> WaveEvent:
    session_id = event.session.session_id
    stamp = _to_utc(event.timestamp)
    digest = None
    if event.message is not None:
        digest = payload_digest(event.message.payload)
        if frame_ref is None:
            frame_ref = event.message.metadata.get("entry_id") if event.message.metadata else None
    if event.event_type == TransportEventType.ERROR:
        lane, kind, severity = LANE_ERROR, "LINK", Severity.ERR.value
        label = event.error or "传输异常"
    elif event.event_type == TransportEventType.STATE_CHANGED:
        lane, kind, severity = LANE_LINK, "STATE", Severity.INFO.value
        label = f"状态 · {event.session.state.value}"
    else:
        direction = event.message.direction if event.message is not None else MessageDirection.INTERNAL
        if direction == MessageDirection.INBOUND:
            kind = "RX"
        elif direction == MessageDirection.OUTBOUND:
            kind = "TX"
        else:
            kind = "INT"
        lane, severity = LANE_LINK, Severity.INFO.value
        size = len(event.message.payload) if event.message is not None else 0
        label = f"{kind} · {size} B"
    return WaveEvent(
        event_id=f"evt:{session_id}:{stamp.isoformat()}:{kind}:{len(label)}",
        t_monotonic=_finite(t_monotonic, 0.0),
        t_utc=stamp,
        lane=lane,
        kind=kind,
        severity=severity,
        label=label,
        session_id=session_id,
        frame_ref=frame_ref,
        payload_digest=digest,
        source=source,
    )


def from_log_entry(
    entry: StructuredLogEntry,
    *,
    t_monotonic: float,
    source: str,
    frame_ref: str | None = None,
) -> WaveEvent:
    lane = _lane_for_category(entry.category, entry.level)
    severity = _severity_for_level(entry.level, lane)
    kind = {
        LANE_RULE: "RULE",
        LANE_SCRIPT: "RUN",
        LANE_ERROR: "EX",
        LANE_LINK: "MSG",
    }[lane]
    return WaveEvent(
        event_id=entry.entry_id,
        t_monotonic=_finite(t_monotonic, 0.0),
        t_utc=_to_utc(entry.timestamp),
        lane=lane,
        kind=kind,
        severity=severity,
        label=entry.message,
        session_id=entry.session_id or "",
        frame_ref=frame_ref or entry.entry_id,
        payload_digest=payload_digest(entry.raw_payload),
        source=source,
    )


def from_packet_row(
    row: PacketInspectorRow,
    *,
    t_monotonic: float,
    source: str,
) -> WaveEvent:
    lane = LANE_ERROR if row.level == LogLevel.ERROR else LANE_LINK
    severity = _severity_for_level(row.level, lane)
    return WaveEvent(
        event_id=row.entry_id,
        t_monotonic=_finite(t_monotonic, 0.0),
        t_utc=_to_utc(row.timestamp),
        lane=lane,
        kind="PKT",
        severity=severity,
        label=row.message,
        session_id=row.session_id or "",
        frame_ref=row.entry_id,
        payload_digest=None,
        source=source,
    )


def from_register_sample(
    point: RegisterPoint,
    value: float | int,
    *,
    t_monotonic: float,
    source: str,
    t_utc: datetime | None = None,
    sample_id: str | None = None,
) -> SignalSample:
    numeric = _finite(value, 0.0)
    return SignalSample(
        sample_id=sample_id or f"{point.name}:{t_monotonic:.6f}",
        t_monotonic=_finite(t_monotonic, 0.0),
        t_utc=_to_utc(t_utc),
        signal_id=point.name,
        value=numeric,
        unit=point.unit,
        point_name=point.name,
        byte_order=point.byte_order.value,
        scale=point.scale,
        source=source,
    )


# --------------------------------------------------------------------------- #
# Builders
# --------------------------------------------------------------------------- #


def build_waveform(
    events: list[WaveEvent] | tuple[WaveEvent, ...] | None,
    *,
    window: WaveWindow,
    lanes: tuple[WaveLane, ...] = DEFAULT_LANES,
    gaps: tuple[WaveGap, ...] | list[WaveGap] = (),
    pixel_budget: int = DEFAULT_PIXEL_BUDGET,
) -> Waveform:
    """Sort, dedupe, clip and (if needed) aggregate events for one window."""
    raw = list(events or ())
    total_input = len(raw)
    clock_rollbacks = _count_rollbacks(raw)

    valid: list[WaveEvent] = []
    dropped_invalid = 0
    for event in raw:
        if not _is_valid_event(event):
            dropped_invalid += 1
            continue
        valid.append(event)

    ordered = sorted(valid, key=lambda item: (item.t_monotonic, item.event_id))

    deduped: list[WaveEvent] = []
    seen: set[str] = set()
    dropped_duplicate = 0
    for event in ordered:
        if event.event_id in seen:
            dropped_duplicate += 1
            continue
        seen.add(event.event_id)
        deduped.append(event)

    extent_events = deduped  # kept for callers that need the full extent
    if extent_events:
        extent = (extent_events[0].t_monotonic, extent_events[-1].t_monotonic)
    else:
        extent = None
    _ = extent

    clipped = [event for event in deduped if window.contains(event.t_monotonic)]
    dropped_out_of_range = len(deduped) - len(clipped)

    budget = max(1, int(pixel_budget))
    density: tuple[DensityBucket, ...] = ()
    sample_ratio = 1
    if len(clipped) > budget:
        density, sample_ratio = _density(clipped, window, budget)

    visible_gaps = _clip_gaps(gaps, window)
    return Waveform(
        window=window,
        events=tuple(clipped),
        lanes=_visible_lanes(lanes),
        gaps=visible_gaps,
        density=density,
        total_input=total_input,
        dropped_out_of_range=dropped_out_of_range,
        dropped_duplicate=dropped_duplicate,
        dropped_invalid=dropped_invalid,
        clock_rollbacks=clock_rollbacks,
        sample_ratio=sample_ratio,
    )


def _is_valid_event(event: WaveEvent) -> bool:
    if not isinstance(event, WaveEvent):
        return False
    if not event.event_id:
        return False
    t = event.t_monotonic
    if not isinstance(t, (int, float)) or math.isnan(t) or math.isinf(t):
        return False
    if not isinstance(event.t_utc, datetime):
        return False
    if event.lane not in LANE_IDS:
        return False
    return True


def _count_rollbacks(events: list[Any]) -> int:
    """Count monotonic-clock decreases in *arrival* order, before sorting."""
    rollbacks = 0
    previous: float | None = None
    for event in events:
        if not isinstance(event, WaveEvent):
            continue
        t = event.t_monotonic
        if not isinstance(t, (int, float)) or math.isnan(t) or math.isinf(t):
            continue
        if previous is not None and t < previous:
            rollbacks += 1
        previous = t
    return rollbacks


def _visible_lanes(lanes: tuple[WaveLane, ...]) -> tuple[WaveLane, ...]:
    by_id: dict[str, WaveLane] = {}
    for lane in lanes:
        if isinstance(lane, WaveLane) and lane.id and lane.id not in by_id:
            by_id[lane.id] = lane
    return tuple(by_id[lane_id] for lane_id in LANE_IDS if lane_id in by_id)


def _clip_gaps(gaps: tuple[WaveGap, ...] | list[WaveGap], window: WaveWindow) -> tuple[WaveGap, ...]:
    clipped: list[WaveGap] = []
    for gap in gaps:
        if not isinstance(gap, WaveGap):
            continue
        start = _finite(gap.start, window.start)
        end = _finite(gap.end, window.end)
        if end < start:
            start, end = end, start
        low = max(start, window.start)
        high = min(end, window.end)
        if high <= low:
            continue
        clipped.append(WaveGap(low, high, gap.code))
    clipped.sort(key=lambda item: (item.start, item.end))
    return tuple(clipped)


def _density(events: list[WaveEvent], window: WaveWindow, budget: int) -> tuple[tuple[DensityBucket, ...], int]:
    span = window.span
    bucket_width = span / budget if budget > 0 else span
    if bucket_width <= 0:
        bucket_width = MIN_SPAN / budget
    buckets: dict[int, list[WaveEvent]] = {}
    for event in events:
        offset = event.t_monotonic - window.start
        index = int(offset / bucket_width)
        if index < 0:
            index = 0
        if index >= budget:
            index = budget - 1
        buckets.setdefault(index, []).append(event)
    density = tuple(
        DensityBucket(
            index=index,
            start=window.start + index * bucket_width,
            end=window.start + (index + 1) * bucket_width,
            count=len(group),
            severity=highest_severity([item.severity for item in group]),
            first_event_id=group[0].event_id,
        )
        for index, group in sorted(buckets.items())
    )
    ratio = max(1, math.ceil(len(events) / max(1, len(buckets))))
    return density, ratio


def select_at(
    events: tuple[WaveEvent, ...] | list[WaveEvent],
    t: float,
    tolerance: float,
) -> WaveEvent | None:
    """Nearest event within ``tolerance`` seconds; ties pick the earlier one."""
    target = _finite(t, 0.0)
    # An infinite tolerance means "any distance"; NaN or negative means none.
    if isinstance(tolerance, (int, float)) and not math.isnan(tolerance) and math.isinf(tolerance):
        tol = math.inf
    else:
        tol = max(0.0, _finite(tolerance, 0.0))
    best: WaveEvent | None = None
    best_delta = math.inf
    for event in events:
        delta = abs(event.t_monotonic - target)
        if delta > tol:
            continue
        if delta < best_delta or (
            delta == best_delta and best is not None and event.t_monotonic < best.t_monotonic
        ):
            best = event
            best_delta = delta
    return best


def waveform_extent(events: tuple[WaveEvent, ...] | list[WaveEvent]) -> tuple[float, float] | None:
    if not events:
        return None
    times = [event.t_monotonic for event in events]
    return (min(times), max(times))


def build_signal_series(
    samples: list[SignalSample] | tuple[SignalSample, ...] | None,
    *,
    window: WaveWindow,
    tracks: tuple[SignalTrack, ...],
    pixel_budget: int = 512,
) -> SignalBuild:
    """Clip and decimate register samples, preserving per-bucket extremes."""
    raw = list(samples or ())
    total_input = len(raw)
    budget = max(1, int(pixel_budget))

    valid: list[SignalSample] = []
    dropped_invalid = 0
    for sample in raw:
        if not isinstance(sample, SignalSample):
            dropped_invalid += 1
            continue
        if not sample.signal_id or not isinstance(sample.t_monotonic, (int, float)):
            dropped_invalid += 1
            continue
        if math.isnan(sample.t_monotonic) or math.isinf(sample.t_monotonic):
            dropped_invalid += 1
            continue
        if math.isnan(sample.value) or math.isinf(sample.value):
            dropped_invalid += 1
            continue
        valid.append(sample)

    clipped = [sample for sample in valid if window.contains(sample.t_monotonic)]
    dropped_out_of_range = len(valid) - len(clipped)

    by_signal: dict[str, list[SignalSample]] = {}
    for sample in clipped:
        by_signal.setdefault(sample.signal_id, []).append(sample)

    series: list[SignalSeries] = []
    overall_ratio = 1
    for track in tracks:
        group = sorted(by_signal.get(track.id, []), key=lambda item: (item.t_monotonic, item.sample_id))
        points, decimated, ratio = _decimate(group, window, budget)
        overall_ratio = max(overall_ratio, ratio)
        values = [value for _t, value in points]
        series.append(
            SignalSeries(
                signal_id=track.id,
                label=track.label,
                unit=track.unit,
                color_token=track.color_token,
                points=tuple(points),
                min_value=min(values) if values else None,
                max_value=max(values) if values else None,
                decimated=decimated,
                sample_ratio=ratio,
                threshold=track.threshold,
            )
        )
    return SignalBuild(
        window=window,
        series=tuple(series),
        total_input=total_input,
        dropped_out_of_range=dropped_out_of_range,
        dropped_invalid=dropped_invalid,
        sample_ratio=overall_ratio,
    )


def _decimate(
    samples: list[SignalSample],
    window: WaveWindow,
    budget: int,
) -> tuple[list[tuple[float, float]], bool, int]:
    if not samples:
        return [], False, 1
    if len(samples) <= budget:
        return [(sample.t_monotonic, sample.value) for sample in samples], False, 1

    span = window.span
    bucket_width = span / budget if span > 0 else MIN_SPAN / budget
    buckets: dict[int, list[SignalSample]] = {}
    for sample in samples:
        index = int((sample.t_monotonic - window.start) / bucket_width)
        index = _clamp_int(index, 0, budget - 1)
        buckets.setdefault(index, []).append(sample)

    points: list[tuple[float, float]] = []
    for index in sorted(buckets):
        group = buckets[index]
        # Keep first, min, max, last in time order so spikes survive decimation.
        first = group[0]
        last = group[-1]
        low = min(group, key=lambda item: item.value)
        high = max(group, key=lambda item: item.value)
        keep = sorted({id(item): item for item in (first, low, high, last)}.values(), key=lambda item: item.t_monotonic)
        for sample in keep:
            points.append((sample.t_monotonic, sample.value))
    ratio = max(1, math.ceil(len(samples) / max(1, len(buckets))))
    return points, True, ratio


def _clamp_int(value: int, low: int, high: int) -> int:
    if high < low:
        low, high = high, low
    return min(max(value, low), high)


__all__ = [
    "BUFFER_OVERFLOW",
    "BASE_SPAN",
    "CAPTURE_GAP",
    "DEFAULT_LANES",
    "DEFAULT_PIXEL_BUDGET",
    "DensityBucket",
    "LANE_ERROR",
    "LANE_IDS",
    "LANE_LINK",
    "LANE_RULE",
    "LANE_SCRIPT",
    "LaneKind",
    "MAX_SPAN",
    "MIN_SPAN",
    "SOURCE_CAPTURE",
    "SOURCE_EXAMPLE",
    "SOURCE_LABELS",
    "SOURCE_REPLAY",
    "Severity",
    "SignalBuild",
    "SignalSample",
    "SignalSeries",
    "SignalTrack",
    "WaveEvent",
    "WaveGap",
    "WaveLane",
    "WaveWindow",
    "Waveform",
    "build_signal_series",
    "build_waveform",
    "from_log_entry",
    "from_packet_row",
    "from_register_sample",
    "from_transport_event",
    "highest_severity",
    "payload_digest",
    "select_at",
    "waveform_extent",
]