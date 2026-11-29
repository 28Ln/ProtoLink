"""Forensic evidence builder & verifier for the ProtoLink audit.

Two modes:

  --build   Recompute evidence hashes from the curated source list and write
            audit/forensic/manifest.json + audit/forensic/EVIDENCE.md.
  --verify  Re-read manifest.json, recompute SHA256 of every referenced path,
            and fail (exit 1) on any MISSING or MISMATCH.

Every entry records: id, type, claim, path, command, timestamp, sha256, status.
Nothing is fabricated: sha256 is always computed from the file on disk, and a
missing file is recorded as MISSING (never silently skipped).

Usage:
    .venv/Scripts/python.exe scripts/audit_forensic.py --build
    .venv/Scripts/python.exe scripts/audit_forensic.py --verify
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audit" / "forensic"
MANIFEST = OUT / "manifest.json"
EVIDENCE_MD = OUT / "EVIDENCE.md"

# Curated evidence sources: (id, type, claim, [paths], command)
# type in {unit, integration, cross, simulated, screenshot, manual, code_path, doc}
EVIDENCE_SOURCES = [
    # --- test coverage anchors ---
    ("T-serial-loopback", "integration",
     "Serial loop:// open/send/receive/close + service lifecycle",
     ["tests/test_serial_transport.py", "tests/test_serial_service.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_serial_transport.py tests/test_serial_service.py -q"),
    ("T-modbus-rtu-accept", "integration",
     "Modbus RTU end-to-end acceptance path (build request -> parse)",
     ["tests/test_modbus_rtu_workflow_acceptance.py", "src/protolink/core/modbus_rtu_parser.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_modbus_rtu_workflow_acceptance.py -q"),
    ("T-modbus-tcp-accept", "integration",
     "Modbus TCP end-to-end acceptance path (MBAP/PDU)",
     ["tests/test_modbus_tcp_workflow_acceptance.py", "src/protolink/core/modbus_tcp_parser.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_modbus_tcp_workflow_acceptance.py -q"),
    ("T-tcp-loopback", "integration",
     "TCP client/server loopback transport",
     ["tests/test_tcp_client_transport.py", "tests/test_tcp_server_transport.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_tcp_client_transport.py tests/test_tcp_server_transport.py -q"),
    ("T-udp", "integration",
     "UDP open/send/receive/close transport",
     ["tests/test_udp_transport.py", "tests/test_udp_service.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_udp_transport.py tests/test_udp_service.py -q"),
    ("T-mqtt", "integration",
     "MQTT client & server transports (local broker)",
     ["tests/test_mqtt_client_transport.py", "tests/test_mqtt_server_transport.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_mqtt_client_transport.py tests/test_mqtt_server_transport.py -q"),
    ("T-automation-script", "integration",
     "Rule engine service + script console execution & errors",
     ["tests/test_rule_engine_service.py", "tests/test_script_console_service.py", "tests/test_auto_response_runtime_service.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_rule_engine_service.py tests/test_script_console_service.py -q"),
    ("T-data-tools", "unit",
     "Data tools encode/checksum modes and error surfacing",
     ["tests/test_data_tools_service.py", "src/protolink/core/data_tools.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_data_tools_service.py -q"),
    ("T-network-tools", "integration",
     "Network diagnostics read-only probe + failure handling",
     ["tests/test_network_tools_service.py", "src/protolink/core/device_scan.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_network_tools_service.py -q"),
    ("T-register-monitor", "integration",
     "Register monitor upsert/decode + live modbus binding",
     ["tests/test_register_monitor_service.py", "src/protolink/core/register_monitor.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_register_monitor_service.py -q"),
    ("T-packet-replay", "integration",
     "Packet replay plan execute / target switch guards",
     ["tests/test_packet_replay_service.py", "tests/test_packet_replay.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_packet_replay_service.py -q"),
    ("T-config-persist", "integration",
     "Settings/workspace atomic persistence & recovery",
     ["tests/test_settings.py", "tests/test_workspace.py", "tests/test_documents.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_settings.py tests/test_workspace.py -q"),
    ("T-temp-handoff", "unit",
     "Temp handoff credential redaction",
     ["tests/test_temp_handoff.py", "src/protolink/core/temp_handoff.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_temp_handoff.py -q"),
    ("T-frame-buffer", "integration",
     "Frame buffer retention caps & eviction",
     ["tests/test_frame_buffer.py", "src/protolink/core/frame_buffer.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_frame_buffer.py -q"),
    ("T-ui-pages", "integration",
     "All page panels constructible and interactive (offscreen QTest)",
     ["tests/test_ui_main_window.py", "tests/test_ui_page_primitives.py", "tests/test_ui_owner_surface_consistency.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_ui_main_window.py tests/test_ui_page_primitives.py -q"),
    ("T-packaging", "unit",
     "Packaging & installer CLI surface",
     ["tests/test_packaging.py", "src/protolink/core/packaging.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_packaging.py -q"),
    ("T-catalog", "unit",
     "15-module catalog integrity",
     ["tests/test_catalog.py", "src/protolink/catalog.py"],
     ".venv/Scripts/python.exe -m pytest tests/test_catalog.py -q"),
    # --- cross matrix outputs (produced by capture_cross_matrix.py) ---
    ("X-matrix", "cross",
     "15 pages x dark/light x 1440/1280 render + overflow + keyboard reachability",
     ["audit/matrix/matrix-results.json"],
     ".venv/Scripts/python.exe scripts/capture_cross_matrix.py"),
    # --- production screenshots (real offscreen Qt) ---
    ("S-p7-prod", "screenshot",
     "P7 14-page production screenshots (Qt offscreen, real MainWindow)",
     ["design/a-ultimate-v9/p7-production-shots/manifest.json"],
     ".venv/Scripts/python.exe scripts/capture_p7_pages.py --out design/a-ultimate-v9/p7-production-shots"),
    ("S-serial-prod", "screenshot",
     "Serial v9 production screenshots (Qt offscreen)",
     ["design/a-ultimate-v9/production-shots/manifest.json"],
     ".venv/Scripts/python.exe scripts/capture_serial_studio.py"),
    ("S-states", "screenshot",
     "P7 five-state component screenshots (empty/waiting/processing/fault x theme)",
     ["design/a-ultimate-v9/p7-production-shots/states/manifest.json"],
     ".venv/Scripts/python.exe scripts/capture_p7_states.py"),
    # --- code-path anchors ---
    ("C-catalog", "code_path", "Module catalog is the business-source of truth",
     ["src/protolink/catalog.py"], "read: src/protolink/catalog.py"),
    ("C-theme", "code_path", "Two-theme QSS generated from single source",
     ["src/protolink/ui/theme_qt.py"], "read: src/protolink/ui/theme_qt.py"),
    ("C-p7prims", "code_path", "P7 shared page primitives used by all pages",
     ["src/protolink/ui/widgets/p7_primitives.py"], "read: src/protolink/ui/widgets/p7_primitives.py"),
    # --- docs ---
    ("D-status", "doc", "Single-source status (version/progress/baseline)",
     ["docs/STATUS.md"], "read: docs/STATUS.md"),
    ("D-blueprint", "doc", "Blueprint, gates, tech debt",
     ["docs/BLUEPRINT.md"], "read: docs/BLUEPRINT.md"),
    ("D-ledger", "doc", "Module ledger & evidence index",
     ["docs/seal/LEDGER.md"], "read: docs/seal/LEDGER.md"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def build() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    entries = []
    for eid, etype, claim, paths, command in EVIDENCE_SOURCES:
        for rel in paths:
            p = ROOT / rel
            if p.exists() and p.is_file():
                entries.append({
                    "id": eid, "type": etype, "claim": claim,
                    "path": rel, "command": command, "timestamp": _now(),
                    "sha256": sha256_file(p), "bytes": p.stat().st_size, "status": "PRESENT",
                })
            else:
                entries.append({
                    "id": eid, "type": etype, "claim": claim,
                    "path": rel, "command": command, "timestamp": _now(),
                    "sha256": None, "bytes": None, "status": "MISSING",
                })
    manifest = {"generated_at": _now(), "root": ".", "count": len(entries), "entries": entries}
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # EVIDENCE.md grouped by type
    by_type: dict[str, list[dict]] = {}
    for e in entries:
        by_type.setdefault(e["type"], []).append(e)
    lines = ["# 取证清单 · EVIDENCE", ""]
    lines.append(f"> 生成时间：{manifest['generated_at']}；条目数：{len(entries)}；来源：`audit/forensic/manifest.json`。")
    lines.append("> 哈希由 `scripts/audit_forensic.py --build` 从磁盘实测；`--verify` 可一键重建并校验。")
    lines.append("")
    lines.append("| 类型 | id | 声明 | 路径 | 字节 | SHA256(前16) | 状态 |")
    lines.append("|---|---|---|---|---:|---|---|")
    for et in sorted(by_type):
        for e in by_type[et]:
            s = (e["sha256"][:16] + "…") if e["sha256"] else "—"
            b = e["bytes"] if e["bytes"] is not None else "—"
            lines.append(f"| {e['type']} | {e['id']} | {e['claim']} | `{e['path']}` | {b} | `{s}` | {e['status']} |")
    EVIDENCE_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    missing = sum(1 for e in entries if e["status"] == "MISSING")
    print(f"built manifest: {len(entries)} entries, {missing} missing -> {MANIFEST.relative_to(ROOT)}")
    return 0 if missing == 0 else 1


def verify() -> int:
    if not MANIFEST.exists():
        print("manifest missing; run --build first", file=sys.stderr)
        return 1
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    bad = 0
    checked = 0
    for e in manifest["entries"]:
        checked += 1
        p = ROOT / e["path"]
        if not p.exists() or not p.is_file():
            print(f"MISSING  {e['path']}")
            bad += 1
            continue
        actual = sha256_file(p)
        if actual != e["sha256"]:
            print(f"MISMATCH {e['path']}\n  expected {e['sha256']}\n  actual   {actual}")
            bad += 1
    print(f"verify: {checked} entries checked, {bad} bad, {checked - bad} ok")
    return 0 if bad == 0 else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="ProtoLink forensic evidence builder/verifier")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.build and args.verify:
        print("choose one of --build / --verify", file=sys.stderr)
        return 2
    if args.build:
        return build()
    if args.verify:
        return verify()
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
