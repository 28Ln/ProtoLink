# ProtoLink 治理实施方案（Phase 2）

> 依据：《AI 多项目统一工程治理标准 V1.0》
> 日期：2026-12-02
> 原则：先审计、再差距、再改造；不破坏现有业务；不新建第二套应用；已有等效物优先映射整合。

## 1. 实施策略

- **增量治理层，先收敛入口。** `registry/`、`manifests/`、`governance/` 是机器可读层；`docs/` 只保留 `docs/INDEX.md` 列出的活动文档，历史审计、阶段快照、2.0 过渡文档归档。`design/`、`src/` 不因治理收敛而改结构。
- **生成而非手填。** 注册表从 `catalog.py`、`pages.json`、`contracts/*.yaml`、`shots/manifest.json` 生成；手改 JSON 一律视为漂移。
- **先 P0 身份与唯一性，再 P1 契约与任务，再 P2 设计/素材/映射，最后 P3/P4 自动化与发布。**
- **未知就登记未知。** `UNSPECIFIED`、`UNVERIFIED`、`REVIEW` 是合法状态；不编造许可、真机、签名、像素通过。
- **每批一个主题。** 治理层不跟 UI 改动、归档、大截图混提。

## 2. 阶段与状态

| 阶段 | 内容 | 状态 | 产物 |
|---|---|---|---|
| Phase 0 | 全面审计，不改文件 | 已完成 | `docs/AUDIT.md` |
| Phase 1 | 差距分析 | 已完成 | `docs/GOVERNANCE-GAP-ANALYSIS.md` |
| Phase 2 | 方案与注册表设计 | 已完成（P0 范围） | 本文件 + `governance/00-START-HERE.md` |
| Phase 3-P0 | 项目身份、模块/页面/契约/组件/素材 ID、唯一性 | 已完成 | `registry/*.json`、`manifests/*.json` |
| Phase 3-P1 | 契约版本、任务注册、设计变更注册 | 已完成 | `registry/task-registry.json`、`registry/change-registry.json`、契约字段 |
| Phase 3-P2 | token 单源、素材许可、严格覆盖、组件级映射 | 进行中（P2a 完成，P2b 未开始） | 覆盖报告、`asset-manifest` 许可字段、`docs/ASSET-LICENSE-POLICY.md` |
| Phase 3-P3 | 自动化注册、UI 进度看板、视觉回归 | 未开始 | `registry/automation-registry.json`、`registry/ui-progress.json` |
| Phase 3-P4 | 发布记录、备份恢复、安全与标准升级 | 未开始 | `registry/release-registry.json`、恢复演练记录 |
| Phase 4 | 自动化验证接入 CI | 已接入（覆盖审计 + 治理检查） | `scripts/prototype_coverage.py`、`scripts/governance_check.py` 已在 CI 步骤中执行 |
| Phase 5 | 交付报告 | 未开始 | 最终治理交付包 |

## 3. P0 已落地清单

| 产物 | 作用 | 验证 |
|---|---|---|
| `registry/project-manifest.json` | 项目唯一身份、入口、依赖、接口、治理版本 | `governance_check.py` GOV-001/002/003 |
| `registry/module-registry.json` | 16 模块 ID、key、名称、阶段、验收、页面/面板 | GOV-010/011 |
| `registry/agent-registry.json` | 单 Agent 身份、职责、权限、输入/输出 schema | GOV-060 |
| `registry/component-registry.json` | 13 个公共组件 ID、代码位置、状态 | GOV-040/041 |
| `registry/ui-registry.json` | 16 页面 ID、路由、版本、状态、8 张截图/页、契约、token 版本 | GOV-020–025 |
| `manifests/asset-manifest.json` | 172 项素材 ID、哈希、尺寸、引用页、许可状态 | GOV-030–034 |
| `manifests/design-to-code-map.json` | 16/16 页面 → 面板/契约/截图/测试映射 | GOV-050–052 |
| `scripts/build_governance_registry.py` | 从源文件重建注册表 | 可重复执行 |
| `scripts/governance_check.py` | 真实 CLI 检查器，输出 PASS/WARN/FAIL 与证据 | `dist/governance/governance-report.json` |
| `governance/00-START-HERE.md` | 标准 21 章 → 现有文档映射 | GOV-070/071/072 |

## 4. P1 已落地（2026-12-02）

### 4.1 契约版本化（已完成）

- 16 份 `design/p8/contracts/*.yaml` 已增加：
  - `contract_id: DC-PL-xxx`
  - `version: 1.0.0`
  - `producer: design/p8/set-a`
  - `consumer: src/protolink/ui/<panel>.py`
  - `compatibility: backward-compatible`
- 保留 `page:` 与 `contract_version: 1`，现有解析逻辑不变。
- 退出标准已满足：16/16 契约通过 YAML 解析；注册表 `data_contract_id` 与 YAML 内 `contract_id` 一致；检查项 GOV-027/028 通过。

### 4.2 任务注册（已完成）

- 已登记 7 项真实批次：`TASK-2026-12-02-001`–`007`；4 项完成、3 项待开始，不补历史假号。
- 字段：task_id、project_id、title、owner_agent、status、scope、inputs、outputs、evidence、depends_on、updated_at。
- 状态只允许 PENDING/ASSIGNED/RUNNING/REVIEW/COMPLETED/FAILED/BLOCKED/CANCELLED。
- 退出标准已满足：检查项 GOV-061 校验编号唯一、负责人存在、状态合法、依赖不悬空。

### 4.3 设计变更注册（已完成结构，已有 2 条真实记录）

- 已建 `registry/change-registry.json`，字段：change_id、change_type、ui_page_id、affected_pages、old/new version、changed_components/assets/tokens、description、impact_scope、required_actions、sync_status。
- `CHG-2026-12-02-001` 登记“16 份契约增加元数据”，不冒充 UI 设计变更。
- `CHG-2026-12-02-002` 登记“严格覆盖重算 + 截图分类修正 + 素材许可登记”，影响范围是计量与素材元数据，不改 UI。
- 同步状态：NOT_SYNCED / SYNC_REQUIRED / IN_PROGRESS / IMPLEMENTED / VERIFIED / ACCEPTED / NOT_APPLICABLE。
- 退出标准已满足：检查项 GOV-062 校验编号唯一、页面引用合法、同步状态合法。

## 5. P2 实施细节

### 5.1 token 单源

- 现状：`tokens.json`、`set-a.css`、`index.html` 内联 CSS、`theme_qt.py` 四处颜色；运行时 70 hex / 64 唯一，12 个受 token 约束。
- 方案 A（推荐）：`theme_qt.py` 从 `tokens.json` 生成 `theme_{dark,light}.qss`，保留现有 Palette 作为 fallback；先做 12 个已映射字段，再扩。
- 方案 B：明确声明“设计 token”和“运行时色板”两套，建立双向映射校验；在完成前不允许说“改 tokens 就改应用”。
- 退出标准：`governance_check.py` 能检查 token 哈希与 QSS 生成来源；任一方案必须有测试。

### 5.2 严格原型覆盖（P2a 已完成）

- 以 `shots/manifest.json` 为唯一截图索引，按 `design/p8/PROTOTYPE-COVERAGE-SPEC.md` 的 20 项维度重算 15 个产品页。
- `event_waveform` 单独标“提案”，不混入 15 页产品分母。
- 2026-12-02 结果：产品页 **60/300 = 20.0%**；`event_waveform` **7/20 = 35.0%**。
- 机器可读分母：`design/p8/prototype-coverage.json`；计数入口：`scripts/prototype_coverage.py`；报告：`dist/governance/prototype-coverage.json`。
- 退出标准已满足：报告可复算，旧“2–3%”已作废。

### 5.3 素材治理（P2a 完成许可，重复/未使用未做）

- 补 `license`：项目自有、第三方、未知三档；未知必须标 `UNSPECIFIED`。
- 当前：172 项全部按 `pyproject.toml` 的 `Proprietary` 登记为项目自有；0 项 `UNSPECIFIED`；第三方 0。
- 政策：`docs/ASSET-LICENSE-POLICY.md`；检查项 GOV-034/035。
- 仍未做：按 SHA256 的重复检测、未使用素材清单、字体/图标缺口报告。
- 退出标准：许可 0 项 `UNSPECIFIED` 已满足；重复/未使用清单仍待补。

## 6. P3 实施细节

### 6.1 视觉回归

- 先统一 fixture：生产与原型必须同数据、同主题、同尺寸才可比；当前 Dashboard SSIM 0.17 / MAE 13.96，全局 0.21 / 11.9。
- 建差异图与修复任务：每页输出 `dist/verify/pixel/<page>/diff.png` 与 `fix-task` 链接。
- 退出标准：像素门至少从 0/16 提升到有页通过；未通过页有明确差异原因。

### 6.2 自动化注册

- 给 `scripts/run_full_test_suite.py`、`scripts/audit_gui_layout.py`、`scripts/report_set_a_gates.py`、`scripts/governance_check.py` 建 `AUTO-*` 记录。
- 2026-12-02 收敛已归档 3 个无引用脚本（`extract_set_a_assets.py`、`render_set_a_component_gallery.py`、`verify_set_a_tokens.py`）；`stress_serial_ui.py` 仍由测试引用，保留。
- 退出标准：每个 automation 有 owner、trigger、timeout、retry、日志位置。

### 6.3 UI 进度看板

- 每页 9 阶段：原型设计、设计评审、素材准备、前端开发、交互开发、响应式开发、视觉验收、功能验收、最终发布。
- 状态只允许 `NOT_STARTED / IN_PROGRESS / BLOCKED / DONE / N/A`；禁止手填百分比。
- 退出标准：16 页 × 9 阶段矩阵可从注册表生成，和 STATUS 不冲突。

## 7. P4 实施细节

- **发布**：WiX + 证书 + 签名 MSI；无证书就出书面豁免，不把内部 RC 说成公开可交。
- **发布记录**：`REL-*` 绑定 `code_commit`、`design_version`、`prototype_versions`、`asset_manifest_version`、`component_registry_version`、`data_contract_version`、`test_results`。
- **备份恢复**：从 `dist/archive/convergence-2026-12-02/` 恢复一份文档/注册表，校验哈希；记录步骤与结果。
- **安全**：`git ls-files` 扫 `.env`/密钥/证书；日志脱敏检查；不在报告里写任何密钥。
- **标准升级**：`governance_version` 变更时，列出受影响模块/Agent/原型/素材，生成升级任务与兼容性检查。

## 8. 风险与控制

| 风险 | 控制 |
|---|---|
| 新增注册表变成“第三套真值” | 注册表由源文件生成；`governance_check.py` 校验；STATUS 仍是状态唯一入口 |
| 手工改 JSON 让检查变绿 | 只允许改生成器/源文件；检查报告留证据 |
| 治理层拖慢交付 | P0/P1 已完成；P2 按批次做，不阻塞 R1.0 收口 |
| 伪造素材许可/视觉通过 | 未知标 `UNSPECIFIED`/`FAIL`；检查器 WARN/FAIL 不隐藏 |
| 目录扩散 | 只增加 `registry/`、`manifests/`、`governance/` 三个治理层；不复制 21 份文档 |

## 9. 本轮退出标准

- `scripts/governance_check.py` 0 FAIL；当前 37 PASS / 0 WARN（许可 WARN 已按项目自有 Proprietary 关闭）。
- 16/16 页面、16 个模块、16/16 契约、172/172 素材可追溯。
- 16/16 契约的编号/版本/生产方/使用方/兼容性与注册表一致。
- 严格覆盖可复算：产品页 60/300，`event_waveform` 7/20；L3/L4 仍为 0，不冒充完成。
- 任务 7 项（4 完成、3 待开始）、设计变更 2 项，通过编号/负责人/状态/依赖检查。
- `docs/INDEX.md` 能进入治理入口。
- 不修改业务代码、不删除现有文件、不伪造任何状态。
- 主线口径：`PL-014` 作为交付工作包，`R1.0` 作为执行线；1:1 对外数字是否继续按 25% 待拍板。

## 10. 2026-12-02 最终收敛记录

- 分支：只有 `main`，与 `origin/main` 同一提交；无额外分支需要合并。
- 活动文档：`docs/INDEX.md` 只保留 STATUS / PROGRESS / BLUEPRINT / LEDGER / VALIDATION / RELEASE / SMOKE / NATIVE / WORKFLOW / DEMO / GOVERNANCE / ASSET-LICENSE / AUDIT / CLEANUP-LEDGER / TRACKING 与产品架构文档。
- 历史归档：`docs/audit/`、`docs/seal/` 旧快照、P3/P4 快照、旧 Set A 门禁报告、2.0 过渡文档统一移入 `dist/archive/convergence-2026-12-02/`。
- 未完成：P2b 样式变量单源、P2c 素材重复/字体图标、P3 视觉回归、P4 发布与签名；本文件不把 P2a 写成治理全部完成。
- 退出标准：治理检查 37 PASS / 0 WARN / 0 FAIL；全量自检 546 passed；活动文档无历史入口；提交后推送 `main`。
