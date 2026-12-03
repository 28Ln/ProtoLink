"""Refresh all derived governance artifacts from their declared sources.

This is the one local refresh entry for a repo-derived truth pass. It does not
run product tests and it does not edit human prose: after it finishes, the
agent still has to reconcile ``docs/STATUS.md`` and run the root audit.

Order matters: contracts are generated from ``src`` first, then the registry
builder reads the contracts, then the view registries read the registries/status.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\refresh_governance.py
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def _run(label: str, relative: str, *extra: str) -> None:
    command = [PY, str(ROOT / relative), *extra]
    print(f"[refresh] {label}: {' '.join(command)}")
    completed = subprocess.run(command, cwd=ROOT, text=True, check=False)
    if completed.returncode != 0:
        raise SystemExit(f"refresh failed: {label} (exit {completed.returncode})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Rebuild ProtoLink derived governance artifacts.")
    parser.add_argument(
        "--with-contracts",
        action="store_true",
        help="also regenerate 16 page contracts from current src",
    )
    args = parser.parse_args()

    if args.with_contracts:
        _run("page contracts", "design/p8/contracts/build_contracts.py")

    _run("governance registries", "scripts/build_governance_registry.py")
    _run("prototype coverage", "scripts/prototype_coverage.py")
    _run("automation registry", "scripts/build_automation_registry.py")
    _run("ui progress matrix", "scripts/build_ui_progress.py")

    pixel_summary = ROOT / "dist" / "verify" / "pixel" / "summary.json"
    if pixel_summary.exists():
        _run("visual repair queue", "scripts/build_visual_repair_queue.py")
    else:
        print("[refresh] visual repair queue: skipped (no local pixel summary)")

    _run("release registry", "scripts/build_release_registry.py")
    print("[refresh] derived artifacts refreshed; now reconcile docs/STATUS.md and run root audit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
