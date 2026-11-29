#!/usr/bin/env python3
"""Package the A v2 design pack as a deterministic zip."""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "A-终极资源包-v2.zip"

skip = {"A-终极资源包-v2.zip"}

files = []
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(ROOT).as_posix()
    if rel.startswith("_test-") or "/_test-" in rel:
        continue
    if "__pycache__" in rel or rel.endswith(".pyc"):
        continue
    if rel in skip:
        continue
    files.append(p)

with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in files:
        z.write(p, p.relative_to(ROOT).as_posix())

with zipfile.ZipFile(OUT) as z:
    bad = z.testzip()
    if bad:
        raise SystemExit(f"zip CRC failed: {bad}")
    print(f"packed {len(files)} files -> {OUT.name} ({OUT.stat().st_size / 1024 / 1024:.2f} MB)")
    print(f"entries {len(z.namelist())}; manifest included: {'asset-manifest.json' in z.namelist()}")
