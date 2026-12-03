# Changelog

> 历史条目中的数字为当时口径，不作为当前真值；当前进度统一看 `docs/STATUS.md`。

## 2026-12-04 (R1.0 证据链与可诊断性纵切)

用户要求在没有真实设备的情况下先把功能代码做完，并严格推进文档、证据与提交。本轮不做 16 页 W5，只做一条“可诊断、可举证、可同源”的纵切。

- 新增 `--diagnose --json`：12 项运行诊断，覆盖 settings、TEMP 路径、工作区目录/manifest/嵌套、transport 与 failure 日志、存储预算、写入探针、插件清单；仓库 11 PASS / 1 WARN / 0 FAIL。
- 日志预算：`WorkspaceJsonlLogWriter` 500 MB / 24 h 停写，只记一次 `log_budget_exceeded`，不删除旧日志；新增 `workspace/logs/application.log` 5 MB × 3 轮转。
- 证据链 v1：`protolink-evidence-v1` 规范化 JSON 哈希链；`--export-evidence` / `--verify-evidence` / `--read-evidence`；篡改可被 `sha256 mismatch` 或 `record_hash mismatch` 拒绝。
- 同源 demo：`src/protolink/resources/fixtures/demo-session.json` 驱动 `PROTOLINK_DEMO=1` Dashboard；`scripts/verify_fixture_parity.py` 校验 fixture、原型常量与 demo 审计全部 PASS。
- 原型修正：`design/p8/set-a/index.html` 从“15 模块 · 15 页”改为“16 模块 · 16 页”，模块健康补“工作台”并合计 16。
- 文档真值：根审计 22/22 → 23/23；活动文档 14 → 15；TASK-0001 状态改 done；新增 `TASK-0002-r1-spine.md`；`STATE.json` 增 `M-R1-SPINE`；新增 `cleanup-inventory.md`，只登记不删除。
- 结果：全量 579 passed / 97 files / 0 failed；像素门仍 0/16；真机/HIL 仍 0 项已验，不宣称真机通过。

## 2026-12-03 (文档收敛：31 份并到 13 份)

用户判定上一轮治理“机制建了、文档层越治越多”，选择 A 方案：保留映射法，把文档真正收敛。

- 合并：`BLUEPRINT` 吸收项目简报/架构/路线图；`STATUS` 吸收进度与功能边界；`seal/LEDGER` 吸收 16 模块进度；`VALIDATION` 吸收演示脚本；`EXTENSION_CONTRACT` 吸收错误策略与导入导出；`governance/00-START-HERE` 吸收审计快照/差距分析/实施方案/风险清单/清理台账
- 删除 17 份被合并或被替代的文档：`PROGRESS`、`PROJECT_BRIEF`、`ARCHITECTURE`、`ROADMAP`、`AUDIT`、`GOVERNANCE-GAP-ANALYSIS`、`GOVERNANCE-IMPLEMENTATION-PLAN`、`RISK_REGISTER`、`CLEANUP-LEDGER`、`DEMO-SCRIPT`、`ERROR_POLICY`、`IMPORT_EXPORT`、`AUTOMATION-REGISTRY`、`RELEASE-REGISTRY`、`UI-PROGRESS-MATRIX`、`VISUAL-REPAIR-QUEUE`、`TRACKING.html`
- 5 份注册表人读版改由 `dist/governance/views/` 生成，仓库只留机器版；`build_automation_registry`、`build_ui_progress`、`build_visual_repair_queue`、`build_release_registry` 改为写 `dist`
- `docs/WORKFLOW_SET_A_1TO1.md` 移入 `design/p8/`，docs 只留 13 份活动文档
- 取消加权总分：`STATUS` 不再出现“全链路 91%”，改为 14/14 链路、16/16 页、96/96 状态、0 项真机分列
- 测试基线只允许出现在 `docs/STATUS.md`；`README`、`VALIDATION`、`RELEASE_CHECKLIST` 的命令改为 `<STATUS 基线数>`
- 根审计从 22 项扩到 23 项：新增“测试基线只在状态页出现”；`ROOT-007/011` 不再要求 INDEX 与进度文档复述计数
- 治理检查 `GOV-071` 改为校验单一治理文件内含差距与风险；`GOV-073` 只校验 STATUS
- `verify_canonical_truth` 移除已删文档依赖，README 的蓝图引用改为 `docs/BLUEPRINT.md`
- 结果：根审计 23/23 PASS、治理 43 PASS / 0 WARN / 0 FAIL、canonical truth 通过；产品结论未变，像素门仍 0/16

## 2026-12-03 (跨对话 AI 交接)

- 新增 `docs/HANDOFF.md`：接手顺序、用户约束、根修复过程、唯一结构、原型/素材/样式库存、最新数字快照、数据真假边界、技术债与下一顺序、禁止事项、L1 未决项
- `docs/INDEX.md`、`README.md`、`AGENTS.md` 增加交接入口；`docs/STATUS.md` 的最后更新标记同步
- 核对 canonical 原型、截图、契约、生产资产与样式均已进入 Git：`design/p8/set-a/` 156 个文件全部跟踪；`src/protolink/ui/assets/set-a/` 9 个文件全部跟踪；工作树干净

## 2026-12-03 (根完整性二次对抗审计)

- 新增 `scripts/audit_root_integrity.py`：22 项根检查，覆盖根目录白名单、活动文档索引、退役真值、任务/变更/组件/页面/令牌/治理计数、契约源提交与缺口、波形夹具边界、测试与门禁证据、AI 入口可发现性
- 新增 `tests/test_root_integrity.py`（2 项）与 CI 步骤；根审计报告写入 `dist/governance/root-audit.json`
- 新增 `scripts/refresh_governance.py`：统一重生成注册表、覆盖、自动化、UI 矩阵、视觉队列与发布登记；契约用 `--with-contracts` 显式重生成
- 修复活动文档旧事实：`AUDIT`、`CLEANUP-LEDGER`、`seal/LEDGER`、`RISK_REGISTER`、治理实施计划不再保留旧检查数、旧任务数、旧样式口径或旧工作树状态
- 统一组件分母：以 `registry/component-registry.json` 的 13 个注册公共组件为准，W2 为 13×6=78；不再使用无可追溯清单的 17 组件分母
- 16 份页面契约从当前 `src` 重生成，补登 TCP HTTP/HTTPS、MQTT TLS/认证、Modbus 0x03/0x04、自动化证据链、数据工具联动等已知缺口
- 波形审计改为明确的 deterministic fixture 表述，并在 `docs/simulation-ledger.md` 登记；不再暗示真实 inspector/真机数据
- 门禁报告改为读取当前聚合测试日志与 72 项令牌检查；全量测试基线更新为 **558 passed / 93 files，0 failed**
- 根审计 **22/22 PASS**，治理检查 **43 PASS / 0 WARN / 0 FAIL**；未改产品布局、功能结论或像素结果，像素门仍 0/16

## 2026-12-03 (P2b–P4：令牌单源、素材健康、自动化与发布证据)

- P2b 令牌单源：`tokens.json` 扩为 dark/light 各 38 键，覆盖 Qt Palette 36 字段；`design_tokens.py` 增加 `PALETTE_TOKEN_MAP`，删除未使用的旧 `PALETTE_MAP`；`theme_qt.py` 的 `DARK/LIGHT` 改由 `_palette_from_tokens()` 构建，删除第二套硬编码色板；新增 `scripts/verify_theme_tokens.py` 与 `tests/test_theme_token_single_source.py`
- 令牌校验：`verify_theme_tokens.py --check` 为 **72/72 palette checks PASS**；两份 QSS 与生成结果逐字符一致；`design/p8/verify/set-a-tokens.json` 重建
- P2c 素材健康：资产包截图计数 148→145，字体声明 `Cascadia Mono`→`Cascadia Code`；新增 `scripts/audit_assets.py` 与 `tests/test_asset_manifest_health.py`；结果 172 项、172 唯一哈希、0 重复、0 未引用、0 图标/字体缺口
- P3 自动化注册：新增 `registry/automation-registry.json` 与 `scripts/build_automation_registry.py`，登记 13 项（业务 6、治理 7）
- P3 UI 进度：新增 `registry/ui-progress-registry.json` 与 `scripts/build_ui_progress.py`，16 页 × 9 阶段矩阵；全阶段通过 0/16
- P3 视觉队列：新增 `scripts/build_visual_repair_queue.py`，16 页全 OPEN（P0 4 / P1 6 / P2 6），生成三面板差异图与 `docs/VISUAL-REPAIR-QUEUE.md`
- P4 发布登记：新增 `registry/release-registry.json` 与 `scripts/build_release_registry.py`，`REL-PL-0.2.5-DEV` 为 `NOT_READY`、0 产物、`UNSIGNED`、干净机 `UNVERIFIED`
- P4 安全与恢复：新增 `scripts/scan_secrets.py`（326 文件，0 高置信、0 待复核）与 `scripts/run_restore_drill.py`（30/30 文件，0 哈希不符）
- 治理检查新增 GOV-082、GOV-093–097；重建后 **43 PASS / 0 WARN / 0 FAIL**
- 文档与 CI：STATUS/PROGRESS/VALIDATION/RELEASE_CHECKLIST/README/TRACKING/LEDGER 同步为 **556 passed / 92 files，0 failed，872.7s**；CI 增加令牌、素材、密钥三步
- 提交 `4ac9b22`，已推送到 `origin/main`
- 未改页面布局、交互、颜色值；未生成签名、发布产物、真机或像素通过；像素门仍 0/16

## Unreleased - 2026-12-02 (最终收敛：治理基线唯一化与历史清理)

- 分支：只有 `main`，与 `origin/main` 同一提交；无额外分支需要合并
- 活动文档收敛：`docs/INDEX.md` 只保留 STATUS / PROGRESS / BLUEPRINT / LEDGER / VALIDATION / RELEASE / SMOKE / NATIVE / WORKFLOW / DEMO / GOVERNANCE / ASSET-LICENSE / AUDIT / CLEANUP-LEDGER / TRACKING 与产品架构文档
- 历史归档：`docs/audit/`、`docs/seal/` 旧快照、P3/P4 快照、旧 Set A 门禁报告、2.0 过渡文档、旧盘点快照统一移入 `dist/archive/convergence-2026-12-02/`
- 新增 `docs/AUDIT.md`：当前审计入口；旧 `PROJECT-AUDIT-2026-12-02.md` 转为只读归档
- 活动口径：`R1.0` 收口 / 治理 P0–P4 为执行线；`PL-014` 为交付工作包；`STATUS` 仍是唯一状态入口
- 清理 3 个无引用脚本：`extract_set_a_assets.py`、`render_set_a_component_gallery.py`、`verify_set_a_tokens.py`；`stress_serial_ui.py` 仍被测试引用，保留
- 验证：治理检查 **37 PASS / 0 WARN / 0 FAIL**；全量自检 **546 passed / 89 files**（570.35s）；真值检查通过
- 未完成：P2b 样式变量单源、P2c 素材重复/字体图标、P3 视觉回归、P4 发布与签名；本批次不把 P2a 写成治理全部完成

## Unreleased - 2026-12-02 (治理 P0：项目身份与注册表)

- 新增 `governance/00-START-HERE.md`：标准 21 章 → 现有文档/注册表映射；不复制 21 份文档
- 新增 `registry/`：项目 `PRJ-PROTOLINK-001`、16 模块、16 页面、16 数据契约、13 组件、1 个单 Agent
- 新增 `manifests/`：172 项素材（145 张截图）全部 SHA256；16/16 页面设计与代码映射
- 新增 `scripts/build_governance_registry.py` 与 `scripts/governance_check.py`；检查结果 32 PASS / 1 WARN / 0 FAIL（WARN：素材许可未登记）
- CI 增加治理完整性检查步骤
- 未改业务代码、UI、原型或颜色；未删除/重命名现有文件；未伪造素材许可、真机、签名或像素通过

## Unreleased - 2026-12-02 (治理 P1：契约版本、任务与变更注册)

- 16 份页面契约增加 `contract_id` / `version` / `producer` / `consumer` / `compatibility`；保留 `contract_version: 1` 兼容现有读取
- `design/p8/contracts/build_contracts.py` 与 `_TEMPLATE.yaml` 同步；新增 `scripts/migrate_contract_metadata.py`（幂等迁移）
- 新增 `registry/task-registry.json`：6 项真实批次（3 完成、3 待开始）；新增 `registry/change-registry.json`：1 项契约元数据变更
- `governance_check.py` 增加契约元数据、任务注册、变更注册检查；结果 32 PASS / 1 WARN / 0 FAIL
- 未改页面布局、样式、交互；契约元数据变更已登记为 `CHG-2026-12-02-001`

## Unreleased - 2026-12-02 (治理 P2a：严格覆盖与素材许可)

- 新增 `design/p8/prototype-coverage.json`：15 个产品页 × 20 项的唯一分母；`event_waveform` 作为提案页单独审计
- 新增 `scripts/prototype_coverage.py`：从 `shots/manifest.json` 重算覆盖，输出 `dist/governance/prototype-coverage.json`
- 重算结果：产品页 **60/300 = 20.0%**；`event_waveform` **7/20 = 35.0%**；旧“2–3%”作废
- `design/p8/set-a/build_manifest.py` 修正状态截图分类：`event_waveform-empty/error/fault` 等从 `component` 改为 `state`，并解析页面/主题/视口
- 172 项素材按 `pyproject.toml` 的 `Proprietary` 登记为项目自有；新增 `docs/ASSET-LICENSE-POLICY.md`；0 项 `UNSPECIFIED`，第三方 0
- `registry/task-registry.json` 增至 7 项（4 完成、3 待开始）；`registry/change-registry.json` 增至 2 项（新增 `CHG-2026-12-02-002`，不改 UI）
- `governance_check.py` 增加 GOV-034/035/073/091/092；结果 **37 PASS / 0 WARN / 0 FAIL**
- 新增 `tests/test_governance_prototype_coverage.py`（4 项通过）；官方逐文件入口 **546 passed / 89 files**（644.25s）；单次 `pytest -q` **546 passed, 1 skipped, 0 failed**（199.85s）
- 未改业务代码、UI、布局、样式、交互或颜色

## Unreleased - 2026-12-01 (P8 状态与布局收口轮)

- 页级状态从 54/96 补齐到 **96/96（100%）**：`PAGE_STATES` 增加 loading/error，新增 `PageStateOverlay`，`DataTools`/`NetworkTools`/`SerialStudio` 接入真实页级状态面
- 新增 96 页级状态矩阵（16 页 × 6 状态），实跑 `96 renders, 0 failures`；状态契约生成器识别 `state_overlay`
- 新增同状态像素基线：生产 96 张 vs 原型 96 张，mean SSIM 0.22989、MAE 11.418；正常态 96 对比 mean SSIM 0.19502、MAE 13.065
- 壳层几何门 **96/96 PASS**：1440 `[192,38,300,32,(906,300)]`、1280 `[192,38,278,32,(768,278)]`、1180 `[192,38,278,32,(668,278)]`
- 布局对齐：标题栏 44→38、紧凑 Dock 34→32、16 页 P7 页面统一紧凑 Dock、页面/面板边距归零以匹配原型主列 906px
- 全量回归基线 **542 passed, 1 skipped, 0 failed**
- 三维真值：原型 100%/10.0；全链路 **91%/9.1**；1:1 生产还原 **61%/6.1**（当时口径；当前值见 `docs/STATUS.md`；像素门仍 0/16）

## Unreleased - 2026-12-01 (P8 真值统计轮)

- 16/16 生产页注册，48/48 页内 Tab；事件波形数据层/Qt 页/6 状态接入
- 生产矩阵 96 组（16 页×暗/亮×1440/1280/1180）0 失败、0 页面级横向溢出；波形 36 组 PASS
- 页级状态契约实测修正为 54/96（56.3%）：1 页 6/6、12 页 4/6、3 页 0/6
- 全量回归基线提升到 `541 passed, 1 skipped, 0 failed`
- 三维真值：原型 100%/10.0；全链路 84%/8.4；1:1 生产还原 53%/5.3
- `docs/STATUS.md` / `docs/BLUEPRINT.md` / `docs/seal/LEDGER.md` 收口；`verify_canonical_truth.py` 改为校验当前 STATUS

## Unreleased - 2026-11-30 (v9 封板轮)

- v9 串口生产改造 18/18、P7 全 14 页统一改造 19/19，全产品 15/15 页面覆盖（详见 `docs/STATUS.md`）
- 全量回归基线提升到 `464 passed`（`docs/STATUS.md` 为唯一真值）
- 仓库卫生：去除重复 v6 HTML（与 v5 同哈希）、调试脚本归档到 `design/archive/`、prompt 归入 `docs/prompts/`、旧世代截图 `.gitignore`
- 建立单一真值入口 `docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md`
- 打封板 tag `v9-sealed-a`

## Unreleased - 2026-04-16

- raised full pytest baseline to `356 passed`
- formalized explicit Class A extension runtime loading via `--load-enabled-extensions`
- tightened plugin manifest entrypoint validation to require `module:function` format
- added runtime-loading coverage for lazy sibling imports, duplicate module-name isolation, and high-risk plugin non-auto-load behavior
- wired controlled Class A runtime loading into release-preflight and failure evidence recording
- made headless summary expose runtime gate counts without implicitly executing plugin code
- cleared formal GUI audit warnings for the dashboard and packet-console delivery layout at target resolutions
- added 2.0 project-flow / feature / issue / dependency / handoff documentation baseline
- removed obsolete temp probe directories and stale dist artifacts

## 0.2.5 - 2026-04-15

- raised full pytest baseline to `332 passed`
- reworked main window, packet console, complex protocol panels, and transport panels into tabbed/scrollable layouts
- reduced default packet-console dock footprint and restored primary working-area height
- added retry-tolerant authoritative full-suite execution for transient Windows UI test crashes
- tightened hero, quick-navigation sidebar, and small-window context auto-collapse for better first-screen focus
- made packet-console filters collapsed by default to reduce visual noise during normal operation
- added `scripts/build_release_deliverables.py` to materialize deliverable archives into `dist/deliverables`
- continued product-facing copy cleanup across dashboard, owner surfaces, Modbus pages, and transport drafts
- added `scripts/audit_gui_layout.py` for formal offscreen GUI layout and screenshot auditing
- added `scripts/run_full_test_suite.py` as the authoritative full-suite validation entry
- moved CI full-suite truth to `run_full_test_suite.py`
- added `scripts/verify_native_installer_lane.py` for end-to-end native installer lane validation
- kept native installer lane in probe mode by default, with `--require-toolchain` / `--require-signed` for hard gates
- added `scripts/run_soak_validation.py` for repeated headless/smoke/preflight soak cycles
- added `--require-all-ready` strict gating plus per-cycle readiness/timing evidence to soak validation
- extended regression coverage for validation scripts
- added native installer MSI build CLI
- added native installer signature verification CLI
- advanced `PL-014` from scaffold/toolchain stage into MSI build/signature verification stage

## 0.2.3 - 2026-04-15

- raised full pytest baseline to `288 passed`
- added native installer toolchain verification CLI
- added WiX/MSI scaffold generation and verification CLI
- advanced `PL-014` from route planning into executable scaffold/toolchain stage

## 0.2.2 - 2026-04-14

- added formal native installer and signing route plan
- added formal extension contract and plugin boundary specification
- kept `PL-014` active with documented target shape, cutover conditions, verification strategy, and rollback boundary

## 0.2.1 - 2026-04-14

- raised full pytest baseline to `280 passed`
- hardened `verify_dist_install.py` for multi-version dist artifact selection
- added release-preflight blocking for recorded service shutdown failures
- added shutdown failure evidence regression coverage for session services

## 0.2.0 - 2026-04-14

- stabilized full pytest baseline at `274 passed`
- completed release-staging and fresh-install validation closure
- formalized README, handoff, risk register, validation, and task documents
- aligned UI/test contracts and hardened port-conflict regression cases
- reduced packaged delivery noise by filtering selected test/dev payloads

