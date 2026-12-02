"""Protolink governance integrity checker.

This is the real CLI required by the governance standard. It validates the
machine-readable registries against the repository, not against prose.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\governance_check.py
    .\\.venv\\Scripts\\python.exe scripts\\governance_check.py --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from prototype_coverage import REPORT_PATH as COVERAGE_REPORT_PATH  # noqa: E402
from prototype_coverage import compute_coverage  # noqa: E402

REPORT_PATH = ROOT / "dist" / "governance" / "governance-report.json"
PROJECT_ID_PATTERN = re.compile(r"^PRJ-[A-Z0-9]+-\d{3}$")


def read_json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="ProtoLink governance integrity checker")
    parser.add_argument("--json", action="store_true", help="print the full JSON report")
    args = parser.parse_args()

    checks: list[dict[str, object]] = []

    def add(check_id: str, status: str, message: str, *, evidence: object = None, fix: str | None = None) -> None:
        checks.append(
            {
                "check_id": check_id,
                "status": status,
                "message": message,
                "evidence": evidence,
                "fix": fix,
            }
        )

    required_files = {
        "project": "registry/project-manifest.json",
        "modules": "registry/module-registry.json",
        "agents": "registry/agent-registry.json",
        "components": "registry/component-registry.json",
        "ui": "registry/ui-registry.json",
        "tasks": "registry/task-registry.json",
        "changes": "registry/change-registry.json",
        "assets": "manifests/asset-manifest.json",
        "map": "manifests/design-to-code-map.json",
        "automation": "registry/automation-registry.json",
        "ui_progress": "registry/ui-progress-registry.json",
        "release": "registry/release-registry.json",
    }
    missing = [relative for relative in required_files.values() if not (ROOT / relative).exists()]
    if missing:
        add("GOV-000", "FAIL", "治理注册文件缺失", evidence=missing, fix="运行 scripts/build_governance_registry.py")
        return finish(checks, args.json)

    project = read_json(required_files["project"])
    modules = read_json(required_files["modules"])
    agents = read_json(required_files["agents"])
    components = read_json(required_files["components"])
    ui = read_json(required_files["ui"])
    tasks = read_json(required_files["tasks"])
    changes = read_json(required_files["changes"])
    assets = read_json(required_files["assets"])
    design_map = read_json(required_files["map"])

    # 1. Project identity
    project_id = str(project.get("project_id", ""))
    if PROJECT_ID_PATTERN.match(project_id):
        add("GOV-001", "PASS", f"project_id 合法且唯一：{project_id}", evidence={"project_id": project_id})
    else:
        add("GOV-001", "FAIL", f"project_id 不符合 PRJ-XXX-001：{project_id}", fix="修正 registry/project-manifest.json")
    for key in ("project_name", "project_slug", "project_type", "project_version", "project_status", "governance_version"):
        if not project.get(key):
            add("GOV-002", "FAIL", f"项目身份字段缺失：{key}", fix="补齐 project-manifest.json")
    if project.get("governance_version") != "1.0.0":
        add("GOV-003", "WARN", f"governance_version 不是 1.0.0：{project.get('governance_version')}", fix="确认标准版本并登记")
    else:
        add("GOV-003", "PASS", "governance_version=1.0.0")

    # 2. Module registry
    module_items = modules.get("modules", [])
    module_ids = [item.get("module_id") for item in module_items]
    module_keys = [item.get("key") for item in module_items]
    add(
        "GOV-010",
        "PASS" if len(module_items) == 16 else "FAIL",
        f"模块注册 {len(module_items)}/16",
        evidence={"count": len(module_items)},
        fix="以 src/protolink/catalog.py 为准重建模块注册",
    )
    if len(module_ids) != len(set(module_ids)) or len(module_keys) != len(set(module_keys)):
        add("GOV-011", "FAIL", "模块 ID 或 key 重复", evidence={"ids": module_ids, "keys": module_keys})
    else:
        add("GOV-011", "PASS", "模块 ID 与 key 无重复")

    try:
        sys.path.insert(0, str(ROOT / "src"))
        from protolink.catalog import build_module_catalog

        catalog = {module.key: module for module in build_module_catalog()}
        drift = []
        for item in module_items:
            module = catalog.get(str(item.get("key")))
            if module is None or item.get("name") != module.name or item.get("area") != module.area or item.get("milestone") != module.milestone:
                drift.append(item.get("key"))
        add("GOV-012", "PASS" if not drift else "FAIL", "模块注册与 src/protolink/catalog.py 一致", evidence=drift or f"{len(module_items)}/{len(module_items)}")
    except Exception as exc:  # pragma: no cover - defensive for environment issues
        add("GOV-012", "WARN", "无法加载 catalog.py 做漂移检查", evidence=str(exc))

    # 3. UI registry
    pages = ui.get("pages", [])
    page_ids = [page.get("ui_page_id") for page in pages]
    page_keys = [page.get("page_key") for page in pages]
    routes = [page.get("route") for page in pages]
    add(
        "GOV-020",
        "PASS" if len(pages) == 16 else "FAIL",
        f"页面注册 {len(pages)}/16",
        evidence={"count": len(pages)},
        fix="以 pages.json 为准重建 UI 注册",
    )
    if len(page_ids) != len(set(page_ids)) or len(page_keys) != len(set(page_keys)) or len(routes) != len(set(routes)):
        add("GOV-021", "FAIL", "页面 ID、key 或 route 重复", evidence={"ids": page_ids, "keys": page_keys})
    else:
        add("GOV-021", "PASS", "页面 ID、key、route 无重复")

    pages_source = json.loads((ROOT / "src/protolink/ui/assets/set-a/pages.json").read_text(encoding="utf-8"))
    source_by_key = {page["key"]: page for page in pages_source}
    page_drift = []
    for page in pages:
        source = source_by_key.get(str(page.get("page_key")))
        if source is None or page.get("page_name") != source.get("name") or page.get("tabs") != source.get("tabs"):
            page_drift.append(page.get("page_key"))
    add("GOV-026", "PASS" if not page_drift else "FAIL", "页面注册与 pages.json 一致", evidence=page_drift or f"{len(pages)}/{len(pages)}")

    missing_panels = [page["panel_file"] for page in pages if not (ROOT / page["panel_file"]).exists()]
    missing_contracts = [page["contract_file"] for page in pages if not (ROOT / page["contract_file"]).exists()]
    missing_shots = []
    bad_shot_counts = []
    for page in pages:
        shot_set = page.get("screenshot_set", [])
        if len(shot_set) != 8:
            bad_shot_counts.append({"page": page["page_key"], "count": len(shot_set)})
        for shot in shot_set:
            if not (ROOT / "design/p8/set-a/shots" / shot).exists():
                missing_shots.append(shot)
    add("GOV-022", "PASS" if not missing_panels else "FAIL", "每个页面有可执行面板文件", evidence=missing_panels or "16/16")
    add("GOV-023", "PASS" if not missing_contracts else "FAIL", "每个页面有数据契约", evidence=missing_contracts or "16/16")
    add("GOV-024", "PASS" if not bad_shot_counts and not missing_shots else "FAIL", "每页 8 张截图（4 视口 × 2 主题）且文件存在", evidence={"bad_counts": bad_shot_counts, "missing": missing_shots[:10]})
    if any(not page.get("design_tokens_version") for page in pages):
        add("GOV-025", "FAIL", "页面缺少 design_tokens_version", fix="重建注册表")
    else:
        add("GOV-025", "PASS", "每页登记 design_tokens_version")

    contract_drift = []
    contract_ids_in_yaml = []
    allowed_compatibility = {"backward-compatible", "forward-compatible", "breaking"}
    for page in pages:
        path = ROOT / page["contract_file"]
        data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}
        contract_id = data.get("contract_id")
        contract_ids_in_yaml.append(contract_id)
        if contract_id != page.get("data_contract_id"):
            contract_drift.append({"page": page["page_key"], "field": "contract_id", "yaml": contract_id, "registry": page.get("data_contract_id")})
        if data.get("version") != page.get("contract_version"):
            contract_drift.append({"page": page["page_key"], "field": "version", "yaml": data.get("version"), "registry": page.get("contract_version")})
        if data.get("producer") != page.get("contract_producer"):
            contract_drift.append({"page": page["page_key"], "field": "producer", "yaml": data.get("producer"), "registry": page.get("contract_producer")})
        if data.get("consumer") != page.get("contract_consumer"):
            contract_drift.append({"page": page["page_key"], "field": "consumer", "yaml": data.get("consumer"), "registry": page.get("contract_consumer")})
        if data.get("compatibility") not in allowed_compatibility:
            contract_drift.append({"page": page["page_key"], "field": "compatibility", "yaml": data.get("compatibility")})
        consumer = str(data.get("consumer") or "")
        if consumer and not (ROOT / consumer).exists():
            contract_drift.append({"page": page["page_key"], "field": "consumer_path_missing", "yaml": consumer})
    add(
        "GOV-027",
        "PASS" if not contract_drift else "FAIL",
        "16 份页面契约有编号、版本、生产方、使用方、兼容性，且与注册表一致",
        evidence=contract_drift[:10] or "16/16",
    )
    if len(contract_ids_in_yaml) != len(set(contract_ids_in_yaml)):
        add("GOV-028", "FAIL", "页面契约编号重复", evidence=contract_ids_in_yaml)
    else:
        add("GOV-028", "PASS", "页面契约编号无重复")

    # 4. Asset manifest
    asset_items = assets.get("assets", [])
    asset_ids = [asset.get("asset_id") for asset in asset_items]
    add("GOV-030", "PASS" if len(asset_items) >= 160 else "WARN", f"素材清单 {len(asset_items)} 项", evidence={"count": len(asset_items)})
    if len(asset_ids) != len(set(asset_ids)):
        add("GOV-031", "FAIL", "asset_id 重复")
    else:
        add("GOV-031", "PASS", "asset_id 无重复")

    missing_assets = []
    hash_mismatches = []
    for asset in asset_items:
        path = ROOT / str(asset.get("source_path", ""))
        if not path.exists():
            missing_assets.append(asset.get("source_path"))
            continue
        if asset.get("file_hash") and sha256_file(path) != asset["file_hash"]:
            hash_mismatches.append(asset.get("source_path"))
    add("GOV-032", "PASS" if not missing_assets else "FAIL", "素材路径全部存在", evidence=missing_assets[:10] or f"{len(asset_items)}/{len(asset_items)}")
    add("GOV-033", "PASS" if not hash_mismatches else "FAIL", "素材哈希与清单一致", evidence=hash_mismatches[:10] or "0 mismatch")
    license_missing = [asset.get("asset_id") for asset in asset_items if asset.get("license") in ("", None, "UNSPECIFIED")]
    add(
        "GOV-034",
        "WARN" if license_missing else "PASS",
        f"素材许可未登记 {len(license_missing)} 项" if license_missing else f"素材许可已登记 {len(asset_items)} 项",
        evidence=license_missing[:10] if license_missing else "0 unspecified",
        fix="为素材补 license 字段；这是真实缺口，不伪造",
    )
    license_policy = ROOT / "docs" / "ASSET-LICENSE-POLICY.md"
    license_basis_missing = [
        asset.get("asset_id")
        for asset in asset_items
        if not asset.get("license_basis")
        or not asset.get("license_evidence")
        or not isinstance(asset.get("third_party"), bool)
    ]
    license_evidence_missing = [
        asset.get("asset_id")
        for asset in asset_items
        if asset.get("license_evidence") and not (ROOT / str(asset["license_evidence"])).exists()
    ]
    add(
        "GOV-035",
        "PASS" if license_policy.exists() and not license_basis_missing and not license_evidence_missing else "FAIL",
        "素材许可依据、第三方标记与政策文件齐全",
        evidence={
            "policy": license_policy.exists(),
            "basis_missing": license_basis_missing[:10],
            "evidence_missing": license_evidence_missing[:10],
        },
        fix="补 docs/ASSET-LICENSE-POLICY.md 或素材许可字段；外部素材必须单独登记",
    )

    # 5. Component registry
    component_items = components.get("components", [])
    component_ids = [item.get("component_id") for item in component_items]
    if len(component_ids) != len(set(component_ids)):
        add("GOV-040", "FAIL", "component_id 重复")
    else:
        add("GOV-040", "PASS", f"组件注册 {len(component_items)} 项，ID 无重复")
    missing_component_files = []
    for item in component_items:
        location = str(item.get("code_location", "")).split("::", 1)[0]
        if location and not (ROOT / location).exists():
            missing_component_files.append(location)
    add("GOV-041", "PASS" if not missing_component_files else "FAIL", "组件代码位置存在", evidence=missing_component_files or "all present")

    # 6. Design-to-code map
    map_pages = design_map.get("pages", [])
    map_page_ids = [page.get("ui_page_id") for page in map_pages]
    add(
        "GOV-050",
        "PASS" if len(map_pages) == 16 and set(map_page_ids) == set(page_ids) else "FAIL",
        "设计与代码映射覆盖 16/16 页面",
        evidence={"mapped": len(map_pages), "missing": sorted(set(page_ids) - set(map_page_ids))},
    )
    missing_map_targets = []
    for page in map_pages:
        for relative in [page.get("code", {}).get("panel_file"), page.get("design", {}).get("contract_file"), page.get("design", {}).get("screenshot")]:
            if relative and not (ROOT / relative).exists():
                missing_map_targets.append(relative)
        for test in page.get("code", {}).get("tests", []):
            if not (ROOT / test).exists():
                missing_map_targets.append(test)
    add("GOV-051", "PASS" if not missing_map_targets else "FAIL", "映射中的代码/契约/截图/测试文件均存在", evidence=missing_map_targets[:10] or "all present")
    missing_common_tests = [test for test in design_map.get("common_tests", []) if not (ROOT / test).exists()]
    add("GOV-052", "PASS" if not missing_common_tests else "FAIL", "公共测试文件存在", evidence=missing_common_tests or "all present")

    # 7. Agent registry
    agent_items = agents.get("agents", [])
    if len(agent_items) == 1 and agent_items[0].get("project_id") == project_id:
        add("GOV-060", "PASS", "单 Agent 注册与项目身份一致", evidence={"agent_id": agent_items[0].get("agent_id")})
    else:
        add("GOV-060", "FAIL", "Agent 注册与项目身份不一致或数量异常", evidence={"count": len(agent_items)})

    # 7b. Task registry
    task_items = tasks.get("tasks", [])
    task_ids = [task.get("task_id") for task in task_items]
    agent_ids = {agent.get("agent_id") for agent in agent_items}
    allowed_task_status = {"PENDING", "ASSIGNED", "RUNNING", "REVIEW", "COMPLETED", "FAILED", "BLOCKED", "CANCELLED"}
    task_drift = []
    for task in task_items:
        if task.get("project_id") != project_id:
            task_drift.append({"task": task.get("task_id"), "field": "project_id"})
        if task.get("owner_agent") not in agent_ids:
            task_drift.append({"task": task.get("task_id"), "field": "owner_agent", "value": task.get("owner_agent")})
        if task.get("status") not in allowed_task_status:
            task_drift.append({"task": task.get("task_id"), "field": "status", "value": task.get("status")})
        for dependency in task.get("depends_on", []):
            if dependency not in task_ids:
                task_drift.append({"task": task.get("task_id"), "field": "depends_on", "value": dependency})
    if len(task_ids) != len(set(task_ids)):
        task_drift.append({"field": "duplicate_task_id"})
    add("GOV-061", "PASS" if task_items and not task_drift else "FAIL", f"任务注册 {len(task_items)} 项，编号/负责人/状态/依赖一致", evidence=task_drift[:10] or "all valid")

    # 7c. Design change registry
    change_items = changes.get("changes", [])
    change_ids = [change.get("change_id") for change in change_items]
    allowed_sync = {"NOT_SYNCED", "SYNC_REQUIRED", "IN_PROGRESS", "IMPLEMENTED", "VERIFIED", "ACCEPTED", "NOT_APPLICABLE"}
    change_drift = []
    for change in change_items:
        if change.get("project_id") != project_id:
            change_drift.append({"change": change.get("change_id"), "field": "project_id"})
        if change.get("sync_status") not in allowed_sync:
            change_drift.append({"change": change.get("change_id"), "field": "sync_status", "value": change.get("sync_status")})
        page_id = change.get("ui_page_id")
        if page_id is not None and page_id not in page_ids:
            change_drift.append({"change": change.get("change_id"), "field": "ui_page_id", "value": page_id})
        for affected in change.get("affected_pages", []):
            if affected not in page_ids:
                change_drift.append({"change": change.get("change_id"), "field": "affected_pages", "value": affected})
    if len(change_ids) != len(set(change_ids)):
        change_drift.append({"field": "duplicate_change_id"})
    add("GOV-062", "PASS" if not change_drift else "FAIL", f"设计变更注册 {len(change_items)} 项，编号/页面/同步状态一致", evidence=change_drift[:10] or "0 changes or all valid")

    # 8. Governance docs and index
    start_here = ROOT / "governance" / "00-START-HERE.md"
    gap = ROOT / "docs" / "GOVERNANCE-GAP-ANALYSIS.md"
    plan = ROOT / "docs" / "GOVERNANCE-IMPLEMENTATION-PLAN.md"
    add("GOV-070", "PASS" if start_here.exists() else "FAIL", "治理入口 governance/00-START-HERE.md 存在")
    add("GOV-071", "PASS" if gap.exists() and plan.exists() else "FAIL", "差距分析与实施方案存在", evidence={"gap": gap.exists(), "plan": plan.exists()})
    index_text = (ROOT / "docs" / "INDEX.md").read_text(encoding="utf-8") if (ROOT / "docs" / "INDEX.md").exists() else ""
    add("GOV-072", "PASS" if "governance/00-START-HERE.md" in index_text else "WARN", "docs/INDEX.md 已链接治理入口", fix="把治理入口加入 docs/INDEX.md")

    status_text = (ROOT / "docs" / "STATUS.md").read_text(encoding="utf-8") if (ROOT / "docs" / "STATUS.md").exists() else ""
    progress_text = (ROOT / "docs" / "PROGRESS.md").read_text(encoding="utf-8") if (ROOT / "docs" / "PROGRESS.md").exists() else ""
    page_count = len(pages)
    module_count = len(module_items)
    contract_count = len([contract_id for contract_id in contract_ids_in_yaml if contract_id])
    tab_count = sum(len(page.get("tabs", [])) for page in pages)
    screenshot_count = int(assets.get("summary", {}).get("by_type", {}).get("screenshot", 0))
    doc_expectations = [
        ("STATUS", status_text, "pages", [f"{page_count}/{page_count} 页"]),
        ("PROGRESS", progress_text, "pages", [f"{page_count}/{page_count} 页"]),
        ("STATUS", status_text, "modules", [f"{module_count} 模块", f"{module_count} 个模块"]),
        ("PROGRESS", progress_text, "modules", [f"{module_count} 个模块"]),
        ("STATUS", status_text, "contracts", [f"{contract_count} 份 YAML"]),
        ("STATUS", status_text, "screenshots", [f"{screenshot_count} 张"]),
        ("PROGRESS", progress_text, "screenshots", [f"{screenshot_count}/{screenshot_count} 张"]),
        ("STATUS", status_text, "tabs", [f"{tab_count}/{tab_count}"]),
        ("PROGRESS", progress_text, "tabs", [f"{tab_count}/{tab_count}"]),
    ]
    doc_drift = [
        {"doc": doc, "field": field, "expected": needles[0]}
        for doc, text, field, needles in doc_expectations
        if not any(needle in text for needle in needles)
    ]
    add(
        "GOV-073",
        "PASS" if not doc_drift else "FAIL",
        "STATUS/PROGRESS 关键计数与注册表一致",
        evidence=doc_drift or f"{len(doc_expectations)}/{len(doc_expectations)}",
        fix="以 registry 计数回改 STATUS/PROGRESS；不要手改注册表迁就文档",
    )

    # 9. Prototype and token traceability
    prototype_assets = [asset for asset in asset_items if asset.get("source_path") == "design/p8/set-a/index.html"]
    add("GOV-080", "PASS" if prototype_assets else "FAIL", "正式原型已登记且可追溯", evidence=prototype_assets[0].get("file_hash") if prototype_assets else None)
    token_asset = next((asset for asset in asset_items if asset.get("source_path") == "src/protolink/ui/assets/set-a/tokens.json"), None)
    token_version = str(design_map.get("design_tokens", {}).get("version", ""))
    if token_asset and token_version:
        token_hash = token_version.split(":", 1)[-1]
        if str(token_asset.get("file_hash", "")).startswith(token_hash):
            add("GOV-081", "PASS", "设计 token 版本与素材哈希一致")
        else:
            add("GOV-081", "FAIL", "设计 token 版本与素材哈希不一致", evidence={"version": token_version, "hash": token_asset.get("file_hash")})
    else:
        add("GOV-081", "FAIL", "缺少设计 token 版本或素材记录")

    # 9b. Runtime palette is generated from the token file, not a second map.
    try:
        from dataclasses import fields

        from protolink.ui.design_tokens import PALETTE_TOKEN_MAP, load_tokens
        from protolink.ui.theme_qt import DARK, LIGHT, build_stylesheet

        token_drift: list[dict[str, object]] = []
        palette_fields = {field.name for field in fields(DARK)}
        if set(PALETTE_TOKEN_MAP) != palette_fields:
            token_drift.append(
                {
                    "field": "mapping",
                    "missing": sorted(palette_fields - set(PALETTE_TOKEN_MAP)),
                    "extra": sorted(set(PALETTE_TOKEN_MAP) - palette_fields),
                }
            )
        tokens = load_tokens()
        for theme, palette in (("dark", DARK), ("light", LIGHT)):
            for field, token in PALETTE_TOKEN_MAP.items():
                expected = str(tokens[theme].get(token, ""))
                actual = str(getattr(palette, field))
                if actual.lower() != expected.lower():
                    token_drift.append(
                        {
                            "theme": theme,
                            "field": field,
                            "token": token,
                            "palette": actual,
                            "token_value": expected,
                        }
                    )
            resource = ROOT / "src" / "protolink" / "resources" / f"theme_{theme}.qss"
            if not resource.exists():
                token_drift.append({"theme": theme, "field": "qss", "value": "missing"})
            elif resource.read_text(encoding="utf-8") != build_stylesheet(theme):
                token_drift.append({"theme": theme, "field": "qss", "value": "drift"})
        add(
            "GOV-082",
            "PASS" if not token_drift else "FAIL",
            f"令牌单源：Palette {len(PALETTE_TOKEN_MAP)} 字段全部来自 tokens.json，QSS 与生成结果一致",
            evidence=token_drift[:10] or f"{len(PALETTE_TOKEN_MAP)} fields",
            fix="以 tokens.json 为准重建 Palette 与 QSS，禁止在 theme_qt.py 再维护第二套颜色",
        )
    except Exception as exc:  # pragma: no cover - diagnostic path
        add(
            "GOV-082",
            "FAIL",
            f"令牌单源检查无法执行：{exc}",
            fix="运行 scripts/verify_theme_tokens.py --check 并修复导入/资源问题",
        )

    # 9c. Automation, UI progress, release and asset-health registries.
    automation = read_json(required_files["automation"])
    automation_entries = automation.get("automations", [])
    automation_ids = [str(item.get("automation_id", "")) for item in automation_entries]
    automation_missing = [
        str(item.get("automation_id", ""))
        for item in automation_entries
        if not item.get("entrypoint_exists", (ROOT / str(item.get("entrypoint", ""))).exists())
    ]
    add(
        "GOV-093",
        "PASS"
        if automation_entries and len(set(automation_ids)) == len(automation_ids) and not automation_missing
        else "FAIL",
        f"自动化注册表：{len(automation_entries)} 项，业务/治理分列，入口与 ID 唯一",
        evidence={
            "total": len(automation_entries),
            "business": automation.get("summary", {}).get("business"),
            "governance": automation.get("summary", {}).get("governance"),
            "missing_entrypoints": automation_missing,
        },
        fix="运行 scripts/build_automation_registry.py；新增入口必须登记且存在",
    )

    ui_progress = read_json(required_files["ui_progress"])
    progress_pages = ui_progress.get("pages", [])
    expected_stages = [f"W{index}" for index in range(9)]
    stage_order = ui_progress.get("stage_order", [])
    matrix_valid = (
        len(progress_pages) == 16
        and stage_order == expected_stages
        and all(set(page.get("stages", {})) == set(expected_stages) for page in progress_pages)
    )
    add(
        "GOV-094",
        "PASS" if matrix_valid else "FAIL",
        f"UI 进度矩阵：{len(progress_pages)} 页 × {len(stage_order)} 阶段，W0–W8 无缺列",
        evidence={
            "pages": len(progress_pages),
            "stage_order": stage_order,
            "pages_all_applicable_passed": ui_progress.get("summary", {}).get("pages_all_applicable_passed"),
        },
        fix="运行 scripts/build_ui_progress.py；每页必须有 W0–W8 九列",
    )

    release = read_json(required_files["release"])
    release_rows = release.get("releases", [])
    bad_releases = [
        row.get("release_id")
        for row in release_rows
        if row.get("status") == "READY"
        and (
            row.get("signature", {}).get("status") != "SIGNED"
            or int(row.get("artifact_count", 0)) == 0
        )
    ]
    add(
        "GOV-095",
        "PASS" if release_rows and not bad_releases else "FAIL",
        f"发布登记：{len(release_rows)} 条；READY 必须同时有签名与产物，当前不伪造发布",
        evidence={
            "version": release.get("current_version"),
            "statuses": [row.get("status") for row in release_rows],
            "bad_ready": bad_releases,
        },
        fix="没有签名/干净机/产物时只能登记 NOT_READY；不要改状态冒充发布",
    )

    asset_summary = read_json(required_files["assets"]).get("summary", {})
    screenshot_count = int(asset_summary.get("by_type", {}).get("screenshot", 0))
    hashes = [str(item.get("file_hash", "")) for item in read_json(required_files["assets"]).get("assets", [])]
    pack_count = read_json("src/protolink/ui/assets/set-a/manifest.json").get("counts", {}).get("screenshots")
    add(
        "GOV-096",
        "PASS"
        if screenshot_count == int(pack_count or -1) and len(hashes) == len(set(hashes))
        else "FAIL",
        f"素材唯一性：{len(hashes)} 项、{len(set(hashes))} 个唯一哈希；截图 {screenshot_count} 与资产包 {pack_count} 一致",
        evidence={"assets": len(hashes), "unique_hashes": len(set(hashes)), "screenshot_count": screenshot_count, "pack_count": pack_count},
        fix="重跑 scripts/build_governance_registry.py 与 scripts/audit_assets.py；修正资产包计数",
    )

    secret_path = ROOT / "dist" / "governance" / "secret-scan.json"
    restore_path = ROOT / "dist" / "governance" / "restore-drill.json"
    secret_status = "MISSING"
    restore_status = "MISSING"
    if secret_path.exists():
        secret_status = str(json.loads(secret_path.read_text(encoding="utf-8")).get("summary", {}).get("status", "UNKNOWN"))
    if restore_path.exists():
        restore_status = str(json.loads(restore_path.read_text(encoding="utf-8")).get("status", "UNKNOWN"))
    add(
        "GOV-097",
        "PASS" if secret_status == "PASS" and restore_status == "PASS" else "WARN",
        f"安全与恢复证据：密钥扫描 {secret_status}，归档恢复 {restore_status}",
        evidence={"secret_scan": secret_status, "restore_drill": restore_status},
        fix="运行 scripts/scan_secrets.py 与 scripts/run_restore_drill.py；缺失时保持 WARN，不冒充 PASS",
    )

    # 10. Truth alignment warnings
    visual_fail = int(ui.get("summary", {}).get("visual_fail", -1))
    add(
        "GOV-090",
        "PASS" if visual_fail == 16 else "WARN",
        f"UI 注册中视觉未通过页数：{visual_fail}/16（与当前像素门 0/16 对齐）",
        evidence={"visual_fail": visual_fail},
        fix="若像素门已变化，重跑像素门并重建注册表",
    )

    # 11. Strict prototype coverage
    try:
        live_coverage = compute_coverage(ROOT)
        report_path = ROOT / COVERAGE_REPORT_PATH
        coverage_drift: list[dict[str, object]] = []
        if not report_path.exists():
            coverage_drift.append({"field": "report", "value": "missing"})
            saved_coverage = {}
        else:
            saved_coverage = json.loads(report_path.read_text(encoding="utf-8"))
            for field in ("product_pages", "items_per_page", "expected_total", "covered_total", "coverage_ratio"):
                if saved_coverage.get(field) != live_coverage.get(field):
                    coverage_drift.append(
                        {
                            "field": field,
                            "saved": saved_coverage.get(field),
                            "current": live_coverage.get(field),
                        }
                    )
            saved_excluded = [
                (item.get("page_key"), item.get("covered"), item.get("expected"), item.get("ratio"))
                for item in saved_coverage.get("excluded_pages", [])
            ]
            live_excluded = [
                (item.get("page_key"), item.get("covered"), item.get("expected"), item.get("ratio"))
                for item in live_coverage.get("excluded_pages", [])
            ]
            if saved_excluded != live_excluded:
                coverage_drift.append({"field": "excluded_pages", "saved": saved_excluded, "current": live_excluded})
        add(
            "GOV-091",
            "PASS" if not coverage_drift else "FAIL",
            f"严格 20 项覆盖 {live_coverage['covered_total']}/{live_coverage['expected_total']}，与当前截图清单一致",
            evidence=coverage_drift[:10]
            or {
                "product": f"{live_coverage['covered_total']}/{live_coverage['expected_total']}",
                "excluded": [
                    f"{item['page_key']}={item['covered']}/{item['expected']}"
                    for item in live_coverage.get("excluded_pages", [])
                ],
            },
            fix="重跑 scripts/prototype_coverage.py；不要手改报告",
        )

        ui_coverage = ui.get("summary", {}).get("coverage", {})
        ui_coverage_drift = []
        for field in ("product_pages", "items_per_page", "expected_total", "covered_total", "coverage_ratio"):
            if ui_coverage.get(field) != live_coverage.get(field):
                ui_coverage_drift.append(
                    {
                        "field": field,
                        "registry": ui_coverage.get(field),
                        "report": live_coverage.get(field),
                    }
                )
        add(
            "GOV-092",
            "PASS" if not ui_coverage_drift else "FAIL",
            "UI 注册覆盖汇总与严格覆盖报告一致",
            evidence=ui_coverage_drift[:10] or "15 pages × 20 items",
            fix="重跑 scripts/build_governance_registry.py",
        )
    except Exception as exc:  # pragma: no cover - defensive for environment issues
        add("GOV-091", "FAIL", "无法重算严格覆盖", evidence=str(exc), fix="检查 screenshots/manifest.json 与 prototype-coverage.json")
        add("GOV-092", "FAIL", "无法核对 UI 注册覆盖汇总", evidence=str(exc), fix="检查 registry/ui-registry.json")

    return finish(checks, args.json)


def finish(checks: list[dict[str, object]], print_json: bool) -> int:
    passed = sum(1 for check in checks if check["status"] == "PASS")
    warned = sum(1 for check in checks if check["status"] == "WARN")
    failed = sum(1 for check in checks if check["status"] == "FAIL")
    overall = "PASS" if failed == 0 and warned == 0 else "PARTIAL" if failed == 0 else "FAIL"
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "scope": str(ROOT),
        "summary": {"overall": overall, "pass": passed, "warn": warned, "fail": failed, "total": len(checks)},
        "checks": checks,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if print_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for check in checks:
            print(f'[{check["status"]}] {check["check_id"]} {check["message"]}')
        print(f"\noverall={overall} pass={passed} warn={warned} fail={failed}")
        print(f"report={REPORT_PATH.relative_to(ROOT)}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
