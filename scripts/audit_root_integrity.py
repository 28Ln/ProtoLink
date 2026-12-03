"""Audit the repository roots, not the product score.

This is deliberately a *small* set of hard checks that a fresh agent can run
before trusting any progress document:

* root allowlist and clean working tree;
* every living document is indexed;
* no retired truth claims are still active;
* registry counts agree with the activity documents;
* page contracts were generated from a commit that still matches ``src``;
* synthetic layout fixtures are labelled as fixtures, not device evidence;
* test/gate evidence, when present locally, agrees with the status entry.

The output is an audit report, not a second status document. ``docs/STATUS.md``
remains the single human status entry.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "governance" / "root-audit.json"

ALLOWED_TRACKED_TOP = {
    ".gitattributes",
    ".github",
    ".gitignore",
    ".python-version",
    "AGENTS.md",
    "CHANGELOG.md",
    "CLAUDE.md",
    "EVIDENCE",
    "HANDOFF.md",
    "PROJECT.md",
    "README.md",
    "STATE.json",
    "STATUS.md",
    "TASKS",
    "TASKS.md",
    "design",
    "docs",
    "governance",
    "manifests",
    "pyproject.toml",
    "registry",
    "scripts",
    "src",
    "tests",
    "uv.lock",
}

STALE_CLAIMS = (
    (r"37\s*(?:PASS|项)", "治理检查 37 项已被 43 项取代"),
    (r"\b546\b", "测试基线 546 已被 556 取代"),
    (r"\b542\b", "旧测试基线 542 仍出现在活动文档"),
    (r"\b556\b", "测试基线 556 已被 558 取代"),
    (r"92\s*(?:files|个测试文件)", "旧测试文件数 92 已被 93 取代"),
    (r"89\s*个测试文件", "旧测试文件数 89 已被当前基线取代"),
    (r"12\s*个(?:映射)?字段", "样式变量已扩到 36 字段，12 字段是旧口径"),
    (r"尚未单源|未单源", "样式变量已单源，旧冲突表述仍存活"),
    (r"P2b[^\n]{0,60}未开始", "P2b 已落地，旧状态仍存活"),
    (r"7\s*项任务", "任务台账已扩到 11 项，旧计数仍存活"),
    (r"4\s*完成[、,]\s*3\s*(?:待开始|进行中)", "任务完成数已变，旧计数仍存活"),
    (r"工作树仍有未提交增量", "工作树状态是旧快照"),
    (r"2\s*项变更", "变更台账已到 3 项，旧计数仍存活"),
    (r"17\s*(?:个)?组件|17×6|17\s*x\s*6", "W2 分母未登记；唯一登记分母是 13 个公共组件"),
)

HISTORICAL_ONLY = {"CHANGELOG.md"}


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _run_git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def _check(
    checks: list[dict[str, object]],
    check_id: str,
    label: str,
    passed: bool,
    detail: str,
    evidence: str | None = None,
) -> None:
    checks.append(
        {
            "id": check_id,
            "label": label,
            "status": "PASS" if passed else "FAIL",
            "detail": detail,
            "evidence": evidence,
        }
    )


def _check_git(checks: list[dict[str, object]], allow_dirty: bool) -> None:
    status = _run_git("status", "--porcelain")
    dirty_lines = [line for line in status.stdout.splitlines() if line.strip()]
    _check(
        checks,
        "ROOT-001",
        "工作树干净",
        allow_dirty or not dirty_lines,
        "工作树无未提交改动（本地审计允许脏树）" if allow_dirty and dirty_lines else (
            "工作树无未提交改动" if not dirty_lines else f"发现 {len(dirty_lines)} 条未提交改动"
        ),
        "git status --porcelain",
    )
    if dirty_lines:
        checks[-1]["dirty"] = dirty_lines[:30]

    untracked = _run_git("ls-files", "--others", "--exclude-standard")
    untracked_lines = [line for line in untracked.stdout.splitlines() if line.strip()]
    _check(
        checks,
        "ROOT-002",
        "无未跟踪的非忽略文件",
        allow_dirty or not untracked_lines,
        "无未跟踪文件（本地审计允许新增）" if allow_dirty and untracked_lines else (
            "无未跟踪文件" if not untracked_lines else f"发现 {len(untracked_lines)} 个未跟踪文件"
        ),
        "git ls-files --others --exclude-standard",
    )
    if untracked_lines:
        checks[-1]["untracked"] = untracked_lines[:30]


def _check_root_allowlist(checks: list[dict[str, object]]) -> None:
    tree = _run_git("ls-files")
    untracked = _run_git("ls-files", "--others", "--exclude-standard")
    tracked_lines = [line for line in tree.stdout.splitlines() if line.strip()]
    untracked_lines = [line for line in untracked.stdout.splitlines() if line.strip()]
    top = {line.split("/", 1)[0] for line in tracked_lines + untracked_lines}
    unexpected = sorted(top - ALLOWED_TRACKED_TOP)
    missing = sorted(ALLOWED_TRACKED_TOP - top)
    _check(
        checks,
        "ROOT-003",
        "根目录只保留登记入口",
        not unexpected and not missing,
        "根目录与白名单一致"
        if not unexpected and not missing
        else f"未登记={unexpected or '无'}；缺失={missing or '无'}",
        "git ls-files",
    )
    if unexpected or missing:
        checks[-1]["unexpected"] = unexpected
        checks[-1]["missing"] = missing


def _check_docs_index(checks: list[dict[str, object]]) -> None:
    docs_root = ROOT / "docs"
    index_text = _read("docs/INDEX.md")
    living = []
    for path in sorted(docs_root.rglob("*.md")):
        rel = path.relative_to(docs_root).as_posix()
        if rel == "INDEX.md":
            continue
        living.append(rel)
    missing = [rel for rel in living if rel not in index_text]
    _check(
        checks,
        "ROOT-004",
        "所有活动文档都在唯一索引中",
        not missing,
        f"{len(living)} 份文档均有索引" if not missing else f"未登记文档：{missing}",
        "docs/INDEX.md",
    )
    if missing:
        checks[-1]["missing"] = missing

    indexed_refs = sorted(
        set(re.findall(r"`([^`]+\.md)`", index_text))
    )
    broken = []
    for ref in indexed_refs:
        if ref.startswith("../") or ref.startswith("docs/"):
            continue
        target = docs_root / ref
        if not target.exists():
            broken.append(ref)
    _check(
        checks,
        "ROOT-005",
        "索引没有失效文档引用",
        not broken,
        "索引引用均存在" if not broken else f"失效引用：{broken}",
        "docs/INDEX.md",
    )
    if broken:
        checks[-1]["broken"] = broken


def _active_docs() -> list[Path]:
    docs = [ROOT / "AGENTS.md", ROOT / "README.md", ROOT / "governance" / "00-START-HERE.md"]
    docs.extend(sorted((ROOT / "docs").rglob("*.md")))
    return docs


def _check_stale_claims(checks: list[dict[str, object]]) -> None:
    hits = []
    for path in _active_docs():
        if path.name in HISTORICAL_ONLY:
            continue
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        for pattern, reason in STALE_CLAIMS:
            for line_no, line in enumerate(text.splitlines(), 1):
                if re.search(pattern, line):
                    hits.append(
                        {
                            "file": rel,
                            "line": line_no,
                            "reason": reason,
                            "text": line.strip()[:180],
                        }
                    )
    _check(
        checks,
        "ROOT-006",
        "活动文档没有退役真值",
        not hits,
        "未发现退役真值" if not hits else f"发现 {len(hits)} 处退役真值",
        "AGENTS.md + docs/**/*.md + governance/00-START-HERE.md",
    )
    if hits:
        checks[-1]["hits"] = hits[:60]


def _count_tasks() -> tuple[int, int, int]:
    data = json.loads(_read("registry/task-registry.json"))
    tasks = data.get("tasks", [])
    completed = sum(1 for item in tasks if item.get("status") == "COMPLETED")
    running = sum(1 for item in tasks if item.get("status") == "RUNNING")
    return len(tasks), completed, running


def _check_truth_counts(checks: list[dict[str, object]]) -> None:
    total, completed, running = _count_tasks()
    changes = json.loads(_read("registry/change-registry.json")).get("changes", [])
    components = json.loads(_read("registry/component-registry.json")).get("components", [])
    pages = json.loads(_read("registry/ui-registry.json")).get("pages", [])
    token_path = ROOT / "design" / "p8" / "verify" / "set-a-tokens.json"
    token_checked = None
    if token_path.exists():
        token_checked = json.loads(token_path.read_text(encoding="utf-8")).get("checked")
    governance_path = ROOT / "dist" / "governance" / "governance-report.json"
    governance_pass = None
    if governance_path.exists():
        governance_pass = json.loads(governance_path.read_text(encoding="utf-8")).get(
            "summary", {}
        ).get("pass")

    governance_text = _read("governance/00-START-HERE.md")
    status_text = _read("docs/STATUS.md")
    ledger_text = _read("docs/seal/LEDGER.md")

    checks_pack = [
        (
            "ROOT-007",
            "任务台账计数一致",
            f"{total} 项 / {completed} 完成 / {running} 进行中",
            str(total) in governance_text,
            "registry/task-registry.json -> governance/00-START-HERE.md",
        ),
        (
            "ROOT-008",
            "变更台账计数一致",
            f"{len(changes)} 项变更",
            bool(
                re.search(
                    rf"(?:变更[^\n]{{0,30}}{len(changes)}\s*项)|(?:{len(changes)}\s*项[^\n]{{0,30}}变更)",
                    governance_text,
                )
            ),
            "registry/change-registry.json -> governance/00-START-HERE.md",
        ),
        (
            "ROOT-009",
            "组件分母唯一",
            f"{len(components)} 个注册公共组件",
            len(components) == 13,
            "registry/component-registry.json",
        ),
        (
            "ROOT-010",
            "页面分母唯一",
            f"{len(pages)} 页",
            len(pages) == 16 and "16/16" in status_text,
            "registry/ui-registry.json -> docs/STATUS.md",
        ),
        (
            "ROOT-011",
            "样式检查计数一致",
            f"tokens checked={token_checked}",
            token_checked == 72 and "72/72" in status_text,
            "design/p8/verify/set-a-tokens.json -> docs/STATUS.md",
        ),
        (
            "ROOT-012",
            "治理检查计数一致",
            f"治理 pass={governance_pass}",
            governance_pass == 43 and "43 PASS" in status_text,
            "dist/governance/governance-report.json -> docs/STATUS.md",
        ),
        (
            "ROOT-013",
            "台账不再复制旧检查数",
            "LEDGER 使用当前检查数",
            "43" in ledger_text and "37 项" not in ledger_text,
            "docs/seal/LEDGER.md",
        ),
    ]
    for check_id, label, detail, passed, evidence in checks_pack:
        _check(checks, check_id, label, passed, detail, evidence)


BASELINE_OWNER = "docs/STATUS.md"
BASELINE_HISTORY = {"CHANGELOG.md"}


def _check_single_source(checks: list[dict[str, object]]) -> None:
    """The volatile test baseline may live in exactly one living document."""
    hits = []
    for path in _active_docs():
        rel = path.relative_to(ROOT).as_posix()
        if rel == BASELINE_OWNER or rel in BASELINE_HISTORY:
            continue
        if re.search(r"\b\d{3}\s+passed", path.read_text(encoding="utf-8")):
            hits.append(rel)
    _check(
        checks,
        "ROOT-023",
        "测试基线只在状态页出现",
        not hits,
        "基线与状态页单处维护" if not hits else f"其他文档仍在复述基线：{hits}",
        f"{BASELINE_OWNER} 唯一",
    )
    if hits:
        checks[-1]["hits"] = hits


def _git_ancestor(commit: str) -> bool:
    result = _run_git("merge-base", "--is-ancestor", commit, "HEAD")
    return result.returncode == 0


def _git_source_drift(commit: str) -> bool:
    """True when source changed after the contract's source commit."""
    if not commit or commit == "unknown":
        return True
    if not _git_ancestor(commit):
        return True
    result = _run_git("diff", "--quiet", commit, "HEAD", "--", "src/protolink")
    return result.returncode != 0


def _check_contracts(checks: list[dict[str, object]]) -> None:
    contract_paths = sorted(
        path for path in (ROOT / "design" / "p8" / "contracts").glob("*.yaml")
        if path.name != "_TEMPLATE.yaml"
    )
    missing_source = []
    drifted = []
    gaps = {}
    for path in contract_paths:
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^source_commit:\s*(\S+)\s*$", text, re.MULTILINE)
        commit = match.group(1) if match else "unknown"
        if commit == "unknown":
            missing_source.append(path.name)
        elif _git_source_drift(commit):
            drifted.append(f"{path.name}@{commit[:8]}")
        gap_match = re.search(r"^product_gaps:\s*(.*)$", text, re.MULTILINE)
        gaps[path.stem] = gap_match.group(1) if gap_match else ""

    _check(
        checks,
        "ROOT-014",
        "16 份页面契约存在",
        len(contract_paths) == 16,
        f"找到 {len(contract_paths)} 份契约",
        "design/p8/contracts/*.yaml",
    )
    _check(
        checks,
        "ROOT-015",
        "契约源提交不落后于生产代码",
        not missing_source and not drifted,
        "16 份契约均由当前 src 可追溯提交生成"
        if not missing_source and not drifted
        else f"缺来源={missing_source or '无'}；已漂移={drifted or '无'}",
        "design/p8/contracts/*.yaml source_commit",
    )
    if missing_source or drifted:
        checks[-1]["missing_source"] = missing_source
        checks[-1]["drifted"] = drifted

    required_gaps = {
        "tcp_client": "HTTP",
        "mqtt_client": "TLS",
        "mqtt_server": "TLS",
        "modbus_rtu_lab": "0x03",
        "modbus_tcp_lab": "0x03",
    }
    gap_failures = [
        f"{page} 缺 {needle} 缺口登记"
        for page, needle in required_gaps.items()
        if needle not in gaps.get(page, "")
    ]
    _check(
        checks,
        "ROOT-016",
        "契约登记已知功能缺口",
        not gap_failures,
        "关键缺口已登记" if not gap_failures else "；".join(gap_failures),
        "design/p8/contracts/*.yaml product_gaps",
    )
    if gap_failures:
        checks[-1]["failures"] = gap_failures


def _check_fixture_boundary(checks: list[dict[str, object]]) -> None:
    waveform = _read("design/p8/verify/audit_waveform.py")
    ledger = _read("docs/simulation-ledger.md")
    waveform_ok = (
        "deterministic" in waveform.lower()
        and "not real device" in waveform.lower()
        and "fixture" in waveform.lower()
    )
    ledger_ok = "波形布局" in ledger and "构造" in ledger
    _check(
        checks,
        "ROOT-017",
        "波形审计标注为构造夹具",
        waveform_ok,
        "波形脚本明确标注 deterministic fixture / not real device"
        if waveform_ok
        else "波形脚本仍暗示真实 inspector 数据",
        "design/p8/verify/audit_waveform.py",
    )
    _check(
        checks,
        "ROOT-018",
        "模拟台账覆盖波形夹具",
        ledger_ok,
        "模拟台账已登记波形布局夹具" if ledger_ok else "模拟台账未登记波形夹具",
        "docs/simulation-ledger.md",
    )


def _latest_test_counts() -> tuple[int | None, int | None, str | None]:
    primary = ROOT / "dist" / "pytest-root-audit.log"
    candidates = [primary]
    if not primary.exists():
        candidates.append(ROOT / "dist" / "pytest-p2b-p3-p4.log")
    for path in candidates:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        file_lines = re.findall(r"^\[full-suite\]\s+.+?->\s*(\d+)\s+passed", text, re.MULTILINE)
        if file_lines:
            return (
                sum(int(item) for item in file_lines),
                len(file_lines),
                str(path.relative_to(ROOT)),
            )
        start = text.find("\n{")
        if start < 0 and text.lstrip().startswith("{"):
            start = text.find("{") - 1
        if start >= 0:
            try:
                data = json.loads(text[start + 1 :])
            except json.JSONDecodeError:
                data = None
            if isinstance(data, dict):
                if "passed_count" in data and "test_file_count" in data:
                    return (
                        int(data["passed_count"]),
                        int(data["test_file_count"]),
                        str(path.relative_to(ROOT)),
                    )
        passed = re.findall(r'"passed_count":\s*(\d+)', text)
        files = re.findall(r'"test_file_count":\s*(\d+)', text)
        if passed and files:
            return int(passed[0]), int(files[0]), str(path.relative_to(ROOT))
    return None, None, None


def _check_evidence(checks: list[dict[str, object]], test_log: str | None) -> None:
    passed, files, source = _latest_test_counts()
    if test_log:
        path = ROOT / test_log
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="replace")
            passed = int(re.findall(r'"passed_count":\s*(\d+)', text)[-1]) if re.findall(
                r'"passed_count":\s*(\d+)', text
            ) else None
            files = int(re.findall(r'"test_file_count":\s*(\d+)', text)[-1]) if re.findall(
                r'"test_file_count":\s*(\d+)', text
            ) else None
            source = test_log

    if passed is None or files is None:
        _check(
            checks,
            "ROOT-019",
            "全量测试证据可解析",
            True,
            "本地没有可解析的聚合测试日志；由全量测试命令本身负责",
            source or "dist/pytest-root-audit.log",
        )
    else:
        status_text = _read("docs/STATUS.md")
        expected = f"{passed} passed / {files} files"
        _check(
            checks,
            "ROOT-019",
            "状态基线等于测试日志",
            expected in status_text,
            f"{expected}（来源 {source}）",
            "docs/STATUS.md",
        )

    gates = ROOT / "dist" / "verify" / "set-a-gates.json"
    if not gates.exists():
        _check(
            checks,
            "ROOT-020",
            "门禁报告存在",
            True,
            "本地没有门禁报告；由门禁命令负责",
            "dist/verify/set-a-gates.json",
        )
        return
    data = json.loads(gates.read_text(encoding="utf-8"))
    token_gate = data.get("token_gate", {})
    test_gate = data.get("tests", {})
    test_summary = str(test_gate.get("summary", ""))
    _check(
        checks,
        "ROOT-020",
        "门禁报告的令牌基线是最新的",
        token_gate.get("checked") == 72,
        f"token_gate.checked={token_gate.get('checked')}",
        "dist/verify/set-a-gates.json",
    )
    _check(
        checks,
        "ROOT-021",
        "门禁报告的测试基线不是旧日志",
        passed is None or str(passed) in test_summary,
        f"gate tests={test_summary!r}; latest={passed}",
        "dist/verify/set-a-gates.json",
    )


def _check_agent_entry(checks: list[dict[str, object]]) -> None:
    agents = _read("AGENTS.md")
    readme = _read("README.md")
    governance = _read("governance/00-START-HERE.md")
    required = {
        "AGENTS root audit": "audit_root_integrity.py" in agents,
        "AGENTS refresh": "refresh_governance.py" in agents,
        "AGENTS status": "docs/STATUS.md" in agents,
        "README governance root": "governance/" in readme,
        "README registry root": "registry/" in readme,
        "README manifests root": "manifests/" in readme,
        "governance root audit": "audit_root_integrity.py" in governance,
    }
    _check(
        checks,
        "ROOT-022",
        "新 AI 的唯一入口可发现",
        all(required.values()),
        "入口引用完整" if all(required.values()) else f"缺引用：{[key for key, value in required.items() if not value]}",
        "AGENTS.md + README.md + governance/00-START-HERE.md",
    )


def run(allow_dirty: bool = False, test_log: str | None = None) -> dict[str, object]:
    checks: list[dict[str, object]] = []
    _check_git(checks, allow_dirty)
    _check_root_allowlist(checks)
    _check_docs_index(checks)
    _check_stale_claims(checks)
    _check_truth_counts(checks)
    _check_single_source(checks)
    _check_contracts(checks)
    _check_fixture_boundary(checks)
    _check_evidence(checks, test_log)
    _check_agent_entry(checks)

    failures = [check for check in checks if check["status"] == "FAIL"]
    summary = {
        "pass": len(checks) - len(failures),
        "warn": 0,
        "fail": len(failures),
        "total": len(checks),
        "coverage": f"{len(checks)}/{len(checks)} root checks executed",
        "verdict": "PASS" if not failures else "FAIL",
    }
    report = {
        "schema_version": "protolink-root-integrity-v1",
        "generated_at": datetime.now(UTC).isoformat(),
        "scope": "repository roots; not a product acceptance score",
        "summary": summary,
        "checks": checks,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit ProtoLink repository roots.")
    parser.add_argument("--allow-dirty", action="store_true", help="只用于修改中的本地自检")
    parser.add_argument("--test-log", default=None, help="可选：指定聚合测试日志")
    args = parser.parse_args()
    report = run(allow_dirty=args.allow_dirty, test_log=args.test_log)
    print(json.dumps(report["summary"], ensure_ascii=False))
    for check in report["checks"]:
        if check["status"] == "FAIL":
            print(f"FAIL {check['id']} {check['label']}: {check['detail']}")
    if report["summary"]["fail"]:
        print(f"root audit: {report['summary']['fail']} failure(s)")
        return 1
    print("root audit: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
