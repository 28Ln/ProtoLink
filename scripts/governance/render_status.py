#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render STATUS.md from STATE.json. stdlib only."""
import json
import sys
from pathlib import Path


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    state = json.loads((root / "STATE.json").read_text(encoding="utf-8-sig"))
    ms = state.get("current_milestone", "")
    milestones = state.get("milestones", [])
    current = next((m for m in milestones if m.get("id") == ms or m.get("title") == ms), None)
    if current is None and milestones:
        current = milestones[0]

    total = len(milestones)
    done = sum(1 for m in milestones if m.get("status") == "done")
    progress = f"{done}/{total}" if total else "n/a"
    lv = state.get("last_verified", {})
    lines = [
        f"# STATUS — {state.get('name', state.get('project_id', 'project'))}",
        "",
        f"- Phase: {state.get('phase', 'n/a')}",
        f"- Milestone: {current.get('title', ms) if current else ms}",
        f"- Milestone status: {current.get('status', 'n/a') if current else 'n/a'}",
        f"- Progress: {progress} milestones done",
        f"- Last verified: {lv.get('at', 'n/a')} @ {lv.get('commit', 'n/a')}",
        f"- Blockers: {len(state.get('blockers', []))}",
        f"- Next actions: {'; '.join(state.get('next_actions', [])) or 'n/a'}",
        f"- Evidence: {current.get('evidence', 'n/a') if current else 'n/a'}",
        "- Truth: " + "; ".join(f"{k}={v}" for k, v in (state.get("truth") or {}).items()),
        "",
        "> Generated from STATE.json. Do not hand-edit.",
        "",
    ]
    (root / "STATUS.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {root / 'STATUS.md'}")


if __name__ == "__main__":
    main()
