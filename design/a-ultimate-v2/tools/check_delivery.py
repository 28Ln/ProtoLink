#!/usr/bin/env python3
"""Validate the A v2 delivery pack before packaging.

Checks are deliberately mechanical: pages, screenshots, resources, and the task DAG.
It never touches production Qt code.
"""
from __future__ import annotations

import json
import os
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]

PAGES = [
    ("01", "dashboard"), ("02", "serial_studio"), ("03", "modbus_rtu_lab"),
    ("04", "modbus_tcp_lab"), ("05", "mqtt_client"), ("06", "mqtt_server"),
    ("07", "tcp_client"), ("08", "tcp_server"), ("09", "udp_lab"),
    ("10", "packet_inspector"), ("11", "register_monitor"),
    ("12", "automation_rules"), ("13", "script_console"),
    ("14", "data_tools"), ("15", "network_tools"),
]
STATES = [f"modbus_tcp-{s}-{t}.png" for t in ("dark", "light") for s in ("empty", "waiting", "processing", "error")]
OVERLAYS = [
    "command-palette-dark.png", "command-palette-light.png",
    "help-drawer-dark.png", "help-drawer-light.png",
    "temp-handoff-dark.png", "temp-handoff-light.png",
    "packet-inspector-paused-dark.png", "packet-inspector-dock-light.png",
]
RESPONSIVE = [
    "dashboard-1280x800.png", "dashboard-1180x760.png",
    "dashboard-1680x1050.png", "dashboard-dpi125.png",
]

fails: list[str] = []
warns: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        fails.append(msg)


def info(msg: str) -> None:
    print(f"  {msg}")


def validate_workflow() -> dict:
    import yaml

    path = ROOT / "resources" / "workflow.yaml"
    check(path.exists(), f"missing {path}")
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    tasks = data.get("tasks", [])
    stages = data.get("stages", [])
    check(len(tasks) == 31, f"workflow tasks expected 31, got {len(tasks)}")
    check(len(stages) == 6, f"workflow stages expected 6, got {len(stages)}")
    stage_ids = {s["id"] for s in stages}
    ids = [t["id"] for t in tasks]
    check(len(ids) == len(set(ids)), "duplicate task ids")
    check(len(tasks) == 31, "expected 31 tasks")
    counts = Counter(t["stage"] for t in tasks)
    expected = {"P0": 3, "P1": 3, "P2": 6, "P3": 7, "P4": 6, "P5": 6}
    check(dict(counts) == expected, f"stage task counts mismatch: {dict(counts)}")
    for t in tasks:
        for key in ("title", "stage", "depends_on", "actions", "exit_gate", "rollback"):
            check(key in t, f"{t.get('id')}: missing {key}")
        check(t["stage"] in stage_ids, f"{t.get('id')}: unknown stage")
        for dep in t.get("depends_on", []):
            check(dep in ids, f"{t.get('id')}: unknown dependency {dep}")
            check(dep != t["id"], f"{t.get('id')}: self dependency")
    # cycle detection
    graph = {t["id"]: t.get("depends_on", []) for t in tasks}
    visiting, visited = set(), set()

    def visit(n: str) -> bool:
        if n in visiting:
            return False
        if n in visited:
            return True
        visiting.add(n)
        for d in graph[n]:
            if not visit(d):
                return False
        visiting.remove(n)
        visited.add(n)
        return True

    for n in graph:
        check(visit(n), f"dependency cycle at {n}")
        if n not in visited and n not in visiting:
            break
    # referenced reads that are concrete project-relative paths must exist
    missing_reads = []
    for t in tasks:
        for r in t.get("reads", []):
            if not isinstance(r, str):
                continue
            if any(x in r for x in ("*", ",", "installed page screenshots")):
                continue
            if not (r.startswith("src/") or r.startswith("docs/") or r.startswith("design/")):
                continue
            if not (PROJECT / r).exists():
                missing_reads.append(f"{t['id']}: {r}")
    check(not missing_reads, "missing workflow reads: " + "; ".join(missing_reads[:5]))
    info(f"workflow: {len(tasks)} tasks / {len(stages)} stages / counts {dict(counts)}")
    return data


def validate_screenshots() -> None:
    page_dir = ROOT / "screenshots" / "pages"
    for idx, page in PAGES:
        actual = ROOT / "screenshots" / "actual" / f"{str(int(idx)-1).zfill(2)}-{page}.png"
        check(actual.exists(), f"missing actual screenshot {actual.name}")
        for theme in ("dark", "light"):
            f = page_dir / f"{idx}-{page}-{theme}.png"
            check(f.exists(), f"missing page screenshot {f.name}")
            if f.exists():
                check(f.stat().st_size > 20000, f"page screenshot too small (blank?): {f.name}")
    for name in STATES:
        f = ROOT / "screenshots" / "states" / name
        check(f.exists(), f"missing state screenshot {name}")
    for name in OVERLAYS:
        f = ROOT / "screenshots" / "overlays" / name
        check(f.exists(), f"missing overlay screenshot {name}")
    for name in RESPONSIVE:
        f = ROOT / "screenshots" / "responsive" / name
        check(f.exists(), f"missing responsive screenshot {name}")
    info(f"screenshots: {len(list(page_dir.glob('*.png')))} page / "
         f"{len(list((ROOT/'screenshots'/'actual').glob('*.png')))} actual / "
         f"{len(list((ROOT/'screenshots'/'states').glob('*.png')))} state / "
         f"{len(list((ROOT/'screenshots'/'overlays').glob('*.png')))} overlay / "
         f"{len(list((ROOT/'screenshots'/'responsive').glob('*.png')))} responsive")


def validate_resources() -> None:
    for rel in [
        "A-全页面-终极版.html", "A-设计系统-v2.html",
        "resources/design-tokens.json", "resources/theme_qt.py",
        "resources/theme_dark.qss", "resources/theme_light.qss",
        "resources/page-specs.md", "resources/copy-deck.md",
        "resources/qa-matrix.md", "resources/objectname-map.md",
        "resources/motion.md", "resources/workflow.yaml",
        "resources/diagrams/shell-map.svg", "resources/diagrams/page-archetypes.svg",
        "resources/diagrams/state-machine.svg", "resources/diagrams/data-pipeline.svg",
        "resources/diagrams/motion-timeline.svg",
    ]:
        f = ROOT / rel
        check(f.exists(), f"missing resource {rel}")
        check(f.exists() and f.stat().st_size > 1000, f"resource too small: {rel}")
    tokens = json.loads((ROOT / "resources" / "design-tokens.json").read_text(encoding="utf-8"))
    check(len(tokens.get("pages", [])) == 15, f"tokens pages expected 15, got {len(tokens.get('pages', []))}")
    qss_dark = (ROOT / "resources" / "theme_dark.qss").read_text(encoding="utf-8")
    qss_light = (ROOT / "resources" / "theme_light.qss").read_text(encoding="utf-8")
    check("PageHero" in qss_dark and "PageHero" in qss_light, "QSS missing PageHero contract")
    check("PageCard" in qss_dark and "StateChip" in qss_light, "QSS missing page components")
    html = (ROOT / "A-设计系统-v2.html").read_text(encoding="utf-8")
    check(html.count('class="page-card"') == 15, f"design doc page cards expected 15, got {html.count('class=\"page-card\"')}")
    proto = (ROOT / "A-全页面-终极版.html").read_text(encoding="utf-8")
    check(proto.count("data-page=") >= 15, "prototype nav missing data-page entries")
    check("MQTT 服务端" in proto, "prototype missing MQTT server nav")
    check("pageMount" in proto, "prototype missing dynamic page mount")
    for f in (ROOT / "resources" / "diagrams").glob("*.svg"):
        try:
            ET.parse(f)
        except ET.ParseError as the_error:
            fails.append(f"invalid SVG {f.name}: {the_error}")
    info(f"resources: tokens v2 / QSS {len(qss_dark)} + {len(qss_light)} chars / 15 page cards / 5 SVG")


def validate_source_gap() -> None:
    src_theme = PROJECT / "src" / "protolink" / "ui" / "theme_qt.py"
    v2_theme = ROOT / "resources" / "theme_qt.py"
    if src_theme.exists() and v2_theme.exists():
        if src_theme.stat().st_size < v2_theme.stat().st_size * 0.8:
            warns.append(
                f"production theme_qt.py is still pre-v2: {src_theme.stat().st_size} B vs design {v2_theme.stat().st_size} B"
            )
    info("production code: untouched by this design pack (expected)")

    for rel in ("docs/P4-TABLE-QA.md", "docs/UI_WORKFLOW_PROGRESS.md"):
        f = PROJECT / rel
        if not f.exists():
            warns.append(f"missing audit note {rel}")


def main() -> int:
    print("A v2 delivery check")
    validate_workflow()
    validate_screenshots()
    validate_resources()
    validate_source_gap()
    if warns:
        print("WARN")
        for w in warns:
            print(f"  ! {w}")
    if fails:
        print(f"FAIL: {len(fails)} issue(s)")
        for f in fails:
            print(f"  x {f}")
        return 1
    print("PASS: delivery pack is mechanically complete")
    print("NOTE: design complete != production Qt complete; production remains 0/15 until workflow tasks run.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
