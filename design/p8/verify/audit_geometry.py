"""Geometry gate for the 96-shot production page matrix.

Checks the shell invariants that must hold on every page/theme/size:

* 1440: splitter [898, 300]; 1280: [778, 278]; 1180: [724, 238]
* titlebar 38px, compact dock 32px, sidebar 200/182/176 by viewport
* page panel visible, no page-level horizontal overflow, no capture failures

The Set A CSS targets are included as reference deltas; the gate itself uses
the production geometry contract because the Qt shell carries an 8px body
margin/6px splitter handle that the browser prototype expresses differently.

Run:  .\\.venv\\Scripts\\python.exe design/p8/verify/audit_geometry.py
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PAGES_DIR = ROOT / "dist" / "verify" / "pages"
OUT = ROOT / "dist" / "verify" / "geometry"

TARGETS = {
    "1440x900": {"splitter": [898, 300], "rail": 300, "sidebar": 200},
    "1280x800": {"splitter": [778, 278], "rail": 278, "sidebar": 182},
    # Set A prototype says 246 at 1180; production uses 238 to keep the five
    # transport pages free of an 8px horizontal scrollbar. This is the one
    # documented responsive deviation, not a silent drift.
    "1180x760": {"splitter": [724, 238], "rail": 238, "sidebar": 176},
}
PROTO = {"sidebar": 200, "titlebar": 38, "rail_1440": 300, "dock": 32, "main_1440": 906}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    records = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(PAGES_DIR.glob("*.json"))
        if path.name != "summary.json"
    ]
    failures: list[str] = []
    shell_counts: Counter[tuple] = Counter()
    by_size: dict[str, dict[str, object]] = {}

    for record in records:
        name = f"{record['page']}-{record['theme']}-{record['size']}"
        shell = record.get("shell", {})
        target = TARGETS.get(str(record["size"]))
        if target is None:
            failures.append(f"{name}: unknown size")
            continue
        shell_counts[
            (
                record["size"],
                shell.get("sidebar"),
                shell.get("titlebar"),
                shell.get("rail"),
                shell.get("dock"),
                tuple(shell.get("splitter", [])),
            )
        ] += 1
        if shell.get("sidebar") != target["sidebar"]:
            failures.append(f"{name}: sidebar={shell.get('sidebar')} != {target['sidebar']}")
        if shell.get("titlebar") != 38:
            failures.append(f"{name}: titlebar={shell.get('titlebar')} != 38")
        if shell.get("dock") != 32:
            failures.append(f"{name}: dock={shell.get('dock')} != 32")
        if shell.get("rail") != target["rail"]:
            failures.append(f"{name}: rail={shell.get('rail')} != {target['rail']}")
        if list(shell.get("splitter", [])) != target["splitter"]:
            failures.append(f"{name}: splitter={shell.get('splitter')} != {target['splitter']}")
        if record.get("h_overflow"):
            failures.append(f"{name}: page horizontal overflow")
        if not record.get("panel_visible"):
            failures.append(f"{name}: panel not visible")

    for size in TARGETS:
        items = [r for r in records if r["size"] == size]
        shells = {
            (
                r["shell"]["sidebar"],
                r["shell"]["titlebar"],
                r["shell"]["rail"],
                r["shell"]["dock"],
                tuple(r["shell"]["splitter"]),
            )
            for r in items
        }
        by_size[size] = {
            "shots": len(items),
            "unique_shells": len(shells),
            "shell": list(next(iter(shells))) if len(shells) == 1 else None,
        }

    summary = {
        "generated_at": datetime.now(UTC).isoformat(),
        "shots": len(records),
        "expected": 96,
        "unique_shells": len(shell_counts),
        "by_size": by_size,
        "prototype_reference": PROTO,
        "failures": failures,
        "passed": not failures and len(records) == 96,
    }
    (OUT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"geometry gate: {len(records)}/96 shots, unique_shells={len(shell_counts)}, "
        f"failures={len(failures)}"
    )
    for failure in failures[:20]:
        print(f"  FAIL {failure}")
    for size, value in by_size.items():
        print(f"  {size}: shots={value['shots']} shell={value['shell']}")
    print("PASS" if summary["passed"] else "FAIL")
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
