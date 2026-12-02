"""Scan tracked text files for high-confidence credentials.

This is a *detector*, not a secret manager. It never prints the matched value:
only path, line, rule name and a redacted prefix. Generic key/value patterns are
reported as REVIEW and do not fail the scan; known token shapes fail.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\scan_secrets.py
"""
from __future__ import annotations

import json
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "governance" / "secret-scan.json"
TEXT_SUFFIXES = {
    ".md", ".py", ".json", ".yaml", ".yml", ".toml", ".txt", ".ps1", ".sh",
    ".ini", ".cfg", ".conf", ".xml", ".html", ".css", ".js", ".ts",
}
HIGH_RULES = {
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "private-key-block": re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"
    ),
    "github-token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "slack-token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    "openai-key": re.compile(r"\bsk-[A-Za-z0-9]{32,}\b"),
}
REVIEW_RULE = re.compile(
    r"(?i)\b(api[_-]?key|secret|access[_-]?token|password)\b\s*[:=]\s*"
    r"[\"'][A-Za-z0-9_\-./+=]{12,}[\"']"
)
MAX_PREVIEW = 8


def _tracked_files() -> list[Path]:
    names = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files"], text=True, encoding="utf-8"
    ).splitlines()
    return [
        ROOT / name
        for name in names
        if (ROOT / name).is_file() and (ROOT / name).suffix.lower() in TEXT_SUFFIXES
    ]


def _redact(value: str) -> str:
    if len(value) <= MAX_PREVIEW:
        return value[:2] + "***"
    return value[:MAX_PREVIEW] + "***"


def scan() -> dict:
    findings: list[dict[str, object]] = []
    reviewed: list[dict[str, object]] = []
    for path in _tracked_files():
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        relative = str(path.relative_to(ROOT)).replace("\\", "/")
        for line_number, line in enumerate(lines, start=1):
            for rule_name, pattern in HIGH_RULES.items():
                match = pattern.search(line)
                if match:
                    findings.append(
                        {
                            "path": relative,
                            "line": line_number,
                            "rule": rule_name,
                            "preview": _redact(match.group(0)),
                        }
                    )
            review = REVIEW_RULE.search(line)
            if review and not any(
                item["path"] == relative and item["line"] == line_number for item in findings
            ):
                reviewed.append(
                    {
                        "path": relative,
                        "line": line_number,
                        "rule": "generic-credential-assignment",
                        "preview": _redact(review.group(0)),
                    }
                )
    report = {
        "schema_version": "protolink-secret-scan-v1",
        "generated_at": datetime.now(UTC).isoformat(),
        "scope": "git track text files",
        "summary": {
            "files_scanned": len(_tracked_files()),
            "high_confidence": len(findings),
            "review": len(reviewed),
            "status": "FAIL" if findings else "PASS",
        },
        "findings": findings,
        "review": reviewed,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    report = scan()
    summary = report["summary"]
    print(
        f"secret scan: files={summary['files_scanned']} "
        f"high={summary['high_confidence']} review={summary['review']} "
        f"status={summary['status']}"
    )
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0 if summary["high_confidence"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
