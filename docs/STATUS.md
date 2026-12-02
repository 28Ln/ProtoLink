# ProtoLink Status

> **单一状态入口。** 其他文档只引用本文件，不复述版本、进度、测试基线数字。
> 最后更新：2026-12-02（最终收敛：治理基线 + 历史清理）
> 维护者：交付负责人（本文件为唯一真值；任何冲突以本文件为准并回改其他文档）
> 2026-12-02 收敛后：治理基线（P0/P1/P2a）与后续计划是唯一活动入口；历史审计、阶段快照、2.0 过渡文档已归档，不再作为真值。

## 1. 版本与基线

| 项 | 值 |
|---|---|
| 产品版本 | `0.2.5`（`pyproject.toml` / `src/protolink/__init__.py`） |
| Python | 3.11–3.13（本机 3.13.18，`.venv`） |
| UI | PySide6 6.8.3 |
| 分支 | `main` |
| 收口前基线 | `1db1554 P8 Set A baseline: assets, gate fixes, dashboard structure`；标签 `pre-hygiene-2026-12-02` |
| 本轮收口批次 | `cd86051` 清理旧设计/审计 → `288e50c` 生产接入 Set A → `1c15a43` 文档/台账/追踪 |
| 测试基线 | **546 passed, 1 skipped, 0 failed**（2026-12-02 最终收敛后全量复跑，570.35s；跳过项为环境依赖，不是失败） |
| 测试命令 | `.\.venv\Scripts\python.exe scripts\run_full_test_suite.py`（官方逐文件入口） |
| 编译门禁 | `.\.venv\Scripts\python.exe -m compileall -q src` → OK |
| 布局门禁 | 4 视口 × 16 模块 = 64 个模块审计 + 8 项壳层检查，**72/72 clean，0 error**（截图 132 张） |

## 2. 总进度（按轨道，不虚构单一百分比）

### 2.1 三维总进度（对外汇报口径）

| 维度 | 进度 | 评分 | 口径与证据 |
|---|---:|---:|---|
| 原型结构交付 | **100%** | **10.0/10** | 16/16 页；145 张 canonical 截图；236/236 布局断言；119/119 交互断言；6 状态、弹框/抽屉/侧边栏/下拉/扩展/动画/异常在原型层全覆盖 |
| 原型 20 项严格覆盖 | **20%** | — | 15 个产品页 **60/300**；`event_waveform` 单独 **7/20**；L3/L4 为 0；报告 `dist/governance/prototype-coverage.json` |
| 全链路功能 | **91%** | **9.1/10** | 7 段链路、14/14 真跑链路 PASS、16/16 生产页注册、48/48 页内 Tab；页级状态 96/96；真机硬件与 50k/100k 规模未验 |
| 1:1 生产还原 | **25%** | **2.5/10** | 门禁口径：W0 5 + W1 10 + W3 10 = 25%；W2 组件状态矩阵未完成，W4 Dashboard 像素门 0/6，W5 其余 15 页未重建，W6 loading/error 业务可达性 0/16；逐页像素门 **0/16**（mean SSIM **0.21158**，MAE **11.933**） |

> 全链路加权：链路 45%×100 + 页面 25%×100 + 状态 15%×100 + 硬件/规模 15%×40 = **91.0% → 91%**。
> 1:1 只按 W0–W8 门禁计，未过门禁的 W2/W4/W5/W6 不计分，因此当前为 **25%**。结构覆盖、状态覆盖、几何门不等于像素 1:1，不得混写。
> “原型结构交付 100%”只表示 16 页都有页面、截图和断言，不表示每页 20 项都设计完；严格覆盖单独按 60/300 报，不合成一个总分。

### 2.2 本轮门禁真值（2026-12-02）

| 门禁 | 结果 | 入口 |
|---|---|---|
| 全量测试 | **546 passed, 1 skipped, 0 failed**，570.35s | `dist/pytest-convergence-final.log` |
| 编译 | `compileall` OK | 本机 `.venv` |
| 四视口布局 | **72 项 clean**（64 个模块×视口 + 8 项壳层）；侧栏 200/182/176/220，右栏 300/278/238/360；导航滚动 0 | `dist/gui-audit/set-a-final-hygiene3/gui-layout-audit.json` |
| 16 页生产矩阵 | **96/96**，0 失败、0 页面级横向溢出 | `dist/verify/pages/`、`audit_pages.py` |
| 96 页级状态 | **96/96**，0 失败 | `dist/verify/states/`、`audit_states.py` |
| 壳层几何门 | **96/96 PASS**，unique_shells=3 | `dist/verify/geometry/summary.json` |
| 波形生产验证 | **36/36 PASS** | `dist/verify/waveform/`、`audit_waveform.py` |
| 严格 20 项覆盖 | 产品页 **60/300**；`event_waveform` **7/20** | `dist/governance/prototype-coverage.json`、`scripts/prototype_coverage.py` |
| 正常态像素 | 96/96 对，**0 通过**；mean SSIM **0.21158**，MAE **11.933** | `dist/verify/pixel/summary.json` |
| 同状态像素 | 96/96 对，**0 通过**；mean SSIM **0.23853**，MAE **10.884**；非 normal 0/80 | `dist/verify/pixel/state_summary.json` |
| 原型同状态截图 | 96/96 张 | `dist/verify/proto-states/`、`render_proto_states.py` |

> 像素门阈值：单页 SSIM ≥ 0.90、MAE ≤ 8.0。当前 0/16 页通过，Dashboard SSIM 0.16749、MAE 13.96。原因仍是生产空数据与原型演示数据不是同一 fixture，且 15 页布局未逐页重建；不得用几何门或结构覆盖替代。

## 3. W0–W8 门禁

| 阶段 | 权重 | 状态 | 证据 |
|---|---:|---|---|
| W0 基线/布局 | 5 | passed | 4 视口布局门 clean |
| W1 token | 10 | passed | 12 个映射字段 × 2 主题 = 24 次检查，0 mismatch；双主题 QSS 由 `theme_qt.py` 的 Palette 生成，12 个映射字段与 `tokens.json` 一致 |
| W2 组件状态矩阵 | 15 | partial | 组件画廊 2 张；17 组件状态矩阵未实现 |
| W3 壳层 | 10 | passed | 侧栏/右栏/导航滚动四视口通过 |
| W4 Dashboard 像素 | 15 | failed | 0/6；SSIM 0.16749 < 0.90 |
| W5 其余 15 页 | 30 | not_started | 15 页未逐页重建；像素门 0/16 |
| W6 状态可达性 | 10 | partial | 状态端点 96/96；loading/error 业务可达 0/16 |
| W7 证据 | 3 | partial | 布局/token/像素证据已生成；浮层与状态矩阵证据未闭环 |
| W8 最终验收 | 2 | blocked | W4/W5/W6 未完成，不能宣称 W8 通过 |

## 4. canonical 结构（唯一版本）

| 类型 | 唯一入口 |
|---|---|
| 设计原型 | `design/p8/set-a/index.html` |
| 设计规范 | `design/p8/SET-A-SPEC.md`、`ALIGNMENT-PROTOCOL.md` |
| 严格覆盖分母 | `design/p8/prototype-coverage.json`（15 个产品页 × 20 项；`event_waveform` 单独） |
| 页面契约 | `design/p8/contracts/`（16 份 YAML） |
| 原型截图 | `design/p8/set-a/shots/`（145 张，`manifest.json` 唯一索引） |
| 生产资产 | `src/protolink/ui/assets/set-a/`（`set-a.css`、`tokens.json`、`pages.json`、`icons.json`、`logo-pl.svg`） |
| 生产主题 | `src/protolink/resources/theme_{dark,light}.qss`，由 `theme_qt.py` 的 Palette 生成；12 个映射字段与 `tokens.json` 对齐 |
| 生产页面 | `src/protolink/ui/main_window.py` + 16 个 panel；页头文案由 `pages.json` 覆盖 |
| 门禁证据 | `dist/verify/`；布局证据 `dist/gui-audit/set-a-final-hygiene3/` |
| 历史版本 | Git 标签 `pre-hygiene-2026-12-02`；本地归档 `dist/archive/pre-hygiene-2026-12-02/` |

> 历史旧设计目录 `design/a-ultimate*`、`ui-variants`、`archive`、Set B/C/D 换肤稿已移出工作树；仓库内不再保留第二套设计入口。

## 5. 未完成与阻塞

| 级别 | 项 | 状态 |
|---|---|---|
| P0 | 像素级 1:1 | **未完成**：0/16 页；生产 fixture 与原型演示数据不一致 |
| P0 | W5 其余 15 页逐页重建 | **未开始**：当前只完成壳层、主题、页头、导航和 Dashboard 结构 |
| P0 | W2 17 组件状态矩阵 | 部分：只有 2 张组件画廊 |
| P0 | W6 loading/error 业务可达性 | 0/16；状态面可见不等于业务路径可触发 |
| P1 | 1180 右栏 238 vs 原型 246 | **已记录偏差**：246 会让 mqtt/tcp/udp 5 页出现 8px 横向滚动，生产取 238 |
| P1 | 原生安装器正式签名/时间戳 | 未完成；需企业证书与审批，代码链已就绪 |
| P1 | 设置界面产品定义 | 未完成；原型中的设置弹框仍是提案 |
| P2 | P4-03「加载更早 5,000 条」 | 阻塞：依赖原始证据落盘 |
| P2 | HIL / 长稳 / 50k / 100k | 未开始；当前为模拟/soak |

## 6. 下一步

1. 先补统一 fixture：生产与原型使用同一组会话/报文/波形数据，再谈像素分；否则像素门永远不可比。
2. 按 W5 逐页重建 15 页主区/右栏/表格密度；每页只认 `design/p8/contracts/*.yaml` 与 `pages.json`。
3. 补 W2 17 组件 × 6 状态矩阵、W6 loading/error 业务可达路径。
4. 保持 546 全绿、四视口布局门 clean；每批提交只包含一个主题，禁止混入归档/截图大文件。
5. 像素门通过后再开 W8；未通过前不得写“1:1 完成”。

## 7. 相关入口

- 治理总入口：`governance/00-START-HERE.md`（标准章节 → 现有文档/注册表映射）
- 项目身份/模块/页面/组件：`registry/*.json`
- 素材清单与设计到代码映射：`manifests/*.json`
- 治理检查：`scripts/governance_check.py`；报告 `dist/governance/governance-report.json`
- 严格覆盖：`scripts/prototype_coverage.py`；报告 `dist/governance/prototype-coverage.json`
- 目标与任务：`docs/GOVERNANCE-IMPLEMENTATION-PLAN.md`、`registry/task-registry.json`
- 蓝图与门槛：`docs/BLUEPRINT.md`
- 模块台账与证据索引：`docs/seal/LEDGER.md`
- 进度与模块百分比：`docs/PROGRESS.md`
- 可视化追踪：`docs/TRACKING.html`
- 清理与归档：`docs/CLEANUP-LEDGER.md`
- 盘点快照：`docs/AUDIT.md`（时点证据，不替代本文件）

## 8. 2026-12-02 全方位盘点

- 完整盘点、评分与收敛方案见 `docs/AUDIT.md`。
- 本轮已修：`verify_canonical_truth.py` 恢复可执行（此前引用 6 份已归档文档，必红）；`INDEX.md` 补齐当前计划与历史快照；`CHANGELOG.md` 加历史口径横幅。
- 原型分母已固定为两行：结构交付 **16/16 页**；严格覆盖 **60/300**（`event_waveform` 7/20 单独报）。两者不再合成一个百分比。
- 主线口径：声明主线 `PL-014`（交付工作包，不单独计进度）；执行线 `R1.0` 收口 / 治理 P0–P4。1:1 对外数字是否继续按 25% 仍待拍板。
- 2026-12-02 最终收敛：历史审计、阶段快照、2.0 过渡文档已移入 `dist/archive/convergence-2026-12-02/`；`docs/INDEX.md` 只保留活动文档。

## 9. 治理 P0/P1/P2a（2026-12-02）

- 已建项目本地注册层：`registry/project-manifest.json`（`PRJ-PROTOLINK-001`）、`module-registry.json`（16 个模块）、`ui-registry.json`（16 页/48 Tab）、`component-registry.json`（13）、`agent-registry.json`（1 个单 Agent）。
- 已建素材/映射清单：`manifests/asset-manifest.json`（172 项，145 张截图，全部 SHA256）、`manifests/design-to-code-map.json`（16/16 页面）。
- P1 已完成：16 份页面契约补 `contract_id` / `version` / `producer` / `consumer` / `compatibility`；契约生成器与模板同步；新增 `scripts/migrate_contract_metadata.py`。
- P1 已完成：`registry/task-registry.json`（7 项真实批次：4 完成、3 待开始）与 `registry/change-registry.json`（2 项：契约元数据、覆盖/素材元数据，均不冒充 UI 设计变更）。
- P2a 已完成：新增 `design/p8/prototype-coverage.json`（20 项分母）与 `scripts/prototype_coverage.py`；严格覆盖重算为产品页 **60/300**、`event_waveform` **7/20**；截图清单把状态图从 component 修正为 state。
- P2a 已完成：172 项素材按 `pyproject.toml` 的 `Proprietary` 登记为项目自有，0 项 `UNSPECIFIED`；政策见 `docs/ASSET-LICENSE-POLICY.md`。
- 已建生成器与检查器：`scripts/build_governance_registry.py`、`scripts/governance_check.py`；最近结果 **37 PASS / 0 WARN / 0 FAIL**。这只表示注册层检查通过，不等于六条对外验收通过。
- 差距与实施计划：`docs/GOVERNANCE-GAP-ANALYSIS.md`、`docs/GOVERNANCE-IMPLEMENTATION-PLAN.md`。
- 2026-12-02 最终收敛：`main` 与 `origin/main` 同步；历史审计、阶段快照、2.0 过渡文档归档；治理检查保持 **37 PASS / 0 WARN / 0 FAIL**，全量自检保持 **546 passed / 89 files**（570.35s）。
- 未改业务代码、UI、原型、颜色；未删除活动文件；历史文档已归档；未伪造第三方许可、真机、签名或像素通过。
