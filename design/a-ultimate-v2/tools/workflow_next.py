#!/usr/bin/env python3
"""Small driver for the A v2 task graph.

It does not run code for you; it selects the next ready tasks and records
completion in a local state file so a coding agent can execute them in order.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "resources" / "workflow.yaml"
STATE = ROOT / "resources" / "workflow-state.json"


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"completed": [], "updated_at": None, "note": "not started"}


def save_state(state: dict) -> None:
    state["updated_at"] = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--complete", metavar="TASK_ID", help="mark one task complete")
    parser.add_argument("--show", metavar="TASK_ID", help="print one task")
    parser.add_argument("--all", action="store_true", help="print the ordered task ids")
    args = parser.parse_args()

    data = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    tasks = data["tasks"]
    by_id = {t["id"]: t for t in tasks}
    state = load_state()
    completed = set(state.get("completed", []))

    if args.show:
        print(json.dumps(by_id[args.show], ensure_ascii=False, indent=2))
        return 0
    if args.all:
        print("\n".join(t["id"] for t in tasks))
        return 0
    if args.complete:
        if args.complete not in by_id:
            raise SystemExit(f"unknown task {args.complete}")
        completed.add(args.complete)
        state["completed"] = [t["id"] for t in tasks if t["id"] in completed]
        state["note"] = "complete: " + args.complete
        save_state(state)
        print(f"completed {args.complete}; {len(completed)}/{len(tasks)}")

    ready = [t for t in tasks if t["id"] not in completed and set(t["depends_on"]).issubset(completed)]
    print(json.dumps({
        "completed": sorted(completed),
        "ready": [t["id"] for t in ready],
        "next": ready[0] if ready else None,
        "state": str(STATE),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
