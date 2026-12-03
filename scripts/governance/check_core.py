#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V2.0-Core gate v2.0.1. stdlib only. Usage: python check_core.py [--root DIR] [--json]"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

REQUIRED = [
    "AGENTS.md", "PROJECT.md", "STATE.json", "HANDOFF.md", "STATUS.md",
    "TASKS/README.md", "EVIDENCE/README.md",
]
ROOT_ALLOW = {
    "AGENTS.md", "PROJECT.md", "STATE.json", "HANDOFF.md", "STATUS.md",
    "README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE",
    "TASKS.md",  # legacy pointer, must say legacy/pointer
    "CODE_OF_CONDUCT.md", "CODEOWNERS", "THIRD_PARTY_NOTICES.md", "NOTICE",
    "AUTHORS", "CONTRIBUTORS", "local.properties", "skills-lock.json",
}
STATE_KEYS = [
    "schema_version", "project_id", "name", "phase", "current_milestone",
    "milestones", "tasks", "blockers", "truth", "last_verified", "next_actions",
]
PROJECT_SECTIONS = ["一句话", "用户", "不做什么", "验收", "真值"]
TASK_SECTIONS = ["目标", "验收", "不做", "证据"]


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8-sig", errors="ignore")
    except Exception:
        return ""


def is_pointer(p: Path) -> bool:
    """A legacy file that explicitly points at the new truth is not a duplicate."""
    text = read(p)
    if any(k in text for k in ("当前看板：根", "legacy 指针", "仅作指针", "本文件只作")):
        return True
    if len(text.splitlines()) > 20:
        return False
    return any(k in text for k in ("已迁移", "指针", "legacy", "STATE.json", "AGENTS.md"))


def check(root: Path):
    results = []

    def add(level, code, msg, detail=None):
        item = {"level": level, "code": code, "message": msg}
        if detail:
            item["detail"] = detail
        results.append(item)

    # 1. required files
    for rel in REQUIRED:
        p = root / rel
        if p.exists():
            add("PASS", "required", f"{rel} exists")
        else:
            add("FAIL", "required", f"{rel} missing")

    # 2. AGENTS
    agents = root / "AGENTS.md"
    if agents.is_file():
        text = read(agents)
        lines = len(text.splitlines())
        if lines <= 120:
            add("PASS", "agents_size", f"AGENTS.md {lines} lines")
        else:
            add("FAIL", "agents_size", f"AGENTS.md {lines} lines > 120")
        if "唯一入口" in text or "唯一 agent 入口" in text:
            add("PASS", "agents_entry", "AGENTS.md declares single entry")
        else:
            add("WARN", "agents_entry", "AGENTS.md does not say 唯一入口")
        if re.search(r"CLAUDE\.md\s*(是|为)?\s*唯一", text):
            add("FAIL", "agents_dual", "AGENTS.md treats CLAUDE.md as another entry")
        else:
            add("PASS", "agents_dual", "no dual-entry claim in AGENTS.md")

    # 3. STATE
    state = {}
    sp = root / "STATE.json"
    if sp.is_file():
        try:
            state = json.loads(read(sp))
            missing = [k for k in STATE_KEYS if k not in state]
            if missing:
                add("FAIL", "state_schema", f"STATE.json missing keys: {missing}")
            else:
                add("PASS", "state_schema", "STATE.json has required keys")
            if state.get("schema_version") != "2.0":
                add("WARN", "state_version", f"schema_version={state.get('schema_version')!r}, expected '2.0'")
            lv = state.get("last_verified", {})
            if not lv.get("at") or not lv.get("commit"):
                add("WARN", "state_verified", "last_verified.at/commit missing")
        except Exception as e:
            add("FAIL", "state_json", f"STATE.json invalid JSON: {e}")

    # 4. PROJECT
    pp = root / "PROJECT.md"
    if pp.is_file():
        text = read(pp)
        missing = [s for s in PROJECT_SECTIONS if s not in text]
        if missing:
            add("WARN", "project_sections", f"PROJECT.md missing sections: {missing}")
        else:
            add("PASS", "project_sections", "PROJECT.md has 5 sections")

    # 5. TASKS
    tasks_dir = root / "TASKS"
    tasks = sorted(tasks_dir.glob("TASK-*.md")) if tasks_dir.is_dir() else []
    if not tasks:
        add("FAIL", "tasks", "no TASKS/TASK-*.md")
    else:
        add("PASS", "tasks", f"{len(tasks)} task file(s)")
        bad = []
        for t in tasks:
            text = read(t)
            miss = [s for s in TASK_SECTIONS if s not in text]
            if miss:
                bad.append(f"{t.name}:{miss}")
        if bad:
            add("FAIL", "task_sections", "task missing sections", bad)
        else:
            add("PASS", "task_sections", "all tasks have 目标/验收/不做/证据")

    # 6. EVIDENCE
    ev = root / "EVIDENCE"
    if ev.is_dir():
        dated = [d for d in ev.iterdir() if d.is_dir() and re.match(r"\d{4}-\d{2}-\d{2}", d.name)]
        if dated:
            add("PASS", "evidence", f"{len(dated)} dated evidence dir(s)")
        else:
            add("WARN", "evidence", "EVIDENCE has no YYYY-MM-DD dir")
    else:
        add("FAIL", "evidence", "EVIDENCE/ missing")

    # 7. HANDOFF
    hp = root / "HANDOFF.md"
    if hp.is_file():
        text = read(hp)
        if "下一步" in text and len(text.strip()) > 20:
            add("PASS", "handoff", "HANDOFF.md has next actions")
        else:
            add("FAIL", "handoff", "HANDOFF.md missing 下一步")
    else:
        add("FAIL", "handoff", "HANDOFF.md missing")

    # 8. STATUS vs STATE
    stp = root / "STATUS.md"
    if stp.is_file() and state:
        text = read(stp)
        if state.get("name") and state["name"] not in text:
            add("WARN", "status_name", "STATUS.md does not contain project name")
        else:
            add("PASS", "status_name", "STATUS.md matches project name")
        if "Last verified" not in text and "最后验证" not in text:
            add("WARN", "status_verified", "STATUS.md missing Last verified")
        else:
            add("PASS", "status_verified", "STATUS.md has Last verified")

    # 9. root clutter
    temp_dirs = {"tmp", "temp", ".tmp", "dist", "out", "coverage", "__pycache__"}
    clutter = []
    for p in root.iterdir():
        if p.name.startswith("."):
            continue
        if p.is_dir():
            # Only flag known temp/output dirs; module and backup dirs are project-specific.
            if p.name in temp_dirs:
                clutter.append(p.name + "/")
        else:
            if p.name == "CLAUDE.md":
                # CLAUDE.md is allowed only as a short pointer to AGENTS.md.
                text = read(p)
                if "AGENTS.md" in text and len(text.splitlines()) <= 12:
                    continue
            if p.name not in ROOT_ALLOW and not re.match(
                r"(package\.json|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|"
                r"pyproject\.toml|requirements.*\.txt|setup\.py|setup\.cfg|"
                r"build\.gradle.*|settings\.gradle.*|gradle\.properties|gradlew.*|"
                r"tsconfig.*\.json|vite\.config.*|next\.config.*|electron-builder.*|"
                r".*\.config\.(js|cjs|mjs|ts)|webpack.*\.config\..*|"
                r".*\.properties(\.example)?|.*\.(keystore|jks)|"
                r".*\.lock|.*\.sln|.*\.csproj|Makefile|Dockerfile|docker-compose.*|"
                r"\.gitignore|\.gitattributes|\.editorconfig|\.npmrc|\.nvmrc)$", p.name):
                clutter.append(p.name)
    if clutter:
        add("WARN", "root_clutter", f"root has {len(clutter)} non-contract items", clutter[:20])
    else:
        add("PASS", "root_clutter", "root clean")

    # 10. duplicate status/state
    duplicates = []
    prune = {".git", "node_modules", "dist", "build", "archive", ".venv", "venv", "__pycache__"}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in prune]
        for name in ("STATE.json", "STATUS.md"):
            if name in filenames:
                p = Path(dirpath) / name
                if p == root / "STATE.json" or p == root / "STATUS.md":
                    continue
                if name == "STATUS.md" and is_pointer(p):
                    continue
                duplicates.append(str(p.relative_to(root)))
    if duplicates:
        add("WARN", "duplicates", "other STATE/STATUS files exist; make them pointers", duplicates[:10])
    else:
        add("PASS", "duplicates", "no duplicate STATE/STATUS")

    fails = [r for r in results if r["level"] == "FAIL"]
    warns = [r for r in results if r["level"] == "WARN"]
    passes = [r for r in results if r["level"] == "PASS"]
    return {
        "ok": not fails,
        "gate_version": "2.0.1",
        "root": str(root),
        "summary": {"pass": len(passes), "warn": len(warns), "fail": len(fails)},
        "checks": results,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    result = check(root)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for r in result["checks"]:
            print(f'{r["level"]:4} {r["code"]:16} {r["message"]}')
            if r.get("detail"):
                print("     ", r["detail"])
        s = result["summary"]
        print(f'\nSUMMARY {s["pass"]} PASS / {s["warn"]} WARN / {s["fail"]} FAIL')
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
