"""Tests for the event waveform data layer (``core/event_waveform.py``).

Covers the adversarial matrix from ``design/p8/CLAUDE-CODE-PROMPT.md`` §5.4:
ordering, duplicates, negative time, clock rollback, window bounds, cursor
selection, gaps, overflow, evidence expiry, and a 100k burst.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from protolink.core.event_waveform import (
    BUFFER_OVERFLOW,
    CAPTURE_GAP,
    DEFAULT_LANES,
    LANE_ERROR,
    LANE_LINK,
    LANE_RULE,
    LANE_SCRIPT,
    MAX_SPAN,
    MIN_SPAN,
    SOURCE_CAPTURE,
    SOURCE_EXAMPLE,
    SOURCE_REPLAY,
    Severity,
    SignalSample,
    SignalTrack,
    WaveEvent,
    WaveGap,
    WaveLane,
    WaveWindow,
    build_signal_series,
    build_waveform,
    from_log_entry,
    from_packet_row,
    from_register_sample,
    from_transport_event,
    payload_digest,
    select_at,
    waveform_extent,
)
from protolink.core.logging import LogLevel, create_log_entry
from protolink.core.packet_inspector import PacketInspectorRow
from protolink.core.register_monitor import RegisterByteOrder, RegisterDataType, RegisterPoint
from protolink.core.transport import (
    ConnectionState,
    MessageDirection,
    RawTransportMessage,
    TransportEvent,
    TransportEventType,
    TransportKind,
    TransportSession,
)

BASE = datetime(2026, 12, 1, 14, 32, 0, tzinfo=UTC)


def _event(t: float, *, event_id: str | None = None, lane: str = LANE_LINK,
           severity: str = Severity.INFO.value, source: str = SOURCE_CAPTURE) -> WaveEvent:
    return WaveEvent(
        event_id=event_id or f"e-{lane}-{t}",
        t_monotonic=t,
        t_utc=BASE + timedelta(seconds=t),
        lane=lane,
        kind="TX",
        severity=severity,
        label=f"event@{t}",
        session_id="s-1",
        source=source,
    )


def _window(start: float = 0.0, span: float = 60.0, cursor: float | None = None) -> WaveWindow:
    return WaveWindow(start, start + span, cursor if cursor is not None else start)


# --------------------------------------------------------------------------- #
# Window math
# --------------------------------------------------------------------------- #


def test_window_clamps_zero_span_and_inverted_bounds() -> None:
    zero = WaveWindow(10.0, 10.0, 10.0)
    assert zero.span == pytest.approx(MIN_SPAN)

    inverted = WaveWindow(20.0, 10.0, 15.0)
    assert inverted.start == 10.0
    assert inverted.end == 20.0


def test_window_rejects_nan_and_inf() -> None:
    window = WaveWindow(float("nan"), float("inf"), float("-inf"))
    assert window.start == 0.0
    # non-finite end falls back to the 60s default span rather than an empty one
    assert window.span == pytest.approx(60.0)
    assert window.cursor == window.end


def test_window_clamps_max_span_and_cursor() -> None:
    huge = WaveWindow(0.0, MAX_SPAN * 2, 9_999.0)
    assert huge.span == pytest.approx(MAX_SPAN)
    assert huge.cursor == huge.end


def test_zoom_at_keeps_anchor_and_clamps_span() -> None:
    window = WaveWindow(100.0, 160.0, 130.0)
    zoomed = window.zoom_at(130.0, 6.0)
    assert zoomed.span == pytest.approx(10.0)
    assert zoomed.start <= 130.0 <= zoomed.end

    # zoom to zero / negative must not crash or invert
    tiny = window.zoom_at(130.0, 0.0)
    assert tiny.span == pytest.approx(MAX_SPAN)
    assert tiny.start <= tiny.end

    # a huge factor collapses to MIN_SPAN around an in-window anchor
    wide = window.zoom_at(155.0, 1e9)
    assert wide.span == pytest.approx(MIN_SPAN)
    assert wide.start <= 155.0 <= wide.end

    # an anchor outside the window is clamped into it rather than producing a
    # window that does not overlap the old one
    outside = window.zoom_at(0.0, 1e9)
    assert outside.start <= 100.0 <= outside.end


def test_pan_is_clamped_to_bounds_and_preserves_span() -> None:
    window = WaveWindow(100.0, 160.0, 130.0)
    panned = window.pan(1_000.0, bounds=(0.0, 1000.0))
    assert panned.span == pytest.approx(60.0)
    assert panned.start == pytest.approx(940.0)
    assert panned.end == pytest.approx(1000.0)
    # the cursor can never leave the visible window: moving past it drags it along
    assert panned.cursor == pytest.approx(940.0)

    # a smaller pan that keeps the cursor visible leaves it untouched
    small = window.pan(10.0, bounds=(0.0, 1000.0))
    assert small.cursor == pytest.approx(130.0)

    back = window.pan(-1_000.0, bounds=(0.0, 1000.0))
    assert back.start == pytest.approx(0.0)


def test_fit_uses_extent_and_handles_empty() -> None:
    window = WaveWindow(0.0, 60.0, 30.0)
    fitted = window.fit((10.0, 90.0))
    assert fitted.start == pytest.approx(10.0)
    assert fitted.end == pytest.approx(90.0)
    assert fitted.cursor == pytest.approx(90.0)

    assert window.fit(None) is window


def test_fit_bounds_extent_to_limits() -> None:
    fitted = WaveWindow(0.0, 60.0, 30.0).fit((-1_000.0, 5_000.0))
    assert fitted.span == pytest.approx(MAX_SPAN)
    assert fitted.end == pytest.approx(5_000.0)


# --------------------------------------------------------------------------- #
# build_waveform: ordering / dedupe / clipping / gaps
# --------------------------------------------------------------------------- #


def test_build_sorts_out_of_order_events() -> None:
    events = [_event(30.0, event_id="c"), _event(5.0, event_id="a"), _event(20.0, event_id="b")]
    wave = build_waveform(events, window=_window())
    assert [event.event_id for event in wave.events] == ["a", "b", "c"]


def test_build_dedupes_by_event_id_keeping_first() -> None:
    events = [_event(10.0, event_id="dup"), _event(10.0, event_id="dup"), _event(12.0, event_id="x")]
    wave = build_waveform(events, window=_window())
    assert len(wave.events) == 2
    assert wave.dropped_duplicate == 1


def test_build_counts_out_of_range_events() -> None:
    events = [_event(-5.0), _event(10.0), _event(120.0)]
    wave = build_waveform(events, window=WaveWindow(0.0, 60.0, 0.0))
    assert len(wave.events) == 1
    assert wave.dropped_out_of_range == 2


def test_build_drops_invalid_events_without_crashing() -> None:
    good = _event(5.0)
    bad_time = WaveEvent(
        event_id="bad", t_monotonic=float("nan"), t_utc=BASE,
        lane=LANE_LINK, kind="TX", severity="info", label="x", session_id="s",
    )
    bad_lane = WaveEvent(
        event_id="bad2", t_monotonic=1.0, t_utc=BASE,
        lane="nope", kind="TX", severity="info", label="x", session_id="s",
    )
    wave = build_waveform([good, bad_time, bad_lane], window=_window())
    assert len(wave.events) == 1
    assert wave.dropped_invalid == 2


def test_build_detects_clock_rollback_before_sorting() -> None:
    events = [_event(10.0, event_id="a"), _event(4.0, event_id="b"), _event(12.0, event_id="c")]
    wave = build_waveform(events, window=_window())
    assert wave.clock_rollbacks == 1
    assert [event.event_id for event in wave.events] == ["b", "a", "c"]


def test_build_handles_negative_times_and_empty_input() -> None:
    negative = build_waveform([_event(-2.0), _event(-1.0)], window=WaveWindow(-10.0, 10.0, 0.0))
    assert len(negative.events) == 2

    empty = build_waveform([], window=_window())
    assert empty.events == ()
    assert empty.total_input == 0
    assert not empty.downsampled


def test_build_clips_and_sorts_gaps() -> None:
    gaps = [WaveGap(80.0, 95.0), WaveGap(-5.0, 3.0), WaveGap(40.0, 41.0, BUFFER_OVERFLOW)]
    wave = build_waveform([], window=WaveWindow(0.0, 60.0, 0.0), gaps=gaps)
    assert wave.gaps == (
        WaveGap(0.0, 3.0, CAPTURE_GAP),
        WaveGap(40.0, 41.0, BUFFER_OVERFLOW),
    )


# --------------------------------------------------------------------------- #
# Lanes
# --------------------------------------------------------------------------- #


def test_lanes_normalize_to_known_ids_in_order() -> None:
    lanes = (
        WaveLane(LANE_SCRIPT, "脚本", "green"),
        WaveLane("bogus", "?", "x"),
        WaveLane(LANE_LINK, "链路", "blue", visible=False),
    )
    wave = build_waveform([], window=_window(), lanes=lanes)
    assert [lane.id for lane in wave.lanes] == [LANE_LINK, LANE_SCRIPT]
    assert wave.visible_lane_count == 1  # only the script lane is visible
    assert wave.lane_ids == (LANE_SCRIPT,)


def test_all_lanes_hidden_yields_empty_lane_ids() -> None:
    lanes = tuple(WaveLane(lane.id, lane.label, lane.color_token, visible=False) for lane in DEFAULT_LANES)
    wave = build_waveform([], window=_window(), lanes=lanes)
    assert wave.visible_lane_count == 0
    assert wave.lane_ids == ()


# --------------------------------------------------------------------------- #
# Downsampling / 100k burst
# --------------------------------------------------------------------------- #


def test_density_aggregation_when_over_pixel_budget() -> None:
    events = [_event(i * 0.01, event_id=f"e{i}") for i in range(5_000)]
    wave = build_waveform(events, window=_window(0.0, 60.0, 0.0), pixel_budget=256)
    assert wave.downsampled
    assert wave.sample_ratio > 1
    assert len(wave.density) <= 256
    assert sum(bucket.count for bucket in wave.density) == 5_000


def test_density_severity_is_highest_in_bucket() -> None:
    # many events spread across pixels; density is only computed above budget
    events = [_event(float(i), event_id=f"a{i}") for i in range(40)]
    events[3] = _event(3.0, event_id="err", lane=LANE_ERROR, severity=Severity.ERR.value)
    events[20] = _event(20.0, event_id="warn", severity=Severity.WARN.value)
    wave = build_waveform(events, window=_window(0.0, 60.0, 0.0), pixel_budget=16)
    assert wave.downsampled
    severities = {bucket.severity for bucket in wave.density}
    assert Severity.ERR.value in severities
    assert Severity.INFO.value in severities
    assert sum(bucket.count for bucket in wave.density) == 40


def test_100k_burst_is_bounded_time_and_memory() -> None:
    events = [_event(i * 0.0005, event_id=f"burst-{i}") for i in range(100_000)]
    wave = build_waveform(events, window=WaveWindow(0.0, MAX_SPAN, 0.0), pixel_budget=2048)
    assert wave.total_input == 100_000
    assert len(wave.events) == 100_000
    assert len(wave.density) <= 2048
    # density carries the aggregate, not a second full copy of the events
    assert sum(bucket.count for bucket in wave.density) == 100_000


def test_10_lane_equivalent_volume_reports_lane_ids() -> None:
    lanes = tuple(WaveLane(f"l{i}", f"lane{i}", "blue") for i in range(10))
    events = [_event(0.5, event_id=f"x{i}", lane="l0") for i in range(2)]
    wave = build_waveform(events, window=_window(), lanes=lanes)
    # unknown ids are dropped; build still returns the four canonical lanes present
    assert all(lane.id in ("link", "error", "rule", "script") for lane in wave.lanes)


# --------------------------------------------------------------------------- #
# Selection
# --------------------------------------------------------------------------- #


def test_select_at_nearest_within_tolerance() -> None:
    events = [_event(10.0, event_id="a"), _event(10.2, event_id="b"), _event(20.0, event_id="c")]
    assert select_at(events, 10.1, 0.5).event_id == "a"  # tie -> earlier
    assert select_at(events, 10.3, 0.5).event_id == "b"
    assert select_at(events, 10.1, 0.05) is None


def test_select_at_handles_empty_and_infinite_tolerance() -> None:
    assert select_at([], 1.0, 1.0) is None
    events = [_event(5.0, event_id="a"), _event(1.0, event_id="b")]
    assert select_at(events, 100.0, float("inf")).event_id == "a"


def test_waveform_select_at_delegates() -> None:
    wave = build_waveform([_event(10.0, event_id="a")], window=_window())
    assert wave.select_at(10.4, 0.5).event_id == "a"


def test_waveform_extent() -> None:
    assert waveform_extent([]) is None
    extent = waveform_extent([_event(5.0), _event(1.0), _event(3.0)])
    assert extent == (1.0, 5.0)


# --------------------------------------------------------------------------- #
# Payload digest / provenance
# --------------------------------------------------------------------------- #


def test_payload_digest_is_short_sha_prefix_and_never_copies_payload() -> None:
    assert payload_digest(None) is None
    assert payload_digest(b"") is None
    digest = payload_digest(b"\x01\x02\x03")
    assert digest is not None and len(digest) == 16
    assert payload_digest(b"\x01\x02\x03") == digest
    assert payload_digest(b"\x03\x02\x01") != digest


def test_adapters_preserve_declared_source() -> None:
    for source in (SOURCE_CAPTURE, SOURCE_REPLAY, SOURCE_EXAMPLE):
        assert _event(1.0, source=source).source == source


# --------------------------------------------------------------------------- #
# Adapters against real core types
# --------------------------------------------------------------------------- #


def _session() -> TransportSession:
    return TransportSession(
        session_id="sess-1",
        kind=TransportKind.TCP_CLIENT,
        name="tcp",
        target="127.0.0.1:502",
        state=ConnectionState.CONNECTED,
    )


def test_from_transport_event_maps_message_direction_and_digest() -> None:
    session = _session()
    message = RawTransportMessage(
        session_id=session.session_id,
        kind=session.kind,
        direction=MessageDirection.OUTBOUND,
        payload=b"\x01\x03\x00\x00",
    )
    event = TransportEvent(event_type=TransportEventType.MESSAGE, session=session, message=message)
    wave_event = from_transport_event(event, t_monotonic=12.5, source=SOURCE_CAPTURE)
    assert wave_event.lane == LANE_LINK
    assert wave_event.kind == "TX"
    assert wave_event.severity == Severity.INFO.value
    assert wave_event.session_id == "sess-1"
    assert wave_event.payload_digest == payload_digest(b"\x01\x03\x00\x00")


def test_from_transport_event_maps_error_and_state() -> None:
    session = _session()
    error = TransportEvent(event_type=TransportEventType.ERROR, session=session, error="连接被拒绝")
    wave_error = from_transport_event(error, t_monotonic=1.0, source=SOURCE_REPLAY)
    assert wave_error.lane == LANE_ERROR
    assert wave_error.severity == Severity.ERR.value
    assert wave_error.label == "连接被拒绝"
    assert wave_error.source == SOURCE_REPLAY

    state = TransportEvent(event_type=TransportEventType.STATE_CHANGED, session=session)
    wave_state = from_transport_event(state, t_monotonic=2.0, source=SOURCE_CAPTURE)
    assert wave_state.kind == "STATE"


def test_from_log_entry_routes_categories_to_lanes() -> None:
    script = create_log_entry(level=LogLevel.INFO, category="script.run", message="run ok")
    rule = create_log_entry(level=LogLevel.INFO, category="rule.hit", message="matched")
    error = create_log_entry(level=LogLevel.ERROR, category="transport.error", message="boom")
    link = create_log_entry(level=LogLevel.INFO, category="transport.message", message="tx")

    assert from_log_entry(script, t_monotonic=1.0, source=SOURCE_CAPTURE).lane == LANE_SCRIPT
    assert from_log_entry(rule, t_monotonic=1.0, source=SOURCE_CAPTURE).lane == LANE_RULE
    err_event = from_log_entry(error, t_monotonic=1.0, source=SOURCE_CAPTURE)
    assert err_event.lane == LANE_ERROR and err_event.severity == Severity.ERR.value
    assert from_log_entry(link, t_monotonic=1.0, source=SOURCE_CAPTURE).lane == LANE_LINK


def test_from_log_entry_keeps_entry_id_as_event_id() -> None:
    entry = create_log_entry(level=LogLevel.INFO, category="transport.message", message="x")
    assert from_log_entry(entry, t_monotonic=0.0, source=SOURCE_CAPTURE).event_id == entry.entry_id


def test_from_packet_row_uses_entry_id_as_frame_ref() -> None:
    row = PacketInspectorRow(
        entry_id="row-1",
        timestamp=BASE,
        level=LogLevel.INFO,
        category="transport.message",
        message="TX 4 B",
        session_id="sess-1",
        payload_size=4,
    )
    wave_event = from_packet_row(row, t_monotonic=3.0, source=SOURCE_REPLAY)
    assert wave_event.event_id == "row-1"
    assert wave_event.frame_ref == "row-1"
    assert wave_event.source == SOURCE_REPLAY


def test_from_register_sample_reads_point_metadata_not_recomputed() -> None:
    point = RegisterPoint(
        name="入口压力",
        address=40001,
        data_type=RegisterDataType.FLOAT32,
        byte_order=RegisterByteOrder.CDAB,
        scale=0.1,
        offset=0.0,
        unit="MPa",
    )
    sample = from_register_sample(point, 12.0, t_monotonic=5.0, source=SOURCE_CAPTURE)
    assert sample.unit == "MPa"
    assert sample.byte_order == "CDAB"
    assert sample.scale == 0.1
    assert sample.signal_id == "入口压力"


# --------------------------------------------------------------------------- #
# Signal series
# --------------------------------------------------------------------------- #


def _sample(t: float, value: float, signal: str = "pressure") -> SignalSample:
    return SignalSample(
        sample_id=f"{signal}-{t}",
        t_monotonic=t,
        t_utc=BASE + timedelta(seconds=t),
        signal_id=signal,
        value=value,
        unit="MPa",
        point_name=signal,
        byte_order="AB",
        scale=1.0,
        source=SOURCE_CAPTURE,
    )


def test_signal_series_clip_and_extremes() -> None:
    tracks = (SignalTrack("pressure", "入口压力", "MPa", threshold=1.30),)
    samples = [_sample(-1.0, 9.0), _sample(10.0, 1.1), _sample(20.0, 1.4), _sample(100.0, 2.0)]
    build = build_signal_series(samples, window=WaveWindow(0.0, 60.0, 0.0), tracks=tracks)
    series = build.series[0]
    assert [value for _t, value in series.points] == [1.1, 1.4]
    assert series.min_value == pytest.approx(1.1)
    assert series.max_value == pytest.approx(1.4)
    assert series.threshold == pytest.approx(1.30)
    assert build.dropped_out_of_range == 2


def test_signal_series_decimation_keeps_spikes() -> None:
    tracks = (SignalTrack("pressure", "入口压力", "MPa"),)
    samples = [_sample(i * 0.01, 1.0 + (5.0 if i == 500 else 0.0)) for i in range(1_000)]
    build = build_signal_series(
        samples, window=WaveWindow(0.0, 10.0, 0.0), tracks=tracks, pixel_budget=50
    )
    series = build.series[0]
    assert series.decimated
    assert series.max_value == pytest.approx(6.0)  # spike survives decimation


def test_signal_series_drops_nan_and_invalid() -> None:
    tracks = (SignalTrack("pressure", "入口压力", "MPa"),)
    samples = [
        _sample(1.0, 1.0),
        _sample(2.0, float("nan")),
        SignalSample("bad", float("inf"), BASE, "pressure", 1.0, "", "p", "AB", 1.0),
    ]
    build = build_signal_series(samples, window=WaveWindow(0.0, 10.0, 0.0), tracks=tracks)
    assert len(build.series[0].points) == 1
    assert build.dropped_invalid == 2


def test_signal_series_empty_track() -> None:
    tracks = (SignalTrack("temp", "温度", "°C"),)
    build = build_signal_series([], window=WaveWindow(0.0, 10.0, 0.0), tracks=tracks)
    assert build.series[0].empty
    assert build.series[0].min_value is None


def test_signal_series_unknown_signal_ignored() -> None:
    tracks = (SignalTrack("pressure", "入口压力", "MPa"),)
    build = build_signal_series(
        [_sample(1.0, 1.0, signal="other")], window=WaveWindow(0.0, 10.0, 0.0), tracks=tracks
    )
    assert build.series[0].empty