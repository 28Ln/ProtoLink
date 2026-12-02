"""Asset manifest health: one count, one identity, no silent duplicates."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def test_screenshot_count_matches_canonical_shot_manifest() -> None:
    assets = _load("manifests/asset-manifest.json")
    shots = _load("design/p8/set-a/shots/manifest.json")
    pack = _load("src/protolink/ui/assets/set-a/manifest.json")
    canonical = int(shots["count"])
    assert assets["summary"]["by_type"]["screenshot"] == canonical == 145
    assert len(shots["items"]) == canonical
    assert pack["counts"]["screenshots"] == canonical


def test_asset_hashes_are_unique_and_screenshots_are_present() -> None:
    assets = _load("manifests/asset-manifest.json")["assets"]
    hashes = [item["file_hash"] for item in assets]
    assert len(hashes) == len(set(hashes))
    screenshot_ids = [
        item["source_path"] for item in assets if item["asset_type"] == "screenshot"
    ]
    assert len(screenshot_ids) == 145
    assert all((ROOT / path).exists() for path in screenshot_ids)


def test_pack_font_names_match_generated_qss() -> None:
    pack = _load("src/protolink/ui/assets/set-a/manifest.json")
    qss = (ROOT / "src/protolink/resources/theme_dark.qss").read_text(encoding="utf-8")
    for font in pack["fonts"]:
        assert font in qss, f"declared font missing from QSS: {font}"
