from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from protolink.core.demo_fixture import DemoFixtureError, load_demo_session

DEFAULT_OUTPUT = ROOT / "dist/verify/demo/fixture-parity.json"
DEFAULT_PROTOTYPE = ROOT / "design/p8/set-a/index.html"
DEFAULT_AUDIT = ROOT / "dist/verify/demo/gui-layout-audit.json"


def _check(checks: list[dict[str, object]], check_id: str, ok: bool, message: str, details=None) -> None:
    checks.append(
        {
            "check_id": check_id,
            "status": "PASS" if ok else "FAIL",
            "message": message,
            "details": details or {},
        }
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="校验 demo fixture、原型常量与 demo 渲染产物是否同源。")
    parser.add_argument("--fixture", default="", help="默认读取包内 resources/fixtures/demo-session.json")
    parser.add_argument("--prototype", default=str(DEFAULT_PROTOTYPE))
    parser.add_argument("--audit-json", default=str(DEFAULT_AUDIT))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    args = parser.parse_args(argv)

    checks: list[dict[str, object]] = []
    try:
        fixture = load_demo_session(Path(args.fixture) if args.fixture else None)
    except DemoFixtureError as exc:
        checks.append(
            {
                "check_id": "fixture.schema",
                "status": "FAIL",
                "message": str(exc),
                "details": {},
            }
        )
        report = {"ok": False, "checks": checks}
        _write(Path(args.output), report)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 3

    _check(checks, "fixture.schema", True, "demo fixture schema 可解析。", {"source": fixture.source})
    _check(
        checks,
        "fixture.health_sum",
        sum(group.count for group in fixture.module_health) == 16,
        "模块健康分组总数应为 16。",
        {"sum": sum(group.count for group in fixture.module_health)},
    )
    _check(
        checks,
        "fixture.chart_sum",
        sum(fixture.chart_buckets) == fixture.metrics.today_frames,
        "chart_buckets 合计应等于今日帧。",
        {"sum": sum(fixture.chart_buckets), "today_frames": fixture.metrics.today_frames},
    )

    prototype_path = Path(args.prototype)
    if not prototype_path.exists():
        _check(checks, "prototype.exists", False, "原型文件不存在。", {"path": str(prototype_path)})
    else:
        text = prototype_path.read_text(encoding="utf-8")
        _check(checks, "prototype.exists", True, "原型文件存在。", {"path": str(prototype_path)})
        _check(
            checks,
            "prototype.page_count",
            "16 模块 · 16 页" in text,
            "原型模块健康标题应为 16 模块 / 16 页。",
        )
        _check(
            checks,
            "prototype.evidence_209",
            "209 MB" in text,
            "原型证据使用量应为 209 MB。",
        )
        metrics_pattern = re.search(
            r'const metrics=\[\s*\["活跃会话","(\d+)","[^"]*"\],\s*'
            r'\["今日帧","([\d,]+)","[^"]*"\],\s*'
            r'\["异常","(\d+)","[^"]*"\],\s*'
            r'\["证据完整度","(\d+)","[^"]*"\]',
            text,
        )
        if metrics_pattern is None:
            _check(checks, "prototype.metrics", False, "未能从原型解析 dashboard 指标。")
        else:
            active, frames, anomalies, integrity = metrics_pattern.groups()
            frames_int = int(frames.replace(",", ""))
            _check(
                checks,
                "prototype.metrics",
                (
                    int(active) == fixture.metrics.active_sessions
                    and frames_int == fixture.metrics.today_frames
                    and int(anomalies) == fixture.metrics.anomalies
                    and int(integrity) == fixture.metrics.evidence_percent
                ),
                "原型 dashboard 指标应与 fixture 一致。",
                {
                    "prototype": {
                        "active_sessions": int(active),
                        "today_frames": frames_int,
                        "anomalies": int(anomalies),
                        "evidence_percent": int(integrity),
                    },
                    "fixture": {
                        "active_sessions": fixture.metrics.active_sessions,
                        "today_frames": fixture.metrics.today_frames,
                        "anomalies": fixture.metrics.anomalies,
                        "evidence_percent": fixture.metrics.evidence_percent,
                    },
                },
            )

    audit_path = Path(args.audit_json)
    if audit_path.exists():
        try:
            audit = json.loads(audit_path.read_text(encoding="utf-8"))
            severity = audit.get("summary", {}).get("highest_severity")
            _check(
                checks,
                "demo.audit",
                severity == "clean",
                "demo 渲染审计应为 clean。",
                {"highest_severity": severity, "path": str(audit_path)},
            )
        except (OSError, json.JSONDecodeError) as exc:
            _check(checks, "demo.audit", False, "demo 渲染审计无法解析。", {"error": str(exc)})
    else:
        _check(checks, "demo.audit", False, "缺少 demo 渲染审计 JSON。", {"path": str(audit_path)})

    report = {
        "ok": all(check["status"] == "PASS" for check in checks),
        "fixture": str(Path(args.fixture)),
        "prototype": str(prototype_path),
        "checks": checks,
    }
    _write(Path(args.output), report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 3


def _write(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
