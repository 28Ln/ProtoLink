"""Build the release registry without inventing a release.

There is currently no signed installer, no clean-machine install evidence and no
release bundle in ``dist/deliverables``. The registry records that plainly:
status NOT_READY, artifacts empty, signature UNSIGNED with an unapproved
exemption. It is a ledger, not a release announcement.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\build_release_registry.py
"""
from __future__ import annotations

import json
import subprocess
import tomllib
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "registry" / "release-registry.json"
DOC = ROOT / "dist" / "governance" / "views" / "release-registry.md"
DELIVERABLES = ROOT / "dist" / "deliverables"


def _git(*args: str) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), *args], text=True, encoding="utf-8"
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def build() -> dict:
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    artifacts = []
    if DELIVERABLES.exists():
        artifacts = [
            {
                "file": str(path.relative_to(ROOT)).replace("\\", "/"),
                "size_bytes": path.stat().st_size,
            }
            for path in sorted(DELIVERABLES.rglob("*"))
            if path.is_file()
        ]
    commit = _git("rev-parse", "HEAD")
    branch = _git("rev-parse", "--abbrev-ref", "HEAD")
    release = {
        "release_id": f"REL-PL-{version}-DEV",
        "version": version,
        "channel": "development",
        "status": "NOT_READY",
        "commit": commit,
        "branch": branch,
        "generated_at": datetime.now(UTC).isoformat(),
        "artifacts": artifacts,
        "artifact_count": len(artifacts),
        "signature": {
            "status": "UNSIGNED",
            "certificate": None,
            "timestamp": None,
            "exemption": {
                "status": "NOT_APPROVED",
                "reason": "代码签名证书与审批未提供；不得把未签名产物当正式发布。",
                "allowed_for_delivery": False,
            },
        },
        "clean_machine_install": "UNVERIFIED",
        "blockers": [
            "W4/W5/W6 视觉门未闭环（像素 0/16）",
            "无 clean-machine 安装/卸载证据",
            "无正式签名与时间戳",
            "无 dist/deliverables 发布归档",
        ],
    }
    report = {
        "schema_version": "protolink-release-registry-v1",
        "project_id": "PRJ-PROTOLINK-001",
        "current_version": version,
        "releases": [release],
        "summary": {
            "releases": 1,
            "ready": 0,
            "not_ready": 1,
            "signed": 0,
            "unsigned": 1,
            "artifact_files": len(artifacts),
        },
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text(_markdown(report), encoding="utf-8")
    return report


def _markdown(report: dict) -> str:
    release = report["releases"][0]
    lines = [
        "# 发布登记",
        "",
        "> 由 `scripts/build_release_registry.py` 生成；没有产物、签名或干净机证据时只登记 `NOT_READY`，不伪造发布。",
        "",
        "| 字段 | 值 |",
        "|---|---|",
        f"| 版本 | `{release['version']}` |",
        f"| 通道 | `{release['channel']}` |",
        f"| 状态 | **{release['status']}** |",
        f"| 提交 | `{release['commit'][:12]}` |",
        f"| 分支 | `{release['branch']}` |",
        f"| 产物文件 | {release['artifact_count']} |",
        f"| 签名 | **{release['signature']['status']}** |",
        f"| 签名豁免 | {release['signature']['exemption']['status']} |",
        f"| 干净机安装 | {release['clean_machine_install']} |",
        "",
        "## 阻塞",
        "",
    ]
    lines += [f"- {item}" for item in release["blockers"]]
    lines += [
        "",
        "## 产物",
        "",
    ]
    if release["artifacts"]:
        lines += [f"- `{item['file']}`（{item['size_bytes']} bytes）" for item in release["artifacts"]]
    else:
        lines.append("- 无 `dist/deliverables` 产物；本轮不生成发布包。")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    report = build()
    release = report["releases"][0]
    print(
        f"release registry: version={release['version']} status={release['status']} "
        f"artifacts={release['artifact_count']} signature={release['signature']['status']}"
    )
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(f"wrote {DOC.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
