"""Build ProtoLink governance registries from the canonical repository truth.

This script is deliberately a *builder*, not a hand-maintained mirror:
- modules come from ``src/protolink/catalog.py``;
- pages, tabs and names come from ``pages.json``;
- screenshots come from the Set A manifest;
- contracts come from ``design/p8/contracts/*.yaml``;
- every asset gets a SHA256 and an ID.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\build_governance_registry.py
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from protolink.catalog import build_module_catalog  # noqa: E402
from prototype_coverage import REPORT_PATH as COVERAGE_REPORT_PATH  # noqa: E402
from prototype_coverage import compute_coverage  # noqa: E402

PROJECT_ID = "PRJ-PROTOLINK-001"
GOVERNANCE_VERSION = "1.0.0"
DESIGN_VERSION = "set-a-v2"
IMPLEMENTATION_VERSION = "0.2.5"
UPDATED_AT = "2026-12-03"
PROTOTYPE_SOURCE = "design/p8/set-a/index.html"
TOKENS_FILE = "src/protolink/ui/assets/set-a/tokens.json"
SHOTS_MANIFEST = "design/p8/set-a/shots/manifest.json"
CONTRACTS_DIR = "design/p8/contracts"
LICENSE_POLICY = "docs/ASSET-LICENSE-POLICY.md"

PAGE_META = {
    "dashboard": {
        "family": "A",
        "layout": "dashboard",
        "panel_file": "src/protolink/ui/main_window.py",
        "panel_class": "ProtoLinkMainWindow._build_dashboard_panel",
        "tests": ["tests/test_ui_main_window.py", "tests/test_catalog.py", "tests/test_product_copy.py"],
    },
    "serial_studio": {
        "family": "S",
        "layout": "stream",
        "panel_file": "src/protolink/ui/serial_panel.py",
        "panel_class": "SerialStudioPanel",
        "tests": [
            "tests/test_ui_serial_panel.py",
            "tests/test_ui_serial_context.py",
            "tests/test_serial_service.py",
            "tests/test_serial_transport.py",
            "tests/test_serial_profiles.py",
        ],
    },
    "tcp_client": {
        "family": "B",
        "layout": "stream",
        "panel_file": "src/protolink/ui/tcp_client_panel.py",
        "panel_class": "TcpClientPanel",
        "tests": [
            "tests/test_ui_tcp_client_panel.py",
            "tests/test_tcp_client_service.py",
            "tests/test_tcp_client_transport.py",
            "tests/test_tcp_client_profiles.py",
        ],
    },
    "tcp_server": {
        "family": "B",
        "layout": "stream",
        "panel_file": "src/protolink/ui/tcp_server_panel.py",
        "panel_class": "TcpServerPanel",
        "tests": [
            "tests/test_ui_tcp_server_panel.py",
            "tests/test_tcp_server_service.py",
            "tests/test_tcp_server_transport.py",
            "tests/test_tcp_server_profiles.py",
        ],
    },
    "udp_lab": {
        "family": "B",
        "layout": "stream",
        "panel_file": "src/protolink/ui/udp_panel.py",
        "panel_class": "UdpPanel",
        "tests": [
            "tests/test_ui_udp_panel.py",
            "tests/test_udp_service.py",
            "tests/test_udp_transport.py",
            "tests/test_udp_profiles.py",
        ],
    },
    "mqtt_client": {
        "family": "B",
        "layout": "stream",
        "panel_file": "src/protolink/ui/mqtt_client_panel.py",
        "panel_class": "MqttClientPanel",
        "tests": [
            "tests/test_ui_mqtt_client_panel.py",
            "tests/test_mqtt_client_service.py",
            "tests/test_mqtt_client_transport.py",
            "tests/test_mqtt_client_profiles.py",
        ],
    },
    "mqtt_server": {
        "family": "B",
        "layout": "stream",
        "panel_file": "src/protolink/ui/mqtt_server_panel.py",
        "panel_class": "MqttServerPanel",
        "tests": [
            "tests/test_ui_mqtt_server_panel.py",
            "tests/test_mqtt_server_service.py",
            "tests/test_mqtt_server_transport.py",
            "tests/test_mqtt_server_profiles.py",
        ],
    },
    "modbus_rtu_lab": {
        "family": "C",
        "layout": "protocol",
        "panel_file": "src/protolink/ui/modbus_rtu_panel.py",
        "panel_class": "ModbusRtuLabPanel",
        "tests": [
            "tests/test_ui_modbus_rtu_panel.py",
            "tests/test_modbus_rtu_parser.py",
            "tests/test_modbus_rtu_workflow_acceptance.py",
        ],
    },
    "modbus_tcp_lab": {
        "family": "C",
        "layout": "protocol",
        "panel_file": "src/protolink/ui/modbus_tcp_panel.py",
        "panel_class": "ModbusTcpLabPanel",
        "tests": [
            "tests/test_ui_modbus_tcp_panel.py",
            "tests/test_modbus_tcp_parser.py",
            "tests/test_modbus_tcp_workflow_acceptance.py",
        ],
    },
    "register_monitor": {
        "family": "C",
        "layout": "registers",
        "panel_file": "src/protolink/ui/register_monitor_panel.py",
        "panel_class": "RegisterMonitorPanel",
        "tests": [
            "tests/test_ui_register_monitor_panel.py",
            "tests/test_ui_register_monitor_exchange.py",
            "tests/test_register_monitor.py",
            "tests/test_register_monitor_service.py",
        ],
    },
    "automation_rules": {
        "family": "D",
        "layout": "rules",
        "panel_file": "src/protolink/ui/automation_rules_panel.py",
        "panel_class": "AutomationRulesPanel",
        "tests": [
            "tests/test_ui_automation_rules_panel.py",
            "tests/test_rule_engine_service.py",
            "tests/test_auto_response.py",
            "tests/test_auto_response_runtime_service.py",
            "tests/test_automation_rule_profiles.py",
        ],
    },
    "script_console": {
        "family": "D",
        "layout": "script",
        "panel_file": "src/protolink/ui/script_console_panel.py",
        "panel_class": "ScriptConsolePanel",
        "tests": [
            "tests/test_ui_script_console_panel.py",
            "tests/test_script_console_service.py",
            "tests/test_script_host_service.py",
        ],
    },
    "packet_inspector": {
        "family": "D",
        "layout": "inspector",
        "panel_file": "src/protolink/ui/packet_inspector_panel.py",
        "panel_class": "PacketInspectorPanel",
        "tests": [
            "tests/test_ui_packet_console.py",
            "tests/test_packet_inspector.py",
            "tests/test_packet_replay.py",
            "tests/test_packet_replay_service.py",
            "tests/test_packet_table_model.py",
            "tests/test_raw_packet_composer.py",
        ],
    },
    "event_waveform": {
        "family": "W",
        "layout": "waveform",
        "panel_file": "src/protolink/ui/event_waveform_panel.py",
        "panel_class": "EventWaveformPanel",
        "tests": ["tests/test_ui_event_waveform_panel.py", "tests/test_event_waveform.py"],
    },
    "data_tools": {
        "family": "D",
        "layout": "tools",
        "panel_file": "src/protolink/ui/data_tools_panel.py",
        "panel_class": "DataToolsPanel",
        "tests": ["tests/test_ui_data_tools_panel.py", "tests/test_data_tools_service.py"],
    },
    "network_tools": {
        "family": "D",
        "layout": "network",
        "panel_file": "src/protolink/ui/network_tools_panel.py",
        "panel_class": "NetworkToolsPanel",
        "tests": ["tests/test_ui_network_tools_panel.py", "tests/test_network_tools_service.py"],
    },
}

COMMON_TESTS = [
    "tests/test_ui_page_tabs.py",
    "tests/test_ui_page_primitives.py",
    "tests/test_ui_p7_primitives.py",
    "tests/test_ui_state_primitives.py",
    "tests/test_ui_owner_surface_consistency.py",
]

COMPONENTS = [
    ("CMP-PL-001", "应用壳层 Shell", "src/protolink/ui/main_window.py", "窗口、顶栏、内容区、Dock 的组合边界"),
    ("CMP-PL-002", "侧边栏 Sidebar", "src/protolink/ui/main_window.py", "模块导航、分组、折叠为 56px"),
    ("CMP-PL-003", "顶栏 Topbar", "src/protolink/ui/main_window.py", "窗口标题、主题切换、窗口按钮"),
    ("CMP-PL-004", "模块导航 ModuleNav", "src/protolink/ui/main_window.py", "16 模块入口、当前页高亮"),
    ("CMP-PL-005", "页内 Tab PageTabs", "src/protolink/ui/widgets/p7_primitives.py", "每页 3 个真实 Tab"),
    ("CMP-PL-006", "表格 RecordTable", "src/protolink/ui/widgets/p7_primitives.py", "表头、行、虚拟滚动入口"),
    ("CMP-PL-007", "对话框 Dialog", "src/protolink/ui/serial_panel.py", "串口配置等 QDialog 变体"),
    ("CMP-PL-008", "抽屉 Drawer", "src/protolink/ui/widgets/help_drawer.py", "帮助抽屉、表单抽屉"),
    ("CMP-PL-009", "命令面板 CommandPalette", "src/protolink/ui/command_palette.py", "Ctrl+K 命令入口"),
    ("CMP-PL-010", "Toast", "src/protolink/ui/widgets/toast.py", "轻提示、错误提示"),
    ("CMP-PL-011", "状态浮层 PageStateOverlay", "src/protolink/ui/widgets/p7_primitives.py", "空/加载/等待/错误/故障状态面"),
    ("CMP-PL-012", "波形画布 WaveCanvas", "src/protolink/ui/wave_canvas.py", "事件轨、信号波形、游标"),
    ("CMP-PL-013", "证据条 Dock", "src/protolink/ui/main_window.py", "底部证据与状态条"),
]


def load_json(relative: str) -> object:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def png_size(path: Path) -> tuple[int, int] | None:
    try:
        with path.open("rb") as handle:
            header = handle.read(24)
        if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
            return None
        width, height = struct.unpack(">II", header[16:24])
        return int(width), int(height)
    except OSError:
        return None


def svg_size(path: Path) -> tuple[int, int] | None:
    text = path.read_text(encoding="utf-8", errors="ignore")[:800]
    width = re.search(r'width="([0-9.]+)', text)
    height = re.search(r'height="([0-9.]+)', text)
    if width and height:
        return int(float(width.group(1))), int(float(height.group(1)))
    return None


def contract_page_map() -> dict[str, dict[str, str]]:
    mapping: dict[str, dict[str, str]] = {}
    for path in sorted((ROOT / CONTRACTS_DIR).glob("*.yaml")):
        if path.name == "_TEMPLATE.yaml":
            continue
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        page = str(data.get("page") or "")
        if not page:
            continue
        mapping[page] = {
            "file": str(path.relative_to(ROOT)).replace("\\", "/"),
            "contract_id": str(data.get("contract_id") or ""),
            "version": str(data.get("version") or "1.0.0"),
            "producer": str(data.get("producer") or "design/p8/set-a"),
            "consumer": str(data.get("consumer") or ""),
            "compatibility": str(data.get("compatibility") or "backward-compatible"),
        }
    return mapping


def main() -> int:
    pages = load_json("src/protolink/ui/assets/set-a/pages.json")
    shots = load_json(SHOTS_MANIFEST)["items"]
    contracts = contract_page_map()
    page_keys = [page["key"] for page in pages]
    if len(page_keys) != len(set(page_keys)):
        raise SystemExit("pages.json contains duplicate page keys")
    missing_meta = sorted(set(page_keys) - set(PAGE_META))
    if missing_meta:
        raise SystemExit(f"PAGE_META missing pages: {missing_meta}")
    missing_contracts = sorted(set(page_keys) - set(contracts))
    if missing_contracts:
        raise SystemExit(f"Contracts missing pages: {missing_contracts}")

    page_ids = {key: f"UI-PL-{index:03d}" for index, key in enumerate(page_keys, 1)}
    contract_ids = {key: f"DC-PL-{index:03d}" for index, key in enumerate(page_keys, 1)}
    modules = build_module_catalog()
    module_ids = {module.key: f"MOD-PL-{index:03d}" for index, module in enumerate(modules, 1)}

    coverage = compute_coverage(ROOT)
    coverage_by_page = {
        item["page_key"]: item
        for item in coverage.get("pages", []) + coverage.get("excluded_pages", [])
    }

    shots_by_page: dict[str, list[dict[str, object]]] = {key: [] for key in page_keys}
    for item in shots:
        if item.get("kind") != "page":
            continue
        page_key = str(item.get("page") or "")
        if page_key in shots_by_page:
            shots_by_page[page_key].append(item)

    expected_shot_count = 8
    for key, items in shots_by_page.items():
        if len(items) != expected_shot_count:
            raise SystemExit(f"{key}: expected {expected_shot_count} page shots, got {len(items)}")

    token_hash = sha256_file(ROOT / TOKENS_FILE)
    token_version = f"{DESIGN_VERSION}:{token_hash[:19]}"

    page_records: list[dict[str, object]] = []
    for page in pages:
        key = page["key"]
        meta = PAGE_META[key]
        page_coverage = coverage_by_page.get(key, {})
        page_shots = sorted(
            shots_by_page[key],
            key=lambda item: (str(item.get("theme")), str(item.get("viewport"))),
        )
        primary = next(
            (
                item
                for item in page_shots
                if item.get("theme") == "dark" and str(item.get("viewport")).startswith("1440")
            ),
            page_shots[0],
        )
        screenshot_set = [str(item["file"]) for item in page_shots]
        page_records.append(
            {
                "ui_page_id": page_ids[key],
                "data_contract_id": contracts[key]["contract_id"] or contract_ids[key],
                "contract_version": contracts[key]["version"],
                "contract_producer": contracts[key]["producer"],
                "contract_consumer": contracts[key]["consumer"] or meta["panel_file"],
                "contract_compatibility": contracts[key]["compatibility"],
                "page_key": key,
                "page_name": page["name"],
                "family": meta["family"],
                "layout": meta["layout"],
                "route": f"module:{key}",
                "tabs": list(page.get("tabs", [])),
                "prototype_source": PROTOTYPE_SOURCE,
                "design_version": DESIGN_VERSION,
                "prototype_status": "REVIEW" if key == "event_waveform" else "APPROVED",
                "approved_by": None if key == "event_waveform" else "governance/00-START-HERE.md（canonical Set A 决策）",
                "approved_at": None if key == "event_waveform" else UPDATED_AT,
                "approval_evidence": None if key == "event_waveform" else "governance/00-START-HERE.md",
                "coverage_status": "PROPOSAL" if key == "event_waveform" else "PARTIAL",
                "coverage": {
                    "covered": int(page_coverage.get("covered", 0)),
                    "expected": int(page_coverage.get("expected", 20)),
                    "ratio": float(page_coverage.get("ratio", 0.0)),
                    "report": COVERAGE_REPORT_PATH.replace("\\", "/"),
                },
                "screenshot": str(primary["file"]),
                "screenshot_set": screenshot_set,
                "contract_file": contracts[key]["file"],
                "design_tokens_version": token_version,
                "implementation_version": IMPLEMENTATION_VERSION,
                "panel_file": meta["panel_file"],
                "panel_class": meta["panel_class"],
                "component_ids": ["CMP-PL-001", "CMP-PL-002", "CMP-PL-003", "CMP-PL-004", "CMP-PL-005"],
                "component_mapping_status": "PARTIAL",
                "asset_status": "PARTIAL",
                "implementation_status": "PARTIAL",
                "visual_status": "FAIL",
                "functional_status": "PARTIAL",
                "responsive_status": "PARTIAL",
                "acceptance_status": "PARTIAL",
                "assigned_agent": "AGT-PL-001",
                "current_task": "Batch 0 真值收口 / 原型分母重算",
                "blocker": (
                    "提案页，未进 15 页产品分母；像素门 0/16"
                    if key == "event_waveform"
                    else "像素门 0/16；生产与原型 fixture 不一致"
                ),
                "updated_at": UPDATED_AT,
            }
        )

    # --- asset manifest ---
    assets: list[dict[str, object]] = []

    def add_asset(
        path_text: str,
        asset_type: str,
        *,
        usage_pages: list[str] | None = None,
        usage_components: list[str] | None = None,
        version: str = DESIGN_VERSION,
        source: str = "repository",
        license_name: str = "Proprietary",
        license_basis: str = "pyproject.toml: license = Proprietary; repository-generated",
        third_party: bool = False,
    ) -> str:
        path = ROOT / path_text
        if not path.exists():
            raise SystemExit(f"asset missing: {path_text}")
        asset_id = f"AST-PL-{len(assets) + 1:04d}"
        dimensions = png_size(path) if path.suffix.lower() == ".png" else svg_size(path) if path.suffix.lower() == ".svg" else None
        assets.append(
            {
                "asset_id": asset_id,
                "filename": path.name,
                "asset_type": asset_type,
                "source_path": path_text.replace("\\", "/"),
                "file_hash": sha256_file(path),
                "size_bytes": path.stat().st_size,
                "version": version,
                "dimensions": {"width": dimensions[0], "height": dimensions[1]} if dimensions else None,
                "source": source,
                "license": license_name,
                "license_basis": license_basis,
                "license_evidence": LICENSE_POLICY,
                "third_party": third_party,
                "usage_pages": usage_pages or ["shared"],
                "usage_components": usage_components or [],
                "status": "VERIFIED",
            }
        )
        return asset_id

    add_asset(PROTOTYPE_SOURCE, "prototype", usage_components=["CMP-PL-001"], source="design/p8/set-a")
    add_asset("design/p8/SET-A-SPEC.md", "specification", source="design/p8")
    add_asset("design/p8/ALIGNMENT-PROTOCOL.md", "specification", source="design/p8")
    add_asset("design/p8/PROTOTYPE-COVERAGE-SPEC.md", "specification", source="design/p8")
    for key, contract_meta in sorted(contracts.items(), key=lambda item: page_ids.get(item[0], "")):
        add_asset(contract_meta["file"], "contract", usage_pages=[page_ids[key]], source="design/p8/contracts")
    add_asset(TOKENS_FILE, "design-token", usage_components=[component[0] for component in COMPONENTS], source="src/protolink/ui/assets/set-a")
    add_asset("src/protolink/ui/assets/set-a/pages.json", "page-data", source="src/protolink/ui/assets/set-a")
    add_asset("src/protolink/ui/assets/set-a/icons.json", "icon-map", source="src/protolink/ui/assets/set-a")
    add_asset("src/protolink/ui/assets/set-a/set-a.css", "stylesheet", usage_components=[component[0] for component in COMPONENTS], source="src/protolink/ui/assets/set-a")
    add_asset("src/protolink/ui/assets/set-a/logo-pl.svg", "logo", usage_components=["CMP-PL-001"], source="src/protolink/ui/assets/set-a")
    add_asset("src/protolink/resources/theme_dark.qss", "theme", usage_components=[component[0] for component in COMPONENTS], version=IMPLEMENTATION_VERSION)
    add_asset("src/protolink/resources/theme_light.qss", "theme", usage_components=[component[0] for component in COMPONENTS], version=IMPLEMENTATION_VERSION)

    shot_asset_ids: dict[str, list[str]] = {key: [] for key in page_keys}
    for item in shots:
        file_name = str(item["file"])
        path_text = f"design/p8/set-a/shots/{file_name}"
        page_key = str(item.get("page") or "")
        usage_pages = [page_ids[page_key]] if page_key in page_ids else ["shared"]
        asset_id = add_asset(path_text, "screenshot", usage_pages=usage_pages, source="design/p8/set-a/shots")
        if item.get("kind") == "page" and page_key in shot_asset_ids:
            shot_asset_ids[page_key].append(asset_id)

    # Attach screenshot asset IDs to page records after assets exist.
    page_by_key = {record["page_key"]: record for record in page_records}
    for key, ids in shot_asset_ids.items():
        page_by_key[key]["asset_ids"] = ids

    # --- registries ---
    project_manifest = {
        "schema_version": "protolink-governance-project-manifest-v1",
        "project_id": PROJECT_ID,
        "project_name": "ProtoLink",
        "project_slug": "protolink",
        "project_type": "windows-desktop-industrial-communication-workbench",
        "project_version": IMPLEMENTATION_VERSION,
        "project_status": "ACTIVE",
        "delivery_status": "PARTIAL",
        "project_owner": "ProtoLink 交付负责人",
        "project_root": ".",
        "project_entry": "src/protolink/app.py",
        "project_description": "Windows 本地工业通信 / 协议调试 / 自动化工作台，主对象是一次现场通信的可解释、可复现、可自动化证据链。",
        "project_created_at": "2026-04-14",
        "created_at_source": "docs/BLUEPRINT.md（推断，非精确创建时间）",
        "project_updated_at": UPDATED_AT,
        "governance_version": GOVERNANCE_VERSION,
        "architecture": "Python 3.11-3.13 + PySide6 6.8.3 local desktop; 16 modules; 3 closed loops; 7 chain stages",
        "modules": [module_ids[module.key] for module in modules],
        "module_registry": "registry/module-registry.json",
        "task_registry": "registry/task-registry.json",
        "change_registry": "registry/change-registry.json",
        "agents": ["AGT-PL-001"],
        "agent_registry": "registry/agent-registry.json",
        "skills": [],
        "skills_note": "当前没有项目本地 Skill 注册；使用系统内置能力。",
        "interfaces": ["serial", "tcp-client", "tcp-server", "udp", "mqtt-client", "mqtt-server"],
        "api_registry_status": "NOT_APPLICABLE",
        "api_registry_note": "桌面本地应用，当前没有外部 HTTP/RPC API；跨模块契约见 design/p8/contracts/*.yaml。",
        "dependencies": ["Python 3.11-3.13", "PySide6 6.8.3", "pytest 8.3"],
        "ui_registry": "registry/ui-registry.json",
        "design_system": "design/p8/SET-A-SPEC.md",
        "design_tokens": TOKENS_FILE,
        "prototype_source": PROTOTYPE_SOURCE,
        "prototype_coverage_report": COVERAGE_REPORT_PATH.replace("\\", "/"),
        "prototype_coverage_definition": "design/p8/prototype-coverage.json",
        "asset_manifest": "manifests/asset-manifest.json",
        "asset_license_policy": LICENSE_POLICY,
        "asset_health_report": "dist/governance/asset-health.json",
        "automation_registry": "registry/automation-registry.json",
        "ui_progress_registry": "registry/ui-progress-registry.json",
        "release_registry": "registry/release-registry.json",
        "visual_repair_queue": "dist/verify/pixel/repair-queue.json",
        "design_to_code_map": "manifests/design-to-code-map.json",
        "data_contracts": [page["data_contract_id"] for page in page_records],
    }

    module_registry = {
        "schema_version": "protolink-governance-module-registry-v1",
        "project_id": PROJECT_ID,
        "modules": [
            {
                "module_id": module_ids[module.key],
                "key": module.key,
                "name": module.name,
                "area": module.area,
                "milestone": module.milestone,
                "status": str(module.status),
                "summary": module.summary,
                "acceptance": list(module.acceptance),
                "page_id": page_ids.get(module.key),
                "panel_file": PAGE_META[module.key]["panel_file"],
                "panel_class": PAGE_META[module.key]["panel_class"],
            }
            for module in modules
        ],
    }

    agent_registry = {
        "schema_version": "protolink-governance-agent-registry-v1",
        "project_id": PROJECT_ID,
        "agents": [
            {
                "agent_id": "AGT-PL-001",
                "agent_name": "ProtoLink MainAgent",
                "project_id": PROJECT_ID,
                "role": "项目治理、任务协调与交付",
                "responsibilities": [
                    "维护单一真值与治理注册",
                    "拆分批次并执行技术任务",
                    "运行门禁并提交证据",
                    "向验收方汇报实际进度",
                ],
                "not_responsible_for": [
                    "替验收方决定项目目标或范围",
                    "伪造真机、签名或视觉验收证据",
                ],
                "capabilities": ["read-repo", "write-repo", "run-tests", "run-gates", "build-registries"],
                "permissions": ["repo:read", "repo:write", "tests:run", "gates:run"],
                "input_schema": {
                    "type": "object",
                    "required": ["task"],
                    "properties": {"task": {"type": "string"}, "constraints": {"type": "array", "items": {"type": "string"}}},
                },
                "output_schema": {
                    "type": "object",
                    "required": ["summary", "status", "artifacts", "evidence"],
                    "properties": {
                        "summary": {"type": "string"},
                        "status": {"enum": ["PASS", "PARTIAL", "FAIL", "BLOCKED"]},
                        "artifacts": {"type": "array", "items": {"type": "string"}},
                        "evidence": {"type": "array", "items": {"type": "string"}},
                    },
                },
                "invocation_method": "main_agent_entry",
                "dependencies": [],
                "execution_mode": "single-agent",
                "timeout": "none",
                "retry_policy": "none",
                "status": "ACTIVE",
                "notes": "当前仓库只注册一个主 Agent；没有子 Agent，不允许按自然语言猜测调用。",
            }
        ],
    }

    component_registry = {
        "schema_version": "protolink-governance-component-registry-v1",
        "project_id": PROJECT_ID,
        "design_version": DESIGN_VERSION,
        "components": [
            {
                "component_id": component_id,
                "name": name,
                "design_source": PROTOTYPE_SOURCE,
                "design_version": DESIGN_VERSION,
                "code_location": location,
                "properties": [],
                "states": ["default"],
                "responsive": "4 viewports",
                "acceptance_status": "PARTIAL",
                "notes": note,
            }
            for component_id, name, location, note in COMPONENTS
        ],
    }

    ui_registry = {
        "schema_version": "protolink-governance-ui-registry-v1",
        "standard_name": "prototype-manifest.json",
        "standard_mapping_note": "标准第 14 章；本文件是 ProtoLink 唯一原型清单，不另建副本。",
        "project_id": PROJECT_ID,
        "design_version": DESIGN_VERSION,
        "prototype_source": PROTOTYPE_SOURCE,
        "prototype_status": "APPROVED",
        "pages": page_records,
        "summary": {
            "page_count": len(page_records),
            "approved_pages": sum(1 for page in page_records if page["prototype_status"] == "APPROVED"),
            "review_pages": sum(1 for page in page_records if page["prototype_status"] == "REVIEW"),
            "implementation_partial": sum(1 for page in page_records if page["implementation_status"] == "PARTIAL"),
            "visual_fail": sum(1 for page in page_records if page["visual_status"] == "FAIL"),
            "coverage_unverified": sum(1 for page in page_records if page["coverage_status"] == "UNVERIFIED"),
            "coverage": {
                "product_pages": coverage["product_pages"],
                "items_per_page": coverage["items_per_page"],
                "covered_total": coverage["covered_total"],
                "expected_total": coverage["expected_total"],
                "coverage_ratio": coverage["coverage_ratio"],
                "report": COVERAGE_REPORT_PATH.replace("\\", "/"),
                "excluded_pages": [
                    {
                        "page_key": item["page_key"],
                        "covered": item["covered"],
                        "expected": item["expected"],
                        "ratio": item["ratio"],
                    }
                    for item in coverage.get("excluded_pages", [])
                ],
            },
        },
    }

    asset_manifest = {
        "schema_version": "protolink-governance-asset-manifest-v1",
        "project_id": PROJECT_ID,
        "design_version": DESIGN_VERSION,
        "assets": assets,
        "summary": {
            "total": len(assets),
            "by_type": {asset_type: sum(1 for asset in assets if asset["asset_type"] == asset_type) for asset_type in sorted({asset["asset_type"] for asset in assets})},
            "license_unspecified": sum(1 for asset in assets if asset["license"] == "UNSPECIFIED"),
            "license_declared": sum(1 for asset in assets if asset["license"] not in ("", "UNSPECIFIED")),
            "third_party": sum(1 for asset in assets if asset.get("third_party") is True),
            "license_policy": LICENSE_POLICY,
        },
    }

    design_to_code_map = {
        "schema_version": "protolink-governance-design-to-code-map-v1",
        "project_id": PROJECT_ID,
        "design_version": DESIGN_VERSION,
        "implementation_version": IMPLEMENTATION_VERSION,
        "design_tokens": {"path": TOKENS_FILE, "version": token_version},
        "common_tests": [test for test in COMMON_TESTS if (ROOT / test).exists()],
        "pages": [
            {
                "ui_page_id": page["ui_page_id"],
                "page_key": page["page_key"],
                "route": page["route"],
                "design": {
                    "prototype_source": page["prototype_source"],
                    "contract_id": page["data_contract_id"],
                    "contract_version": page["contract_version"],
                    "contract_file": page["contract_file"],
                    "contract_producer": page["contract_producer"],
                    "contract_consumer": page["contract_consumer"],
                    "contract_compatibility": page["contract_compatibility"],
                    "screenshot": f"design/p8/set-a/shots/{page['screenshot']}",
                    "screenshot_set": [f"design/p8/set-a/shots/{shot}" for shot in page["screenshot_set"]],
                },
                "code": {
                    "panel_file": page["panel_file"],
                    "panel_class": page["panel_class"],
                    "tests": [test for test in PAGE_META[page["page_key"]]["tests"] if (ROOT / test).exists()],
                },
                "status": {
                    "implementation": page["implementation_status"],
                    "visual": page["visual_status"],
                    "functional": page["functional_status"],
                    "responsive": page["responsive_status"],
                    "acceptance": page["acceptance_status"],
                },
            }
            for page in page_records
        ],
    }

    outputs = {
        "registry/project-manifest.json": project_manifest,
        "registry/module-registry.json": module_registry,
        "registry/agent-registry.json": agent_registry,
        "registry/component-registry.json": component_registry,
        "registry/ui-registry.json": ui_registry,
        "manifests/asset-manifest.json": asset_manifest,
        "manifests/design-to-code-map.json": design_to_code_map,
    }
    for relative, payload in outputs.items():
        target = ROOT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {relative}")

    print(f"project={PROJECT_ID} modules={len(modules)} pages={len(page_records)} assets={len(assets)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
