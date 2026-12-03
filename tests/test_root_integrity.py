from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _load_audit():
    path = ROOT / "scripts" / "audit_root_integrity.py"
    spec = importlib.util.spec_from_file_location("protolink_root_audit", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_root_integrity_audit_passes() -> None:
    report = _load_audit().run(allow_dirty=True)
    failures = [check for check in report["checks"] if check["status"] == "FAIL"]
    assert report["summary"]["fail"] == 0, failures


def test_root_audit_covers_all_declared_roots() -> None:
    report = _load_audit().run(allow_dirty=True)
    assert report["summary"]["total"] >= 20
    assert report["summary"]["coverage"].endswith("root checks executed")
