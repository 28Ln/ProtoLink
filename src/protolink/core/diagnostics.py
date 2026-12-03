from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path

from protolink import __version__
from protolink.core.logging import LOG_BUDGET_BYTES, LOG_RETENTION_HOURS
from protolink.core.plugin_manifests import audit_workspace_plugin_manifests
from protolink.core.settings import default_settings_root
from protolink.core.workspace import (
    WORKSPACE_FORMAT_VERSION,
    load_workspace_manifest,
    workspace_manifest_path,
)

DIAGNOSTICS_SCHEMA_VERSION = "protolink-diagnostics-v1"
LOG_WARN_RATIO = 0.8
REQUIRED_WORKSPACE_DIRS = (
    "profiles",
    "devices",
    "rules",
    "scripts",
    "captures",
    "exports",
    "logs",
    "plugins",
)
LARGE_FILE_LIMIT = 10


@dataclass(frozen=True, slots=True)
class DiagnosticsCheck:
    check_id: str
    status: str
    message: str
    details: dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        return {
            "check_id": self.check_id,
            "status": self.status,
            "message": self.message,
            "details": dict(self.details),
        }


@dataclass(frozen=True, slots=True)
class DiagnosticsReport:
    schema_version: str
    generated_at: str
    app_version: str
    base_dir: str
    settings_file: str
    workspace_root: str
    checks: tuple[DiagnosticsCheck, ...]

    @property
    def summary(self) -> dict[str, int]:
        counts = {"PASS": 0, "WARN": 0, "FAIL": 0}
        for check in self.checks:
            counts[check.status] = counts.get(check.status, 0) + 1
        return counts

    @property
    def verdict(self) -> str:
        if self.summary["FAIL"]:
            return "FAIL"
        if self.summary["WARN"]:
            return "WARN"
        return "PASS"

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "generated_at": self.generated_at,
            "app_version": self.app_version,
            "base_dir": self.base_dir,
            "settings_file": self.settings_file,
            "workspace_root": self.workspace_root,
            "verdict": self.verdict,
            "summary": self.summary,
            "checks": [check.to_dict() for check in self.checks],
        }

    def render_text(self) -> str:
        lines = [
            f"ProtoLink diagnostics · {self.verdict}",
            f"版本：{self.app_version}",
            f"基目录：{self.base_dir}",
            f"设置：{self.settings_file}",
            f"工作区：{self.workspace_root}",
            f"汇总：{self.summary['PASS']} PASS / {self.summary['WARN']} WARN / {self.summary['FAIL']} FAIL",
            "",
        ]
        for check in self.checks:
            lines.append(f"[{check.status}] {check.check_id} · {check.message}")
            for key, value in check.details.items():
                lines.append(f"  - {key}: {value}")
        return "\n".join(lines)


def _load_raw_settings(settings_file: Path) -> tuple[dict[str, object] | None, str | None]:
    if not settings_file.exists():
        return None, None
    try:
        payload = json.loads(settings_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        return None, str(exc)
    if not isinstance(payload, dict):
        return None, "settings file must contain a JSON object"
    return payload, None


def _resolve_workspace_root(
    base_dir: Path,
    settings: dict[str, object] | None,
    workspace_override: Path | None,
) -> Path:
    if workspace_override is not None:
        return workspace_override.expanduser().resolve()
    active = settings.get("active_workspace") if isinstance(settings, dict) else None
    if isinstance(active, str) and active.strip():
        return Path(active).expanduser().resolve()
    return (base_dir / "workspace").resolve()


def _directory_stats(path: Path) -> dict[str, object]:
    total_bytes = 0
    file_count = 0
    newest: float | None = None
    oldest: float | None = None
    if not path.exists():
        return {
            "path": str(path),
            "exists": False,
            "bytes": 0,
            "files": 0,
            "newest": None,
            "oldest": None,
        }
    for item in path.rglob("*"):
        if not item.is_file():
            continue
        try:
            stat = item.stat()
        except OSError:
            continue
        total_bytes += stat.st_size
        file_count += 1
        newest = stat.st_mtime if newest is None else max(newest, stat.st_mtime)
        oldest = stat.st_mtime if oldest is None else min(oldest, stat.st_mtime)
    return {
        "path": str(path),
        "exists": True,
        "bytes": total_bytes,
        "files": file_count,
        "newest": datetime.fromtimestamp(newest, UTC).isoformat() if newest is not None else None,
        "oldest": datetime.fromtimestamp(oldest, UTC).isoformat() if oldest is not None else None,
    }


def _large_files(path: Path, limit: int = LARGE_FILE_LIMIT) -> list[dict[str, object]]:
    rows: list[tuple[int, str]] = []
    if not path.exists():
        return []
    for item in path.rglob("*"):
        if not item.is_file():
            continue
        try:
            rows.append((item.stat().st_size, str(item.relative_to(path))))
        except OSError:
            continue
    rows.sort(reverse=True)
    return [{"path": name, "bytes": size} for size, name in rows[:limit]]


def _parse_jsonl(path: Path, required_fields: tuple[str, ...]) -> tuple[bool, int, str | None, str | None]:
    if not path.exists():
        return True, 0, None, None
    count = 0
    first_timestamp: str | None = None
    last_timestamp: str | None = None
    try:
        with path.open("r", encoding="utf-8") as handle:
            for line_number, raw_line in enumerate(handle, start=1):
                if not raw_line.strip():
                    continue
                count += 1
                payload = json.loads(raw_line)
                if not isinstance(payload, dict):
                    return False, count, f"line {line_number} must contain a JSON object", None
                if not all(isinstance(payload.get(name), str) and str(payload.get(name, "")).strip() for name in required_fields):
                    return False, count, f"line {line_number} is missing required fields {required_fields}", None
                timestamp = payload.get("timestamp")
                if isinstance(timestamp, str):
                    first_timestamp = first_timestamp or timestamp
                    last_timestamp = timestamp
    except (OSError, json.JSONDecodeError, TypeError, ValueError, UnicodeDecodeError) as exc:
        return False, count, str(exc), None
    return True, count, None, f"{first_timestamp} -> {last_timestamp}" if first_timestamp else None


def _write_probe(path: Path) -> tuple[bool, str | None]:
    if not path.exists() or not path.is_dir():
        return False, "directory is missing"
    try:
        with tempfile.NamedTemporaryFile(dir=path, prefix=".diagnose-", delete=True):
            return True, None
    except OSError as exc:
        return False, str(exc)


def _is_under_temp(path: Path) -> bool:
    temp_roots = {Path(tempfile.gettempdir()).resolve()}
    temp_env = os.environ.get("TEMP")
    if temp_env:
        temp_roots.add(Path(temp_env).resolve())
    resolved = path.resolve()
    return any(resolved == root or root in resolved.parents for root in temp_roots)


def run_diagnostics(
    base_dir: Path,
    *,
    workspace_override: Path | None = None,
) -> DiagnosticsReport:
    base_dir = base_dir.expanduser().resolve()
    settings_root = default_settings_root(base_dir)
    settings_file = settings_root / "app_settings.json"
    checks: list[DiagnosticsCheck] = []

    settings, settings_error = _load_raw_settings(settings_file)
    if settings_error is not None:
        checks.append(
            DiagnosticsCheck(
                check_id="settings.parse",
                status="FAIL",
                message="设置文件无法解析，启动时会回退默认工作区。",
                details={"settings_file": str(settings_file), "error": settings_error},
            )
        )
    elif settings is None:
        checks.append(
            DiagnosticsCheck(
                check_id="settings.parse",
                status="PASS",
                message="设置文件尚未创建，首次启动会创建默认设置。",
                details={"settings_file": str(settings_file)},
            )
        )
    else:
        checks.append(
            DiagnosticsCheck(
                check_id="settings.parse",
                status="PASS",
                message="设置文件可解析。",
                details={"settings_file": str(settings_file)},
            )
        )

    workspace_root = _resolve_workspace_root(base_dir, settings, workspace_override)
    if _is_under_temp(workspace_root):
        checks.append(
            DiagnosticsCheck(
                check_id="env.paths",
                status="WARN",
                message="工作区位于系统临时目录，重启或清理后可能丢失。",
                details={"workspace_root": str(workspace_root)},
            )
        )
    else:
        checks.append(
            DiagnosticsCheck(
                check_id="env.paths",
                status="PASS",
                message="工作区不在系统临时目录。",
                details={"workspace_root": str(workspace_root)},
            )
        )

    if not workspace_root.exists():
        checks.append(
            DiagnosticsCheck(
                check_id="workspace.exists",
                status="FAIL",
                message="工作区目录不存在，启动会创建空工作区。",
                details={"workspace_root": str(workspace_root)},
            )
        )
    elif not workspace_root.is_dir():
        checks.append(
            DiagnosticsCheck(
                check_id="workspace.exists",
                status="FAIL",
                message="工作区路径不是目录。",
                details={"workspace_root": str(workspace_root)},
            )
        )
    else:
        checks.append(
            DiagnosticsCheck(
                check_id="workspace.exists",
                status="PASS",
                message="工作区目录存在。",
                details={"workspace_root": str(workspace_root)},
            )
        )

    missing_dirs = [name for name in REQUIRED_WORKSPACE_DIRS if not (workspace_root / name).is_dir()]
    checks.append(
        DiagnosticsCheck(
            check_id="workspace.dirs",
            status="FAIL" if missing_dirs else "PASS",
            message="工作区缺少必需目录。" if missing_dirs else "工作区目录齐全。",
            details={"missing": ", ".join(missing_dirs) if missing_dirs else "none"},
        )
    )

    manifest_file = workspace_manifest_path(workspace_root)
    manifest = load_workspace_manifest(workspace_root)
    if manifest is None:
        checks.append(
            DiagnosticsCheck(
                check_id="workspace.manifest",
                status="FAIL",
                message="工作区 manifest 缺失或无法解析。",
                details={"manifest_file": str(manifest_file)},
            )
        )
    elif manifest.format_version != WORKSPACE_FORMAT_VERSION:
        checks.append(
            DiagnosticsCheck(
                check_id="workspace.manifest",
                status="FAIL",
                message="工作区 manifest 版本不匹配。",
                details={
                    "manifest_file": str(manifest_file),
                    "found": manifest.format_version,
                    "expected": WORKSPACE_FORMAT_VERSION,
                },
            )
        )
    else:
        checks.append(
            DiagnosticsCheck(
                check_id="workspace.manifest",
                status="PASS",
                message="工作区 manifest 版本正确。",
                details={"manifest_file": str(manifest_file)},
            )
        )

    if (workspace_root / "workspace").is_dir():
        checks.append(
            DiagnosticsCheck(
                check_id="workspace.nested",
                status="WARN",
                message="检测到 workspace/workspace 嵌套，数据可能被拆到两处。",
                details={"nested": str(workspace_root / "workspace")},
            )
        )
    else:
        checks.append(
            DiagnosticsCheck(
                check_id="workspace.nested",
                status="PASS",
                message="未检测到嵌套工作区。",
                details={},
            )
        )

    logs_dir = workspace_root / "logs"
    transport_log = logs_dir / "transport-events.jsonl"
    ok, count, error, span = _parse_jsonl(
        transport_log,
        ("entry_id", "timestamp", "level", "category", "message"),
    )
    checks.append(
        DiagnosticsCheck(
            check_id="logs.transport",
            status="FAIL" if not ok else "PASS",
            message="传输日志无法解析。" if not ok else f"传输日志可解析，共 {count} 条。",
            details={
                "file": str(transport_log),
                "count": count,
                "bytes": transport_log.stat().st_size if transport_log.exists() else 0,
                "span": span or "n/a",
                "error": error or "none",
            },
        )
    )

    failure_log = logs_dir / "runtime-failure-evidence.jsonl"
    ok, count, error, span = _parse_jsonl(
        failure_log,
        ("entry_id", "timestamp", "source", "code", "message"),
    )
    checks.append(
        DiagnosticsCheck(
            check_id="logs.failure",
            status="FAIL" if not ok else "PASS",
            message="运行失败证据无法解析。" if not ok else f"运行失败证据可解析，共 {count} 条。",
            details={
                "file": str(failure_log),
                "count": count,
                "bytes": failure_log.stat().st_size if failure_log.exists() else 0,
                "span": span or "n/a",
                "error": error or "none",
            },
        )
    )

    logs_stats = _directory_stats(logs_dir)
    logs_bytes = int(logs_stats["bytes"])
    warn_bytes = int(LOG_BUDGET_BYTES * LOG_WARN_RATIO)
    if logs_bytes >= LOG_BUDGET_BYTES:
        budget_status = "FAIL"
        budget_message = "日志已超过 500MB 预算，写入应已停止。"
    elif logs_bytes >= warn_bytes:
        budget_status = "WARN"
        budget_message = "日志已超过 80% 预算，接近停写线。"
    else:
        budget_status = "PASS"
        budget_message = "日志预算正常。"
    checks.append(
        DiagnosticsCheck(
            check_id="storage.budget",
            status=budget_status,
            message=budget_message,
            details={
                "logs_bytes": logs_bytes,
                "logs_limit": LOG_BUDGET_BYTES,
                "warn_at": warn_bytes,
                "captures": _directory_stats(workspace_root / "captures"),
                "exports": _directory_stats(workspace_root / "exports"),
                "profiles": _directory_stats(workspace_root / "profiles"),
                "largest_logs": _large_files(logs_dir),
            },
        )
    )

    cutoff = datetime.now(UTC) - timedelta(hours=LOG_RETENTION_HOURS)
    old_files: list[str] = []
    old_bytes = 0
    for folder in ("logs", "captures", "exports"):
        folder_path = workspace_root / folder
        if not folder_path.exists():
            continue
        for item in folder_path.rglob("*"):
            if not item.is_file():
                continue
            try:
                mtime = datetime.fromtimestamp(item.stat().st_mtime, UTC)
            except OSError:
                continue
            if mtime < cutoff:
                old_files.append(str(item.relative_to(workspace_root)))
                old_bytes += item.stat().st_size
    checks.append(
        DiagnosticsCheck(
            check_id="storage.age",
            status="WARN" if old_files else "PASS",
            message="存在超过 24h 的证据文件；系统不会自动删除。" if old_files else "没有超过 24h 的证据文件。",
            details={
                "retention_hours": LOG_RETENTION_HOURS,
                "old_files": len(old_files),
                "old_bytes": old_bytes,
                "examples": old_files[:5],
            },
        )
    )

    write_results: dict[str, str] = {}
    for folder in ("logs", "captures", "exports"):
        ok, error = _write_probe(workspace_root / folder)
        write_results[folder] = "PASS" if ok else f"FAIL: {error}"
    checks.append(
        DiagnosticsCheck(
            check_id="permissions.write",
            status="FAIL" if any(value != "PASS" for value in write_results.values()) else "PASS",
            message="工作区写入探针失败。" if any(value != "PASS" for value in write_results.values()) else "工作区可写。",
            details=write_results,
        )
    )

    plugin_audit = audit_workspace_plugin_manifests(workspace_root / "plugins", app_version=__version__)
    checks.append(
        DiagnosticsCheck(
            check_id="plugins.manifests",
            status="PASS" if plugin_audit.invalid_manifest_count == 0 else "FAIL",
            message="插件 manifest 全部有效。" if plugin_audit.invalid_manifest_count == 0 else "存在无效插件 manifest。",
            details={
                "valid": plugin_audit.valid_manifest_count,
                "invalid": plugin_audit.invalid_manifest_count,
            },
        )
    )

    return DiagnosticsReport(
        schema_version=DIAGNOSTICS_SCHEMA_VERSION,
        generated_at=datetime.now(UTC).isoformat(),
        app_version=__version__,
        base_dir=str(base_dir),
        settings_file=str(settings_file),
        workspace_root=str(workspace_root),
        checks=tuple(checks),
    )
