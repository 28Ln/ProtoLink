"""Audit the Set A asset manifest for duplicates, unused entries and gaps.

This is deliberately a *report* tool: it never deletes assets. The canonical
manifest remains the source of asset identity; this report adds the P2c health
facts (duplicate hashes, reference coverage, font and icon gaps).

Run:
    .\\.venv\\Scripts\\python.exe scripts\\audit_assets.py
    .\\.venv\\Scripts\\python.exe scripts\\audit_assets.py --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "manifests" / "asset-manifest.json"
PACK_MANIFEST = ROOT / "src" / "protolink" / "ui" / "assets" / "set-a" / "manifest.json"
PAGES = ROOT / "src" / "protolink" / "ui" / "assets" / "set-a" / "pages.json"
ICONS = ROOT / "src" / "protolink" / "ui" / "assets" / "set-a" / "icons.json"
OUT = ROOT / "dist" / "governance" / "asset-health.json"
TEXT_SUFFIXES = {".md", ".py", ".json", ".html", ".css", ".yaml", ".yml", ".toml", ".txt"}


def _tracked_text_files() -> list[Path]:
    files = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files"], text=True, encoding="utf-8"
    ).splitlines()
    result: list[Path] = []
    for relative in files:
        path = ROOT / relative
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
            try:
                result.append(path)
            except OSError:
                continue
    return result


def _mentions(files: list[Path], asset: dict) -> tuple[list[str], list[str]]:
    """Return (all references, references outside the canonical manifests)."""
    rel = str(asset.get("source_path", "")).replace("\\", "/")
    filename = str(asset.get("filename", ""))
    all_refs: list[str] = []
    non_manifest_refs: list[str] = []
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if rel not in text and (not filename or filename not in text):
            continue
        relative = str(path.relative_to(ROOT)).replace("\\", "/")
        all_refs.append(relative)
        if relative not in {
            "manifests/asset-manifest.json",
            "design/p8/set-a/shots/manifest.json",
        }:
            non_manifest_refs.append(relative)
    return all_refs, non_manifest_refs


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def build_report() -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assets = manifest.get("assets", [])
    by_hash: dict[str, list[str]] = defaultdict(list)
    for asset in assets:
        by_hash[str(asset.get("file_hash", ""))].append(str(asset.get("asset_id", "")))

    files = _tracked_text_files()
    unused: list[dict[str, object]] = []
    manifest_only: list[dict[str, object]] = []
    references: dict[str, list[str]] = {}
    for asset in assets:
        all_refs, non_manifest_refs = _mentions(files, asset)
        asset_id = str(asset.get("asset_id", ""))
        references[asset_id] = non_manifest_refs
        item = {
            "asset_id": asset_id,
            "source_path": asset.get("source_path"),
            "asset_type": asset.get("asset_type"),
            "references": all_refs,
        }
        if not all_refs:
            unused.append(item)
        elif not non_manifest_refs:
            manifest_only.append(item)

    pages = json.loads(PAGES.read_text(encoding="utf-8"))
    icons = json.loads(ICONS.read_text(encoding="utf-8"))
    page_icons = {
        str(page.get("key")): str(page.get("icon", ""))
        for page in pages
        if page.get("key")
    }
    icon_gaps = [
        {"page": key, "icon": value, "registered": icons.get(key)}
        for key, value in page_icons.items()
        if value and icons.get(key) != value
    ]
    missing_icon_keys = sorted(set(page_icons) - set(icons))

    pack = json.loads(PACK_MANIFEST.read_text(encoding="utf-8"))
    pack_count = int(pack.get("counts", {}).get("screenshots", -1))
    shot_count = int(manifest.get("summary", {}).get("by_type", {}).get("screenshot", 0))
    font_families = []
    for theme in ("dark", "light"):
        qss = ROOT / "src" / "protolink" / "resources" / f"theme_{theme}.qss"
        if qss.exists():
            text = qss.read_text(encoding="utf-8")
            for family in ("Segoe UI", "Microsoft YaHei", "Cascadia Code", "Consolas"):
                if family not in font_families and family in text:
                    font_families.append(family)
    declared_fonts = [str(item) for item in pack.get("fonts", [])]
    font_gaps = [font for font in declared_fonts if font not in font_families]

    duplicate_groups = [
        {"hash": file_hash, "asset_ids": ids, "count": len(ids)}
        for file_hash, ids in by_hash.items()
        if len(ids) > 1
    ]
    report = {
        "schema_version": "protolink-asset-health-v1",
        "generated_at": datetime.now(UTC).isoformat(),
        "source_manifest": "manifests/asset-manifest.json",
        "summary": {
            "assets": len(assets),
            "unique_hashes": len(by_hash),
            "duplicate_groups": len(duplicate_groups),
            "duplicate_assets": sum(len(group["asset_ids"]) - 1 for group in duplicate_groups),
            "unused": len(unused),
            "manifest_only": len(manifest_only),
            "icon_gaps": len(icon_gaps) + len(missing_icon_keys),
            "font_gaps": len(font_gaps),
            "screenshot_count": shot_count,
            "pack_screenshot_count": pack_count,
            "screenshot_count_consistent": shot_count == pack_count,
        },
        "duplicate_groups": duplicate_groups,
        "unused": unused,
        "manifest_only": manifest_only,
        "icon_gaps": icon_gaps,
        "missing_icon_keys": missing_icon_keys,
        "font_gaps": font_gaps,
        "font_families": font_families,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Set A asset health")
    parser.add_argument("--json", action="store_true", help="print the full report")
    args = parser.parse_args()
    report = build_report()
    summary = report["summary"]
    print(
        "asset health: "
        f"assets={summary['assets']} unique_hashes={summary['unique_hashes']} "
        f"duplicates={summary['duplicate_groups']} unused={summary['unused']} "
        f"manifest_only={summary['manifest_only']} icon_gaps={summary['icon_gaps']} "
        f"font_gaps={summary['font_gaps']} screenshots={summary['screenshot_count']}"
    )
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    if not summary["screenshot_count_consistent"]:
        print("FAIL: asset-pack screenshot count differs from canonical manifest")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
