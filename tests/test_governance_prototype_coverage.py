from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import prototype_coverage as coverage  # noqa: E402


def test_matrix_expands_to_exactly_twenty_items() -> None:
    definition = coverage.load_json(coverage.DEFINITION_PATH)
    items = coverage.expand_items(definition)
    assert len(items) == 20
    assert sum(1 for item in items if item["state"] == "normal") == 4
    assert sum(1 for item in items if item["state"] != "normal") == 16


def test_expected_filename_distinguishes_normal_and_state() -> None:
    assert coverage.expected_filename("dashboard", {"state": "normal", "theme": "dark", "viewport": "1440"}) == "dashboard-dark-1440.png"
    assert coverage.expected_filename("dashboard", {"state": "empty", "theme": "light", "viewport": "1440"}) == "dashboard-empty-light-1440.png"


def test_manifest_labels_state_shots_as_state_not_component() -> None:
    manifest = coverage.load_json(coverage.MANIFEST_PATH)
    item = next(item for item in manifest["items"] if item["file"] == "event_waveform-empty-dark-1440.png")
    assert item["kind"] == "state"
    assert item["page"] == "event_waveform"
    assert item["state"] == "empty"


def test_current_coverage_report_matches_recomputed_truth() -> None:
    live = coverage.compute_coverage()
    saved = json.loads((ROOT / coverage.REPORT_PATH).read_text(encoding="utf-8"))
    assert saved["product_pages"] == live["product_pages"]
    assert saved["items_per_page"] == live["items_per_page"]
    assert saved["expected_total"] == live["expected_total"]
    assert saved["covered_total"] == live["covered_total"]
    assert saved["coverage_ratio"] == live["coverage_ratio"]
    assert len(live["pages"]) == live["product_pages"]
    for page in live["pages"]:
        assert page["covered"] + len(page["missing_items"]) == live["items_per_page"]
