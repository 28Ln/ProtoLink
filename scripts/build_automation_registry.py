"""Build the automation registry (business actions + repeatable gates).

The registry records what can run, how it is triggered, where its code lives,
which tests cover it, and what evidence it leaves. It deliberately separates
``business`` automation from ``governance`` gates; neither is allowed to claim
a stronger status than its evidence.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\build_automation_registry.py
"""
from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "registry" / "automation-registry.json"
DOC = ROOT / "dist" / "governance" / "views" / "automation-registry.md"


def _status_test_baseline() -> str:
    status = (ROOT / "docs" / "STATUS.md").read_text(encoding="utf-8")
    match = re.search(r"\| 测试基线 \| \*\*(.+?)\*\* \|", status)
    return match.group(1) if match else "以 docs/STATUS.md 为准"


TEST_BASELINE = _status_test_baseline()

AUTOMATIONS = [
    {
        "automation_id": "AUT-PL-001",
        "name": "自动化规则引擎",
        "kind": "business",
        "entrypoint": "src/protolink/application/rule_engine_service.py",
        "class": "RuleEngineService",
        "trigger": "manual-rule-run",
        "actions": ["replay-plan", "auto-response-toggle", "device-scan-prepare"],
        "evidence": ["RuleExecutionRecord", "run log", "prepared device scan jobs"],
        "tests": ["tests/test_rule_engine_service.py", "tests/test_automation_rule_profiles.py"],
        "status": "PARTIAL",
        "gap": "规则动作已可执行，但动作尚未进入统一证据链，重跑审计未闭环。",
    },
    {
        "automation_id": "AUT-PL-002",
        "name": "脚本控制台",
        "kind": "business",
        "entrypoint": "src/protolink/application/script_console_service.py",
        "class": "ScriptConsoleService",
        "trigger": "manual-script-run",
        "actions": ["python-script", "text-script", "json-context"],
        "evidence": ["workspace/scripts/*", "execution log", "output/error"],
        "tests": ["tests/test_script_console_service.py", "tests/test_script_host_service.py"],
        "status": "PARTIAL",
        "gap": "脚本已归档，但确定性回放与审计证据未闭环。",
    },
    {
        "automation_id": "AUT-PL-003",
        "name": "定时任务",
        "kind": "business",
        "entrypoint": "src/protolink/application/timed_task_service.py",
        "class": "TimedTaskService",
        "trigger": "timer",
        "actions": ["scheduled-callback"],
        "evidence": ["runtime snapshot", "execution log"],
        "tests": ["tests/test_timed_task_service.py"],
        "status": "PARTIAL",
        "gap": "定时任务可运行，但跨重启与证据回放未验证。",
    },
    {
        "automation_id": "AUT-PL-004",
        "name": "自动响应运行时",
        "kind": "business",
        "entrypoint": "src/protolink/application/auto_response_runtime_service.py",
        "class": "AutoResponseRuntimeService",
        "trigger": "rule-toggle",
        "actions": ["auto-response-enable", "auto-response-disable"],
        "evidence": ["runtime snapshot", "safety boundary"],
        "tests": ["tests/test_auto_response_runtime_service.py", "tests/test_auto_response.py"],
        "status": "PARTIAL",
        "gap": "安全边界存在，但动作与证据链的关联仍需补齐。",
    },
    {
        "automation_id": "AUT-PL-005",
        "name": "通道桥接运行时",
        "kind": "business",
        "entrypoint": "src/protolink/application/channel_bridge_runtime_service.py",
        "class": "ChannelBridgeRuntimeService",
        "trigger": "manual-bridge-start",
        "actions": ["bridge-start", "bridge-stop"],
        "evidence": ["runtime snapshot", "bridge log"],
        "tests": ["tests/test_channel_bridge_runtime_service.py"],
        "status": "PARTIAL",
        "gap": "桥接可运行，但统一证据与失败归因未闭环。",
    },
    {
        "automation_id": "AUT-PL-006",
        "name": "设备扫描准备",
        "kind": "business",
        "entrypoint": "src/protolink/core/device_scan.py",
        "class": "build_device_scan_requests",
        "trigger": "rule-action",
        "actions": ["prepare-modbus-scan", "prepare-transport-scan"],
        "evidence": ["PreparedDeviceScanJob", "scan request list"],
        "tests": ["tests/test_device_scan.py", "tests/test_device_scan_execution_service.py"],
        "status": "PARTIAL",
        "gap": "扫描准备可生成任务，但真实设备执行证据未验证。",
    },
    {
        "automation_id": "AUT-PL-007",
        "name": "全量自检",
        "kind": "governance",
        "entrypoint": "scripts/run_full_test_suite.py",
        "class": "run_full_test_suite",
        "trigger": "manual-or-ci",
        "actions": ["compile", "pytest", "layout-audit", "state-matrix"],
        "evidence": ["dist/pytest*.log", "dist/gui-audit/"],
        "tests": ["tests/test_governance_check.py"],
        "status": "ACTIVE",
        "gap": f"当前基线 {TEST_BASELINE}；每次改动后重跑。",
    },
    {
        "automation_id": "AUT-PL-008",
        "name": "治理完整性检查",
        "kind": "governance",
        "entrypoint": "scripts/governance_check.py",
        "class": "governance_check",
        "trigger": "manual-or-ci",
        "actions": ["identity-check", "hash-check", "coverage-check", "truth-check"],
        "evidence": ["dist/governance/governance-report.json"],
        "tests": ["tests/test_governance_check.py"],
        "status": "ACTIVE",
        "gap": "最近一次 43 PASS / 0 WARN / 0 FAIL；注册表重建后复跑。",
    },
    {
        "automation_id": "AUT-PL-009",
        "name": "原型严格覆盖重算",
        "kind": "governance",
        "entrypoint": "scripts/prototype_coverage.py",
        "class": "prototype_coverage",
        "trigger": "manual-or-ci",
        "actions": ["coverage-recompute"],
        "evidence": ["dist/governance/prototype-coverage.json"],
        "tests": [],
        "status": "ACTIVE",
        "gap": "只覆盖 normal 4 项；20 项严格覆盖仍需逐页补齐。",
    },
    {
        "automation_id": "AUT-PL-010",
        "name": "素材健康审计",
        "kind": "governance",
        "entrypoint": "scripts/audit_assets.py",
        "class": "audit_assets",
        "trigger": "manual",
        "actions": ["duplicate-check", "unused-check", "font-check", "icon-check", "count-check"],
        "evidence": ["dist/governance/asset-health.json"],
        "tests": ["tests/test_asset_manifest_health.py"],
        "status": "PASS",
        "gap": "当前 172 项、0 重复、0 缺口；新增素材后需重跑。",
    },
    {
        "automation_id": "AUT-PL-011",
        "name": "主题令牌单源校验",
        "kind": "governance",
        "entrypoint": "scripts/verify_theme_tokens.py",
        "class": "verify_theme_tokens",
        "trigger": "manual-or-ci",
        "actions": ["palette-check", "qss-check"],
        "evidence": ["generated theme_dark.qss / theme_light.qss"],
        "tests": ["tests/test_theme_token_single_source.py"],
        "status": "PASS",
        "gap": "36 个 Palette 字段全部来自 tokens.json；改 token 后需重生成 QSS。",
    },
    {
        "automation_id": "AUT-PL-012",
        "name": "UI 进度矩阵",
        "kind": "governance",
        "entrypoint": "scripts/build_ui_progress.py",
        "class": "build_ui_progress",
        "trigger": "manual",
        "actions": ["w0-w8-matrix"],
        "evidence": ["registry/ui-progress-registry.json"],
        "tests": ["tests/test_governance_registries.py"],
        "status": "ACTIVE",
        "gap": "状态镜像；不改变门禁。",
    },
    {
        "automation_id": "AUT-PL-013",
        "name": "视觉修复队列",
        "kind": "governance",
        "entrypoint": "scripts/build_visual_repair_queue.py",
        "class": "build_visual_repair_queue",
        "trigger": "manual-after-pixel-run",
        "actions": ["worst-pair-select", "diff-image", "priority-queue"],
        "evidence": ["dist/verify/pixel/repair-queue.json", "dist/verify/pixel/repair/"],
        "tests": [],
        "status": "ACTIVE",
        "gap": "队列全部 OPEN；只有复测通过才可标 RESOLVED。",
    },
]


def build() -> dict:
    entries = []
    for item in AUTOMATIONS:
        entry = dict(item)
        entry["entrypoint_exists"] = (ROOT / item["entrypoint"]).exists()
        entry["tests"] = [test for test in item["tests"] if (ROOT / test).exists()]
        entries.append(entry)
    report = {
        "schema_version": "protolink-automation-registry-v1",
        "project_id": "PRJ-PROTOLINK-001",
        "generated_at": datetime.now(UTC).isoformat(),
        "source": "scripts/build_automation_registry.py",
        "automations": entries,
        "summary": {
            "total": len(entries),
            "business": sum(1 for item in entries if item["kind"] == "business"),
            "governance": sum(1 for item in entries if item["kind"] == "governance"),
            "by_status": {
                status: sum(1 for item in entries if item["status"] == status)
                for status in sorted({item["status"] for item in entries})
            },
            "missing_entrypoints": [item["automation_id"] for item in entries if not item["entrypoint_exists"]],
        },
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text(_markdown(report), encoding="utf-8")
    return report


def _markdown(report: dict) -> str:
    lines = [
        "# 自动化注册表",
        "",
        "> 由 `scripts/build_automation_registry.py` 生成；业务自动化与治理门禁分开登记。状态只表示实现/证据程度，不冒充验收通过。",
        "",
        "| ID | 名称 | 类型 | 触发 | 入口 | 测试 | 状态 | 缺口 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for item in report["automations"]:
        tests = "<br>".join(f"`{test}`" for test in item["tests"]) or "—"
        lines.append(
            f"| {item['automation_id']} | {item['name']} | {item['kind']} | `{item['trigger']}` | "
            f"`{item['entrypoint']}` | {tests} | **{item['status']}** | {item['gap']} |"
        )
    lines += [
        "",
        f"汇总：{report['summary']['total']} 项（业务 {report['summary']['business']}、治理 {report['summary']['governance']}）；入口缺失 {len(report['summary']['missing_entrypoints'])} 项。",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    report = build()
    print(
        f"automation registry: {report['summary']['total']} entries "
        f"(business={report['summary']['business']} governance={report['summary']['governance']})"
    )
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(f"wrote {DOC.relative_to(ROOT)}")
    return 0 if not report["summary"]["missing_entrypoints"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
