#!/usr/bin/env python3
"""Build asset-manifest.json for the A v2 design pack.

Excludes intermediate _test-*.png, caches, and the zip itself.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "asset-manifest.json"


def category(rel: str) -> str:
    if rel.startswith("screenshots/pages/"):
        return "page-screenshot"
    if rel.startswith("screenshots/actual/"):
        return "actual-screenshot"
    if rel.startswith("screenshots/states/"):
        return "state-screenshot"
    if rel.startswith("screenshots/overlays/"):
        return "overlay-screenshot"
    if rel.startswith("screenshots/responsive/"):
        return "responsive-screenshot"
    if rel.startswith("screenshots/design-doc/"):
        return "design-doc-screenshot"
    if rel.startswith("resources/diagrams/"):
        return "diagram"
    if rel.startswith("resources/"):
        return "design-resource"
    if rel.startswith("tools/"):
        return "tool"
    if rel.endswith(".html"):
        return "deliverable-html"
    if rel == "README.md":
        return "readme"
    return "other"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


files = []
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(ROOT).as_posix()
    if rel.startswith("_test-") or "/_test-" in rel:
        continue
    if "__pycache__" in rel or rel.endswith(".pyc"):
        continue
    if rel in ("asset-manifest.json", "A-终极资源包-v2.zip"):
        continue
    files.append({
        "path": rel,
        "category": category(rel),
        "bytes": p.stat().st_size,
        "sha256": sha256(p),
    })

counts = {}
for f in files:
    counts[f["category"]] = counts.get(f["category"], 0) + 1
counts["total"] = len(files)

manifest = {
    "package": "ProtoLink A v2 · Full Workbench",
    "version": "2.0.0",
    "generated_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
    "root": "design/a-ultimate-v2",
    "counts": counts,
    "files": files,
    "notes": [
        "Design pack is complete; production Qt is still 0/15.",
        "Screenshots are 1440×900 at 100% DPI unless the responsive filename says otherwise.",
        "Test captures prefixed _test- and the zip itself are excluded.",
        "The old design/a-ultimate package is not included and should be kept as baseline.",
    ],
}
OUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"out": str(OUT), "files": len(files), "counts": counts}, ensure_ascii=False, indent=2))
