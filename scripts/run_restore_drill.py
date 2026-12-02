"""Run a real archive restore drill (copy, hash, compare).

The archive is a recovery copy, not a second source of truth. This drill proves
that the current archive can be copied to a clean temporary directory and read
back byte-for-byte; it does not promote archived documents back into docs/.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\run_restore_drill.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dist" / "archive" / "convergence-2026-12-02"
TARGET = ROOT / "dist" / "governance" / "restore-drill" / "restored"
OUT = ROOT / "dist" / "governance" / "restore-drill.json"


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def _inventory(root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(root)).replace("\\", "/"): _hash(path)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def run() -> dict:
    if not SOURCE.exists():
        report = {
            "schema_version": "protolink-restore-drill-v1",
            "generated_at": datetime.now(UTC).isoformat(),
            "source": str(SOURCE.relative_to(ROOT)).replace("\\", "/"),
            "status": "FAIL",
            "error": "archive source missing",
        }
    else:
        if TARGET.exists():
            shutil.rmtree(TARGET)
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SOURCE, TARGET)
        source_inventory = _inventory(SOURCE)
        target_inventory = _inventory(TARGET)
        missing = sorted(set(source_inventory) - set(target_inventory))
        extra = sorted(set(target_inventory) - set(source_inventory))
        mismatches = sorted(
            name
            for name, digest in source_inventory.items()
            if target_inventory.get(name) != digest
        )
        report = {
            "schema_version": "protolink-restore-drill-v1",
            "generated_at": datetime.now(UTC).isoformat(),
            "source": str(SOURCE.relative_to(ROOT)).replace("\\", "/"),
            "target": str(TARGET.relative_to(ROOT)).replace("\\", "/"),
            "source_files": len(source_inventory),
            "restored_files": len(target_inventory),
            "missing": missing,
            "extra": extra,
            "hash_mismatches": mismatches,
            "status": "PASS" if not missing and not extra and not mismatches else "FAIL",
        }
        (TARGET / "RESTORE-DRILL-MANIFEST.json").write_text(
            json.dumps(
                {
                    "generated_at": report["generated_at"],
                    "source": report["source"],
                    "files": source_inventory,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    report = run()
    print(
        f"restore drill: status={report['status']} "
        f"source_files={report.get('source_files', 0)} "
        f"restored_files={report.get('restored_files', 0)} "
        f"mismatches={len(report.get('hash_mismatches', []))}"
    )
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
