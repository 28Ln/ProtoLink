# ProtoLink 治理入口（00-START-HERE）

> **单一治理文件。** 本章程 = 标准 21 章映射 + 实施阶段 + 差距判定 + 风险 + 仓库卫生规则 + 根审计快照。
> 版本：`2.0`　维护责任：MainAgent（治理层）　最后更新：2026-12-03
> 唯一状态入口：`docs/STATUS.md`。本文件**不复述**测试数、像素数、完成率等易变数字，只给口径与判定。

## 1. 唯一真值顺序

| 问题 | 唯一入口 |
|---|---|
| 当前活动文档集合 | `docs/INDEX.md` |
| 能不能交货、卡在哪 | `docs/STATUS.md` |
| 蓝图、阶段门槛、封板条件、架构 | `docs/BLUEPRINT.md` |
| 16 模块台账、证据索引、模块进度 | `docs/seal/LEDGER.md` |
| 治理映射、差距、风险、卫生规则 | 本文件 |
| 项目/模块/页面/组件/素材/任务/变更/发布身份 | `registry/*.json`、`manifests/*.json` |
| 严格原型覆盖分母 | `design/p8/prototype-coverage.json` |
| 素材许可 | `docs/ASSET-LICENSE-POLICY.md` |
| 模拟项与真机分列 | `docs/simulation-ledger.md` |
| 门禁原始证据 | `dist/verify/`、`dist/gui-audit/`、`dist/governance/` |
| 变更过程 | `CHANGELOG.md`（历史，不是当前真值） |

冲突处理：状态数字以 `docs/STATUS.md` 为准；注册表与文档冲突时，先修生成器或源文件，禁止两套并存。

## 2. 标准 21 章映射

> 依据《AI 多项目统一工程治理标准 V1.0》。第二十章允许“优先复用现有目录、通过注册表建立映射”，因此不为对齐编号复制文档。

| 章 | 主题 | 落点 | 判定 |
|---|---|---|---|
| 00 | 起步入口 | 本文件 | PASS |
| 01 | 项目蓝图 | `docs/BLUEPRINT.md` | PASS |
| 02 | Agent 治理 | `registry/agent-registry.json` + `AGENTS.md` | PARTIAL：单 Agent，跨 Agent 调用协议未启用 |
| 03 | 项目审计 | 本文件 §7 + `dist/governance/root-audit.json` | PASS（快照，不另立文档） |
| 04 | 工作区 | `README.md` + `docs/VALIDATION.md` | PASS |
| 05 | 任务协调 | `registry/task-registry.json` + `AGENTS.md` §0 | PASS：11 项任务，状态与注册表一致 |
| 06 | 数据契约 | `design/p8/contracts/*.yaml`（16 份）+ `docs/EXTENSION_CONTRACT.md` | PARTIAL：输入输出格式与校验规则未进契约 |
| 07 | 版本治理 | `CHANGELOG.md` + `registry/release-registry.json` + `docs/RELEASE_CHECKLIST.md` | PASS（结构）/ PARTIAL（发布） |
| 08 | 自动化 | `registry/automation-registry.json`（13 项） | PASS（结构）；业务自动化 6 项仍为 PARTIAL |
| 09 | 备份清理 | 本文件 §6 + `dist/archive/` + `dist/governance/restore-drill.json` | PASS：恢复演练哈希一致 |
| 10 | 验收标准 | `AGENTS.md` §4 + `docs/VALIDATION.md` | PARTIAL：六条对外验收未过 |
| 11 | 接手引导 | `AGENTS.md` + `docs/HANDOFF.md` | PASS |
| 12 | 项目注册 | `registry/project-manifest.json` | PASS（本地层）；全局注册中心 N/A |
| 13 | 设计系统 | `design/p8/SET-A-SPEC.md` + `src/protolink/ui/assets/set-a/tokens.json` + `registry/component-registry.json` | PASS：Palette 字段全部来自 token 单源 |
| 14 | 正式原型 | `design/p8/set-a/index.html` + `registry/ui-registry.json` | PASS（结构）/ PARTIAL（严格覆盖） |
| 15 | 素材清单 | `manifests/asset-manifest.json` + `docs/ASSET-LICENSE-POLICY.md` | PASS：无重复、无未引用、无字体/图标缺口 |
| 16 | 设计到代码 | `manifests/design-to-code-map.json` | PASS（页面级）；组件级待补 |
| 17 | 响应式与交互 | `design/p8/ALIGNMENT-PROTOCOL.md` | PARTIAL：四视口与状态有证据，像素未过 |
| 18 | 视觉回归 | `docs/STATUS.md` + `docs/VALIDATION.md` + `dist/verify/pixel/` | FAIL：逐页比对未通过 |
| 19 | UI 进度 | `registry/ui-progress-registry.json` | PASS（结构）：16×9 矩阵已建，全阶段通过为 0 |
| 20 | 设计变更 | `registry/change-registry.json`（3 项变更）+ `CHANGELOG.md` | PASS（结构） |
| 21 | 项目专属 | `docs/BLUEPRINT.md` §1 + 本文件 | PASS |

## 3. 治理阶段与产物

| 阶段 | 内容 | 状态 | 产物 |
|---|---|---|---|
| Phase 0 | 全面审计 | 已完成 | 本文件 §7 |
| Phase 1 | 差距分析 | 已完成 | 本文件 §4 |
| Phase 2 | 方案与注册表设计 | 已完成 | 本文件 + `registry/*.json` |
| Phase 3-P0 | 身份、命名、唯一性 | 已完成 | 注册表与清单 |
| Phase 3-P1 | 契约版本、任务、变更注册 | 已完成 | `registry/task-registry.json`、`registry/change-registry.json` |
| Phase 3-P2 | 设计系统、原型、素材、代码映射 | 已完成（结构） | `tokens.json` 单源、素材健康报告、16/16 页面映射 |
| Phase 3-P3 | 自动化、进度矩阵、视觉回归 | 已完成（结构） | 自动化注册、UI 进度矩阵、像素报告 |
| Phase 3-P4 | 发布、备份、安全 | 已完成（结构） | 发布登记、密钥扫描、恢复演练 |
| Phase 4 | 自动化验证 | 已接入治理检查与根审计；远端自动检查已配置 | `scripts/governance_check.py`、`scripts/audit_root_integrity.py` |
| Phase 5 | 交付报告 | 未开始 | 依赖产品级闭环 |

## 4. 差距与判定

| 区域 | 当前事实 | 判定 | 下一步 |
|---|---|---|---|
| 项目身份与注册 | 本地注册完整，全局注册中心不存在 | PASS（本地） | 不私建全局注册 |
| 单一事实源 | 进度数字收敛到 `docs/STATUS.md` 与注册表；历史复述已删 | PASS | 新增文档不得复述数字 |
| 文档体系 | 活动文档集中在 `docs/INDEX.md`，一个事实一份文件 | PASS | 新增前先合并 |
| 数据契约 | 编号/版本/生产方/使用方/兼容性已进 YAML | PARTIAL | 补输入输出格式与校验规则 |
| 设计系统 | 令牌单源，主题由 token 生成 | PASS | 保持生成，不手改样式 |
| 正式原型 | 16 页、48 Tab、145 截图、96 状态、16 契约 | PASS（结构）/ PARTIAL（严格覆盖） | 严格覆盖按页推进 |
| 素材 | 哈希、引用、许可可查 | PASS | 变更须走影响分析 |
| 设计到代码 | 页面级 16/16 有映射 | PASS（页面）/ PARTIAL（组件） | 补组件级映射 |
| 视觉回归 | 逐页比对未通过，生产与原型数据不同源 | FAIL（产品门） | 先统一演示数据 |
| 发布 | 无签名、无产物、干净机未验 | FAIL（发布门） | 依赖企业证书 |
| 安全 | 密钥扫描无高置信项 | PASS | 每次发布前重扫 |

## 5. 风险清单

| 编号 | 风险 | 级别 | 控制 | 残余 |
|---|---|---|---|---|
| R-001 | 交付体积偏大（bundled runtime） | 高 | 已完成一轮瘦身，保留安装/卸载回归 | 中 |
| R-002 | 无原生签名安装器 | 中 | 安装包可装可验可卸；签名待证书 | 中 |
| R-003 | 脚本能力不是不受信沙箱 | 高 | 仅受控脚本宿主，文档明确非目标 | 中 |
| R-004 | 关闭/清理路径异常证据不全 | 中 | 会话关闭失败已进统一证据，安装/卸载路径待补 | 中 |
| R-005 | 扩展只到 Class A 显式装载 | 中 | 静态校验 + 显式装载 + 预检门；Class B/C 未开放 | 中 |
| R-006 | 历史文档回潮形成第二真值 | 高 | 索引唯一、根审计拦截未登记文档 | 低 |

## 6. 唯一性与仓库卫生规则

1. 设计只认 `design/p8/set-a`；历史世代只通过 Git 与 `dist/archive/` 追溯，不复制回工作树。
2. 截图只认 `design/p8/set-a/shots/manifest.json` 与 `dist/verify/` 当前输出，不维护第二套数量。
3. 主题只认 `tokens.json` 与生成的两份样式文件；改 token 必须重生成并重跑校验。
4. 状态只认 `docs/STATUS.md`；其他文档只引用，不复述数字。
5. 文档只认 `docs/INDEX.md` 列出的活动集合；新增文档必须先登记，能合并的不新建。
6. 根目录只保留登记入口；空壳指针文件、死忽略规则、未登记文档一律清理。
7. 注册表与清单只由生成器写；手改生成物视为漂移。
8. 本地产物（`dist/`、`workspace/`、`logs/`）不进版本库，也不作为仓库真值。

## 7. 当前登记事实

- 项目：`PRJ-PROTOLINK-001` / `protolink` / `0.2.5` / `governance_version=1.0.0`
- 执行线：`R1.0` 收口；`PL-014` 原生安装器与签名是交付工作包，不单独计进度
- 模块 16 个、页面 16 个（48 Tab）、数据契约 16 份、组件 13 个、Agent 1 个
- 任务 11 项（8 完成、3 进行中）；设计变更 3 项（均为元数据/单源类，不改布局与交互）
- 素材 172 项，许可全部 `Proprietary`，第三方 0
- 自动化 13 项（业务 6、治理 7），业务侧 6 项仍为 PARTIAL
- 发布登记 1 条，状态 `NOT_READY`、签名 `UNSIGNED`、无产物
- 严格覆盖分母：15 个产品页 × 20 项；`event_waveform` 独立分母
- 历史归档：`dist/archive/convergence-2026-12-02/`；活动文档只认 `docs/INDEX.md`
- 文档收敛（2026-12-03）：31 份并到 13 份；5 份注册表人读版改由 `dist/governance/views/` 生成；取消加权总分；测试基线只在 `docs/STATUS.md` 出现

## 8. 根审计快照

| 根 | 检查内容 | 结果 |
|---|---|---|
| 仓库根 | 跟踪文件白名单、未跟踪文件、工作树状态 | PASS |
| 文档根 | 活动文档全部登记、索引无失效引用 | PASS |
| 真值根 | 无退役的测试/治理/任务/变更/样式口径 | PASS |
| 计数根 | 任务、变更、组件、页面、令牌、治理计数与注册表一致 | PASS |
| 契约根 | 16 份契约存在，源提交不落后于生产代码 | PASS |
| 缺口根 | 契约登记已知的 HTTP、TLS、功能码、自动化证据缺口 | PASS |
| 模拟根 | 波形审计标注为构造数据，不冒充真机 | PASS |
| 证据根 | 测试日志、门禁报告、状态基线互相一致 | PASS |
| 入口根 | 新 AI 能从入口发现审计与刷新命令 | PASS |

> 根审计只证明“仓库根可交接”，**不证明产品可交货**。两件事分开报。

## 9. 复跑入口

```powershell
.\.venv\Scripts\python.exe scripts\audit_root_integrity.py
.\.venv\Scripts\python.exe scripts\governance_check.py
.\.venv\Scripts\python.exe scripts\run_full_test_suite.py
.\.venv\Scripts\python.exe scripts\refresh_governance.py
```

## 10. 明确不做

- 不新建第二套全局注册中心；当前只有项目本地注册表，全局注册接口留空。
- 不再保留第二套活动文档入口；`docs/INDEX.md` 之外的历史审计、阶段快照、2.0 过渡文档只读归档，不回迁工作树。
- 不伪造素材许可、真机、签名或视觉验收；未知字段写 `UNSPECIFIED` / `UNVERIFIED`。
- 不把 `R1.0-EXECUTION-PLAN.md` 当已批准任务书；它仍是待批准草案。
