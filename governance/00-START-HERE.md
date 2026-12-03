# ProtoLink 治理入口（00-START-HERE）

> 本文件不是第二套项目说明，而是《AI 多项目统一工程治理标准 V1.0》与本仓库现有权威文档的**映射表**。
> 标准建议的 21 份文档不机械复制；已有等效文件优先复用，缺口在 `docs/GOVERNANCE-GAP-ANALYSIS.md` 里列明。
> 2026-12-03 P2b–P4 后：本文件 + `docs/STATUS.md` + `registry/*.json` + `manifests/*.json` 是唯一活动治理入口；历史审计、阶段快照、2.0 过渡文档已归档，不再作为真值。

## 1. 唯一真值顺序

| 问题 | 唯一入口 |
|---|---|
| 当前活动文档集合 | `docs/INDEX.md` |
| 项目现在能不能交货、卡在哪 | `docs/STATUS.md` |
| 蓝图、阶段门槛、封板条件 | `docs/BLUEPRINT.md` |
| 16 模块台账与证据索引 | `docs/seal/LEDGER.md` |
| 方向百分比与模块进度 | `docs/PROGRESS.md` |
| 项目身份、模块、页面、组件、素材、代码映射 | `registry/*.json`、`manifests/*.json` |
| 严格原型覆盖 | `design/p8/prototype-coverage.json` + `dist/governance/prototype-coverage.json` |
| 素材许可 | `docs/ASSET-LICENSE-POLICY.md` |
| 变更过程与技术细节 | `CHANGELOG.md` |
| 模拟项与真机分列 | `docs/simulation-ledger.md` |
| 门禁原始证据 | `dist/verify/`、`dist/gui-audit/`、`dist/governance/` |

冲突处理：`docs/STATUS.md` 是状态唯一入口；注册表只登记**可验证事实**，不另造进度口径。注册表与 STATUS 冲突时，先修注册表生成器或 STATUS，禁止两套并存。

## 2. 标准章节映射

| 标准建议文档 | ProtoLink 现有权威文件 | 状态 |
|---|---|---|
| 00-START-HERE | `governance/00-START-HERE.md`（本文件） | PASS |
| 01-PROJECT-BLUEPRINT | `docs/BLUEPRINT.md` | PASS |
| 02-AGENTS | `AGENTS.md` + `registry/agent-registry.json` | PARTIAL：单 Agent，未注册子 Agent 调用协议 |
| 03-PROJECT-AUDIT | `docs/AUDIT.md` | PASS |
| 04-WORKSPACE | `README.md` + `docs/VALIDATION.md` | PASS |
| 05-TASK-COORDINATION | `AGENTS.md` §0–§1 + `docs/STATUS.md` + `registry/task-registry.json` | PASS：11 项真实批次（8 完成、3 进行中）；跨 Agent 执行 N/A |
| 06-DATA-CONTRACT | `design/p8/contracts/*.yaml`（16 份） + `docs/EXTENSION_CONTRACT.md` | PARTIAL：16 份已有编号/版本/生产方/使用方/兼容性；输入输出 schema 未进 YAML |
| 07-VERSION | `CHANGELOG.md` + `docs/RELEASE_CHECKLIST.md` + `registry/release-registry.json` | PASS（结构）：发布候选已登记；当前 `NOT_READY`，签名/干净机证据未完成 |
| 08-AUTOMATION | `registry/automation-registry.json` + `scripts/run_full_test_suite.py` + `scripts/governance_check.py` | PASS（结构）：13 项业务/治理入口已登记；6 项业务自动化仍为 PARTIAL |
| 09-BACKUP | `docs/CLEANUP-LEDGER.md` + `dist/archive/convergence-2026-12-02/` + `dist/governance/restore-drill.json` | PASS：归档 30/30 文件恢复哈希一致 |
| 10-ACCEPTANCE | `AGENTS.md` §4 + `docs/VALIDATION.md` | PARTIAL：六条验收 0/6 可交 |
| 11-ONBOARDING | `AGENTS.md` + 本文件 | PASS |
| 12-PROJECT-REGISTRY | `registry/project-manifest.json` | PASS（本地）；全局注册中心 N/A |
| 13-DESIGN-SYSTEM | `design/p8/SET-A-SPEC.md` + `src/protolink/ui/assets/set-a/tokens.json` + `registry/component-registry.json` | PASS：Palette 36 字段全部来自 tokens，QSS 与生成结果一致 |
| 14-PROTOTYPE | `design/p8/set-a/index.html` + `registry/ui-registry.json`（标准名 `prototype-manifest.json`） | PASS（结构）；严格 20 项 60/300，`event_waveform` 7/20 |
| 15-ASSET-MANIFEST | `manifests/asset-manifest.json` + `docs/ASSET-LICENSE-POLICY.md` + `dist/governance/asset-health.json` | PASS：172 项、0 重复、0 未引用、0 字体/图标缺口；截图 145 一致 |
| 16-DESIGN-TO-CODE | `manifests/design-to-code-map.json` | PASS（页面级）；组件级映射待补 |
| 17-RESPONSIVE | `design/p8/ALIGNMENT-PROTOCOL.md` | PARTIAL：4 视口/96 状态有证据，生产未逐页复验 |
| 18-VISUAL-REGRESSION | `docs/STATUS.md` + `docs/VALIDATION.md` + `docs/TRACKING.html` + `dist/verify/pixel/` | PARTIAL：像素门 0/16；旧门禁报告已归档 |
| 19-UI-PROGRESS | `registry/ui-progress-registry.json` + `docs/UI-PROGRESS-MATRIX.md` + `docs/TRACKING.html` | PASS（结构）：16×9 矩阵已建；全阶段通过 0/16，不冒充验收 |
| 20-DESIGN-CHANGELOG | `registry/change-registry.json` + `CHANGELOG.md` + git tags | PASS（结构）：已有 3 条；布局/交互不变，不冒充 UI 设计变更 |
| 21-PROJECT-SPECIFIC | `docs/PROJECT_BRIEF.md` + `docs/ARCHITECTURE.md` | PASS |

## 3. 注册表怎么来、怎么验

注册表（项目、模块、页面、组件、Agent、素材、映射）只允许生成器写；任务与变更台账人工登记，但必须通过检查器校验。手改生成物一律视为漂移。

```powershell
# 从 catalog.py / pages.json / contracts / shots 重建注册表
.\.venv\Scripts\python.exe scripts\build_governance_registry.py

# 重算严格 20 项覆盖
.\.venv\Scripts\python.exe scripts\prototype_coverage.py

# 校验身份、唯一性、路径、哈希、覆盖与文档计数
.\.venv\Scripts\python.exe scripts\governance_check.py

# 根完整性审计（根目录/活动文档/契约来源/模拟边界）
.\.venv\Scripts\python.exe scripts\audit_root_integrity.py

# 派生注册表统一刷新
.\.venv\Scripts\python.exe scripts\refresh_governance.py
```

检查报告写入 `dist/governance/governance-report.json`，状态只允许 `PASS / WARN / FAIL`。任何 FAIL 都必须先修生成器或源文件，再重跑；不允许直接改 JSON 让它变绿。

新增生成器与证据入口：

```powershell
# 自动化注册表（业务自动化 + 治理门禁）
.\.venv\Scripts\python.exe scripts\build_automation_registry.py

# 16 页 × W0–W8 进度矩阵
.\.venv\Scripts\python.exe scripts\build_ui_progress.py

# 素材重复/未引用/字体/图标审计
.\.venv\Scripts\python.exe scripts\audit_assets.py

# 发布登记（没有签名/产物时只写 NOT_READY）
.\.venv\Scripts\python.exe scripts\build_release_registry.py

# 密钥扫描 + 归档恢复演练
.\.venv\Scripts\python.exe scripts\scan_secrets.py
.\.venv\Scripts\python.exe scripts\run_restore_drill.py
```

## 4. 当前登记事实

- 项目：`PRJ-PROTOLINK-001` / `protolink` / `0.2.5` / `governance_version=1.0.0`
- 当前执行线：`R1.0` 收口 / 治理 P0–P4；`PL-014` 原生安装器与签名是交付工作包，不单独计进度
- 模块：16 个（`MOD-PL-001`–`MOD-PL-016`）
- 页面：16 个（`UI-PL-001`–`UI-PL-016`），48 Tab
- 数据契约：16 份（`DC-PL-001`–`DC-PL-016`）
- 组件：13 个（`CMP-PL-001`–`CMP-PL-013`）
- Agent：1 个（`AGT-PL-001`），单 Agent 模式
- 任务：11 项（`TASK-2026-12-02-001`–`007` + `TASK-2026-12-03-001`–`004`；8 完成、3 进行中）
- 设计变更：3 项（`CHG-2026-12-02-001` 契约元数据；`CHG-2026-12-02-002` 覆盖/素材元数据；`CHG-2026-12-03-001` 令牌单源；布局/交互不变）
- 素材：172 项（145 张截图 + 16 契约 + 11 项设计/生产资产）；许可全部 `Proprietary`，第三方 0；重复 0、未引用 0、字体/图标缺口 0
- 自动化：13 项（业务 6、治理 7）；业务 6 项仍为 PARTIAL
- UI 进度矩阵：16 页 × 9 阶段；全阶段通过 0/16
- 发布登记：1 条 `REL-PL-0.2.5-DEV`，状态 `NOT_READY`，签名 `UNSIGNED`，无产物
- 设计与代码映射：16/16 页面
- 严格覆盖：15 个产品页 **60/300**；`event_waveform` **7/20**；L3/L4 为 0
- 视觉状态：16/16 页面 `FAIL`（像素门 0/16，与 `docs/STATUS.md` 一致）
- 历史归档：`dist/archive/convergence-2026-12-02/`；活动文档只认 `docs/INDEX.md`

## 5. 明确不做

- 不新建第二套全局注册中心；当前只有项目本地注册表，全局注册接口留空。
- 不再保留第二套活动文档入口；`docs/INDEX.md` 之外的历史审计、阶段快照、2.0 过渡文档只读归档，不回迁工作树。
- 不伪造素材许可、真机、签名或视觉验收；未知字段写 `UNSPECIFIED` / `UNVERIFIED`。
- 不把 `R1.0-EXECUTION-PLAN.md` 当已批准任务书；它仍是待批准草案。
