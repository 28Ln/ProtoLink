"""Contracts for the P3/P4 governance registries."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def test_automation_registry_ids_and_entrypoints_are_unique_and_real() -> None:
    registry = _load("registry/automation-registry.json")
    entries = registry["automations"]
    ids = [entry["automation_id"] for entry in entries]
    assert len(ids) == len(set(ids)) == 13
    assert registry["summary"]["business"] == 6
    assert registry["summary"]["governance"] == 7
    for entry in entries:
        assert (ROOT / entry["entrypoint"]).exists(), entry["entrypoint"]
        assert entry["entrypoint_exists"] is True


def test_ui_progress_matrix_is_16_by_9_with_no_missing_stage() -> None:
    registry = _load("registry/ui-progress-registry.json")
    assert registry["stage_order"] == [f"W{i}" for i in range(9)]
    assert len(registry["pages"]) == 16
    allowed = {"PASS", "PARTIAL", "FAIL", "NOT_STARTED", "BLOCKED", "N/A"}
    for page in registry["pages"]:
        assert set(page["stages"]) == set(registry["stage_order"])
        assert set(page["stages"].values()) <= allowed
        assert page["applicable"] == 8
    assert registry["summary"]["pages_all_applicable_passed"] == 0


def test_release_registry_does_not_fake_a_release() -> None:
    registry = _load("registry/release-registry.json")
    release = registry["releases"][0]
    assert release["status"] == "NOT_READY"
    assert release["signature"]["status"] == "UNSIGNED"
    assert release["signature"]["exemption"]["allowed_for_delivery"] is False
    assert release["artifact_count"] == 0


def test_project_manifest_references_new_registries() -> None:
    manifest = _load("registry/project-manifest.json")
    for key in (
        "automation_registry",
        "ui_progress_registry",
        "release_registry",
        "asset_health_report",
    ):
        assert key in manifest
