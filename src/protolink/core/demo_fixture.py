from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

DEMO_FIXTURE_SCHEMA = "protolink-demo-session-v1"
DEMO_FIXTURE_ENV = "PROTOLINK_DEMO_FIXTURE"


class DemoFixtureError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class DemoMetrics:
    active_sessions: int
    today_frames: int
    anomalies: int
    evidence_percent: int


@dataclass(frozen=True, slots=True)
class DemoSessionRow:
    target: str
    state: str
    time: str
    frames: str


@dataclass(frozen=True, slots=True)
class DemoHealthGroup:
    area: str
    count: int


@dataclass(frozen=True, slots=True)
class DemoRisk:
    level: str
    time: str
    category: str
    detail: str
    source: str


@dataclass(frozen=True, slots=True)
class DemoEvidence:
    used_mb: int
    records: int
    sampling: str
    retention: str


@dataclass(frozen=True, slots=True)
class DemoRuntime:
    link: str
    rtt: str
    rx_tx: str
    last_error: str


@dataclass(frozen=True, slots=True)
class DemoSessionFixture:
    schema_version: str
    source: str
    workspace_name: str
    workspace_path: str
    metrics: DemoMetrics
    sessions: tuple[DemoSessionRow, ...]
    module_health: tuple[DemoHealthGroup, ...]
    risks: tuple[DemoRisk, ...]
    evidence: DemoEvidence
    runtime: DemoRuntime
    waveform: tuple[int, ...]
    chart_buckets: tuple[int, ...]


def default_demo_fixture_path() -> Path:
    override = os.environ.get(DEMO_FIXTURE_ENV, "").strip()
    if override:
        return Path(override).expanduser().resolve()
    return (
        Path(__file__).resolve().parent.parent
        / "resources"
        / "fixtures"
        / "demo-session.json"
    )


def _require_mapping(value: object, name: str) -> dict:
    if not isinstance(value, dict):
        raise DemoFixtureError(f"{name} must be a JSON object")
    return value


def _require_list(value: object, name: str) -> list:
    if not isinstance(value, list):
        raise DemoFixtureError(f"{name} must be a JSON array")
    return value


def _require_str(value: object, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DemoFixtureError(f"{name} must be a non-empty string")
    return value


def _require_int(value: object, name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise DemoFixtureError(f"{name} must be an integer")
    return value


def load_demo_session(path: Path | None = None) -> DemoSessionFixture:
    fixture_path = path or default_demo_fixture_path()
    try:
        payload = json.loads(fixture_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DemoFixtureError(f"cannot read demo fixture {fixture_path}: {exc}") from exc
    data = _require_mapping(payload, "fixture")
    if data.get("schema_version") != DEMO_FIXTURE_SCHEMA:
        raise DemoFixtureError(f"unsupported demo fixture schema: {data.get('schema_version')!r}")

    workspace = _require_mapping(data.get("workspace"), "workspace")
    metrics = _require_mapping(data.get("metrics"), "metrics")
    evidence = _require_mapping(data.get("evidence"), "evidence")
    runtime = _require_mapping(data.get("runtime"), "runtime")

    sessions = tuple(
        DemoSessionRow(
            target=_require_str(row.get("target"), "sessions[].target"),
            state=_require_str(row.get("state"), "sessions[].state"),
            time=_require_str(row.get("time"), "sessions[].time"),
            frames=_require_str(row.get("frames"), "sessions[].frames"),
        )
        for row in (
            _require_mapping(item, "sessions[]")
            for item in _require_list(data.get("sessions"), "sessions")
        )
    )
    health = tuple(
        DemoHealthGroup(
            area=_require_str(row.get("area"), "module_health[].area"),
            count=_require_int(row.get("count"), "module_health[].count"),
        )
        for row in (
            _require_mapping(item, "module_health[]")
            for item in _require_list(data.get("module_health"), "module_health")
        )
    )
    risks = tuple(
        DemoRisk(
            level=_require_str(row.get("level"), "risks[].level"),
            time=_require_str(row.get("time"), "risks[].time"),
            category=_require_str(row.get("category"), "risks[].category"),
            detail=_require_str(row.get("detail"), "risks[].detail"),
            source=_require_str(row.get("source"), "risks[].source"),
        )
        for row in (
            _require_mapping(item, "risks[]")
            for item in _require_list(data.get("risks"), "risks")
        )
    )

    waveform = tuple(_require_int(item, "waveform[]") for item in _require_list(data.get("waveform"), "waveform"))
    chart_buckets = tuple(
        _require_int(item, "chart_buckets[]") for item in _require_list(data.get("chart_buckets"), "chart_buckets")
    )
    if len(chart_buckets) != 24:
        raise DemoFixtureError("chart_buckets must contain 24 values")

    return DemoSessionFixture(
        schema_version=DEMO_FIXTURE_SCHEMA,
        source=_require_str(data.get("source"), "source"),
        workspace_name=_require_str(workspace.get("name"), "workspace.name"),
        workspace_path=_require_str(workspace.get("path"), "workspace.path"),
        metrics=DemoMetrics(
            active_sessions=_require_int(metrics.get("active_sessions"), "metrics.active_sessions"),
            today_frames=_require_int(metrics.get("today_frames"), "metrics.today_frames"),
            anomalies=_require_int(metrics.get("anomalies"), "metrics.anomalies"),
            evidence_percent=_require_int(metrics.get("evidence_percent"), "metrics.evidence_percent"),
        ),
        sessions=sessions,
        module_health=health,
        risks=risks,
        evidence=DemoEvidence(
            used_mb=_require_int(evidence.get("used_mb"), "evidence.used_mb"),
            records=_require_int(evidence.get("records"), "evidence.records"),
            sampling=_require_str(evidence.get("sampling"), "evidence.sampling"),
            retention=_require_str(evidence.get("retention"), "evidence.retention"),
        ),
        runtime=DemoRuntime(
            link=_require_str(runtime.get("link"), "runtime.link"),
            rtt=_require_str(runtime.get("rtt"), "runtime.rtt"),
            rx_tx=_require_str(runtime.get("rx_tx"), "runtime.rx_tx"),
            last_error=_require_str(runtime.get("last_error"), "runtime.last_error"),
        ),
        waveform=waveform,
        chart_buckets=chart_buckets,
    )
