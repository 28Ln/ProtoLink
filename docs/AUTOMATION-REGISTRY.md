# 自动化注册表

> 由 `scripts/build_automation_registry.py` 生成；业务自动化与治理门禁分开登记。状态只表示实现/证据程度，不冒充验收通过。

| ID | 名称 | 类型 | 触发 | 入口 | 测试 | 状态 | 缺口 |
|---|---|---|---|---|---|---|---|
| AUT-PL-001 | 自动化规则引擎 | business | `manual-rule-run` | `src/protolink/application/rule_engine_service.py` | `tests/test_rule_engine_service.py`<br>`tests/test_automation_rule_profiles.py` | **PARTIAL** | 规则动作已可执行，但动作尚未进入统一证据链，重跑审计未闭环。 |
| AUT-PL-002 | 脚本控制台 | business | `manual-script-run` | `src/protolink/application/script_console_service.py` | `tests/test_script_console_service.py`<br>`tests/test_script_host_service.py` | **PARTIAL** | 脚本已归档，但确定性回放与审计证据未闭环。 |
| AUT-PL-003 | 定时任务 | business | `timer` | `src/protolink/application/timed_task_service.py` | `tests/test_timed_task_service.py` | **PARTIAL** | 定时任务可运行，但跨重启与证据回放未验证。 |
| AUT-PL-004 | 自动响应运行时 | business | `rule-toggle` | `src/protolink/application/auto_response_runtime_service.py` | `tests/test_auto_response_runtime_service.py`<br>`tests/test_auto_response.py` | **PARTIAL** | 安全边界存在，但动作与证据链的关联仍需补齐。 |
| AUT-PL-005 | 通道桥接运行时 | business | `manual-bridge-start` | `src/protolink/application/channel_bridge_runtime_service.py` | `tests/test_channel_bridge_runtime_service.py` | **PARTIAL** | 桥接可运行，但统一证据与失败归因未闭环。 |
| AUT-PL-006 | 设备扫描准备 | business | `rule-action` | `src/protolink/core/device_scan.py` | `tests/test_device_scan.py`<br>`tests/test_device_scan_execution_service.py` | **PARTIAL** | 扫描准备可生成任务，但真实设备执行证据未验证。 |
| AUT-PL-007 | 全量自检 | governance | `manual-or-ci` | `scripts/run_full_test_suite.py` | — | **ACTIVE** | 当前基线 558 passed / 93 files，0 failed；每次改动后重跑。 |
| AUT-PL-008 | 治理完整性检查 | governance | `manual-or-ci` | `scripts/governance_check.py` | — | **ACTIVE** | 最近一次 43 PASS / 0 WARN / 0 FAIL；注册表重建后复跑。 |
| AUT-PL-009 | 原型严格覆盖重算 | governance | `manual-or-ci` | `scripts/prototype_coverage.py` | — | **ACTIVE** | 只覆盖 normal 4 项；20 项严格覆盖仍需逐页补齐。 |
| AUT-PL-010 | 素材健康审计 | governance | `manual` | `scripts/audit_assets.py` | `tests/test_asset_manifest_health.py` | **PASS** | 当前 172 项、0 重复、0 缺口；新增素材后需重跑。 |
| AUT-PL-011 | 主题令牌单源校验 | governance | `manual-or-ci` | `scripts/verify_theme_tokens.py` | `tests/test_theme_token_single_source.py` | **PASS** | 36 个 Palette 字段全部来自 tokens.json；改 token 后需重生成 QSS。 |
| AUT-PL-012 | UI 进度矩阵 | governance | `manual` | `scripts/build_ui_progress.py` | `tests/test_governance_registries.py` | **ACTIVE** | 状态镜像；不改变门禁。 |
| AUT-PL-013 | 视觉修复队列 | governance | `manual-after-pixel-run` | `scripts/build_visual_repair_queue.py` | — | **ACTIVE** | 队列全部 OPEN；只有复测通过才可标 RESOLVED。 |

汇总：13 项（业务 6、治理 7）；入口缺失 0 项。
