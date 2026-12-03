import json

from protolink.core.diagnostics import run_diagnostics
from protolink.core.workspace import ensure_workspace_layout


def _prepare_workspace(base):
    workspace = base / "workspace"
    ensure_workspace_layout(workspace)
    settings_dir = base / ".protolink"
    settings_dir.mkdir(parents=True, exist_ok=True)
    (settings_dir / "app_settings.json").write_text(
        json.dumps(
            {
                "active_workspace": str(workspace),
                "recent_workspaces": [str(workspace)],
            }
        ),
        encoding="utf-8",
    )
    return workspace


def test_diagnostics_passes_for_healthy_workspace(tmp_path, monkeypatch) -> None:
    base = tmp_path / "app"
    _prepare_workspace(base)
    monkeypatch.setattr("protolink.core.diagnostics._is_under_temp", lambda path: False)

    report = run_diagnostics(base)

    assert report.verdict == "PASS"
    assert report.summary == {"PASS": len(report.checks), "WARN": 0, "FAIL": 0}
    assert report.workspace_root.endswith("workspace")


def test_diagnostics_fails_for_corrupt_settings(tmp_path) -> None:
    base = tmp_path / "app"
    settings_dir = base / ".protolink"
    settings_dir.mkdir(parents=True, exist_ok=True)
    (settings_dir / "app_settings.json").write_text("{not-json", encoding="utf-8")

    report = run_diagnostics(base)

    assert report.verdict == "FAIL"
    assert any(check.check_id == "settings.parse" and check.status == "FAIL" for check in report.checks)


def test_diagnostics_fails_for_missing_workspace(tmp_path) -> None:
    base = tmp_path / "app"
    settings_dir = base / ".protolink"
    settings_dir.mkdir(parents=True, exist_ok=True)
    missing = base / "missing-workspace"
    (settings_dir / "app_settings.json").write_text(
        json.dumps({"active_workspace": str(missing)}),
        encoding="utf-8",
    )

    report = run_diagnostics(base)

    assert report.verdict == "FAIL"
    assert any(check.check_id == "workspace.exists" and check.status == "FAIL" for check in report.checks)


def test_diagnostics_fails_for_invalid_transport_log(tmp_path, monkeypatch) -> None:
    base = tmp_path / "app"
    workspace = _prepare_workspace(base)
    (workspace / "logs" / "transport-events.jsonl").write_text("{bad-json}\n", encoding="utf-8")
    monkeypatch.setattr("protolink.core.diagnostics._is_under_temp", lambda path: False)

    report = run_diagnostics(base)

    assert report.verdict == "FAIL"
    assert any(check.check_id == "logs.transport" and check.status == "FAIL" for check in report.checks)


def test_diagnostics_warns_for_temp_workspace(tmp_path, monkeypatch) -> None:
    base = tmp_path / "app"
    _prepare_workspace(base)
    monkeypatch.setattr("protolink.core.diagnostics._is_under_temp", lambda path: True)

    report = run_diagnostics(base)

    assert report.verdict == "WARN"
    assert any(check.check_id == "env.paths" and check.status == "WARN" for check in report.checks)


def test_diagnostics_report_serializes_checks(tmp_path, monkeypatch) -> None:
    base = tmp_path / "app"
    _prepare_workspace(base)
    monkeypatch.setattr("protolink.core.diagnostics._is_under_temp", lambda path: False)

    payload = run_diagnostics(base).to_dict()

    assert payload["schema_version"] == "protolink-diagnostics-v1"
    assert payload["verdict"] == "PASS"
    assert isinstance(payload["checks"], list)
    assert all("check_id" in check and "status" in check for check in payload["checks"])
