# ProtoLink Status

> **单一状态入口。** 其他文档只引用本文件，不复述版本/进度/测试基线数字。
> 最后更新：2026-12-02（Set A 门禁轮：W0/W1/W3 通过；W4 Dashboard 像素门未过，W5–W8 未开始）
> 维护者：交付负责人（本文件为唯一真值；任何冲突以本文件为准并回改其他文档）

## 1. 版本与基线

| 项 | 值 |
|---|---|
| 产品版本 | `0.2.5`（`pyproject.toml` / `src/protolink/__init__.py`） |
| Python | 3.11–3.13（本机 3.13.18，`.venv`） |
| UI | PySide6 6.8.3 |
| 分支 | `main` |
| 测试基线 | **542 passed, 1 skipped, 0 failed**（2026-12-02 Set A 门禁后全量复跑；跳过项为环境依赖，不是失败） |
| 测试命令 | `.\.venv\Scripts\python.exe -m pytest -q` |
| 编译门禁 | `.\.venv\Scripts\python.exe -m compileall -q src` → OK |
| 工作区 | 封板轮清理后干净（旧世代截图由 `.gitignore` 覆盖，不入库） |

## 2. 总进度（按轨道，不虚构单一百分比）

### 2.1 三维总进度（对外汇报口径）

| 维度 | 进度 | 评分 | 口径与证据 |
|---|---:|---:|---|
| 原型完整度 | **100%** | **10.0/10** | 16/16 页；148/148 截图；236/236 布局断言；119/119 交互断言；6 状态、弹框/抽屉/侧边栏/下拉/扩展/动画/异常在原型层全覆盖 |
| 全链路功能 | **91%** | **9.1/10** | 7 段链路、14/14 真跑链路 PASS、16/16 生产页注册、48/48 页内 Tab；页级状态 96/96（100%）；真机硬件与 50k/100k 规模未验 |
| 1:1 生产还原 | **25%** | **2.5/10** | 门禁口径：W0 5 + W1 10 + W3 10 = 25%；W2 组件状态矩阵未完成，W4 Dashboard 像素门 0/6，W5 其余 15 页未开始；逐页像素门 **0/16 通过**（mean SSIM 0.22187，MAE 11.659） |

> 全链路加权：链路 45%×100 + 页面 25%×100 + 状态 15%×100 + 硬件/规模 15%×40 = **91.0% → 91%**。
> 1:1 加权（旧口径，仅作对照）：结构 30%×100 + 状态 20%×100 + 数据/性能 15%×75 + 像素 35%×0 = **61.25% → 61%**。新口径只按 W0–W8 门禁计，未过门禁的 W2/W4/W5/W6 不计分，因此当前为 **25%**。
> 原型 10 分是“设计交付物完整度”，不是生产实现分；不得把结构 1:1 写成像素 1:1。

### 2.2 本轮证据（2026-12-01）

| 证据 | 结果 | 入口 |
|---|---|---|
| 页级状态契约 | 16 页 × 6 = **96/96**；`states_implemented` 全部 6 项 | `design/p8/contracts/*.yaml` |
| 页级状态实跑 | **96/96** 截图，0 失败（16 页 × 6 状态，1440 暗色） | `design/p8/verify/states/`、`audit_states.py` |
| 96 组生产矩阵 | 96/96，0 失败、0 页面级横向溢出 | `design/p8/verify/pages/`、`audit_pages.py` |
| 四视口布局门 | **clean**；侧栏 200/182/176/220，右栏 300/278/238/360（1440/1280/1180/1920）；16 项导航滚动 0 | `dist/gui-audit/set-a-final/*/gui-layout-audit.json`、`scripts/audit_gui_layout.py` |
| 正常态像素 | 96/96 对，0 通过；mean SSIM **0.22187**，MAE **11.659**（起点 0.19502 / 13.065；仍低于 0.90 / 8） | `design/p8/verify/pixel/summary.json` |
| 同状态像素 | 96/96 对，0 通过；mean SSIM **0.22989**，MAE **11.418**；empty 态均分 56.4 | `design/p8/verify/pixel/state_summary.json` |
| 原型同状态截图 | 96/96 张（16 页 × 6 状态） | `design/p8/verify/proto-states/`、`render_proto_states.py` |

| 轨道 | 进度 | 口径 |
|---|---|---|
| 核心工程基线 | 已收敛 | `PL-012` 交付基线、`PL-013` 瘦身硬化已闭；测试 542 全绿（1 环境跳过） |
| 原生安装器 `PL-014` | 构建链就绪，签名未上 | scaffold / toolchain / MSI build / signature verify CLI 齐；正式签名发布 lane 未完成（依赖企业证书，非代码阻塞） |
| 串口 v9 生产改造 | 18/18 | 17 已完成 + 1 模拟完成（P6-02 加速长跑，见 `simulation-ledger.md`） |
| P7 统一 14 页改造 | 19/19 | 串口 v9 + P7 14 页 + P8 事件波形页，当前全产品 16 页均迁移到 A/B/C/D 母版 |
| P8 逐页原型 | 16/16 页 | Set A 每页含壳层/页头/3 个真实 Tab/链路条/主区/右栏/证据条/Dock；6 状态、完整弹框/抽屉/侧边栏、四尺寸；16 页含事件波形提案 |
| P8 生产页面 | 16/16 页 | `event_waveform` 已接入 catalog/主窗口；16 页均有页内真实 Tab（B 族 5 页、A 族 dashboard、C 族 3 页、D 族 5 页、W 族 1 页），合计 48 个 Tab |
| P8 生产验证 | 96 组合 + 96 状态 + 36 波形 | `pages/` 96 张（16×2×3），0 失败、0 页面级横向溢出；`states/` 16×6=96 张，0 失败；`waveform/` 36 张全 PASS |
| P8 视觉方向 | 3/3 套 | Set B 工业仪表 / Set C 工程手册 / Set D 指挥中心，各为 16 页换肤（由 Set A 生成） |
| P8 原型自动审计 | 236 布局 + 119 交互 | `audit_layout.py` 236/236 PASS；`audit_interactions.py` 119/119 PASS；0 横向溢出 |
| P8 像素级 1:1 | 25%（2.5/10） | W0/W1/W3 门禁通过；W2 组件状态矩阵、W4 Dashboard 像素门、W5 其余 15 页、W6 浮层/状态可达性均未完成；逐页像素 0/16 |
| 全链路功能验收 | 91%（9.1/10） | 7 段链路定义完成，14/14 真跑链路 PASS；证据闭环、确定性回放、自动化证据闭环、设置/交付治理仍是主缺口 |
| 全产品页面深度覆盖 | 16/16 | 16 个 catalog 模块（含 `event_waveform`）全部有独立页面 |
| 本轮封板 + 取证审计 | 阶段一 100%；阶段二主体完成 | 详见 `audit/AUDIT-REPORT.md`、`docs/seal/GOAL.md` |

## 3. 未完成事项（真实清单）

| 级别 | 项 | 状态 |
|---|---|---|
| P0 | 原生安装器正式签名/时间戳发布 lane | 未完成；需企业证书与审批，代码链已就绪 |
| P0 | 保持 CI / 文档 / 交付脚本同一真值 | 已建立：`docs/STATUS.md` 为单一入口；`CURRENT_STATE` / `PROJECT_STATUS` / `VALIDATION` / `README` 已收口到本文件；`verify_canonical_truth.py` 已改为校验本文件 |
| P1 | 签名/时间戳受控流程定义 | 未完成（见 `docs/NATIVE_INSTALLER_PLAN.md`） |
| P1 | 扩展 Class B review / Class C 执行边界 | 部分；Class A runtime load 已入门禁 |
| P1 | 页级 6 状态覆盖 | **96/96 格（100%）**：16 页 × normal/empty/loading/waiting/error/fault；`pages/states` 96 张实跑 0 失败；`WorkbenchPage` 12 页 + `PageStateOverlay` 3 页 + 事件波形 1 页；契约生成器已识别 overlay |
| P1 | 原型像素级几何对齐 | 四视口布局门 clean（侧栏 200/182/176/220；右栏 300/278/238/360；导航滚动 0）；逐页像素门 **0/16 通过**，当前门禁进度 25%；W4 Dashboard 单页仍未过像素阈值 |
| P1 | 1180 宽度生产页横向溢出 | 页面级 0（表内横向滚动不计入页面溢出）；1440/1280/1180 均通过 |
| P1 | 设置界面产品定义 | 产品只有 `active_workspace` / `recent_workspaces`；原型中为提案，未进代码 |
| P1 | GUI 最后一轮视觉收口与产品化文案统一 | 进行中 |
| P2 | P4-03「加载更早 5,000 条」 | **阻塞**：依赖原始证据落盘（见 `docs/P4-TABLE-QA.md`） |
| P2 | HIL / 长稳回归能力 | 未开始；本机以模拟/soak 脚本替代 |
| P2 | 演示脚本 `docs/DEMO-SCRIPT.md` | 已完成（含 `audit/demo/` 实跑截图） |

## 4. 阻塞

- **原生安装器签名**：需企业代码签名证书与发布审批，非代码可解；不作为封板阻塞。
- **P4-03 更早 5,000 条加载**：依赖原始证据落盘能力，当前挂起；已有代理层性能达标（见 `P4-TABLE-QA.md`）。
- **网络推送**：本轮 P8 真值统计提交已推送到 `origin/main`；此前 `Recv failure` 为临时网络问题。

## 5. 下一步

1. 以 `design/p8/verify/pixel/summary.json` 和 `state_summary.json` 为基线，逐页缩小像素差：先补设计 fixture（生产空工作区 vs 原型演示数据），再收页面头/卡片密度；像素门仍是唯一未通过项。
2. 1180×760 页面级横向溢出已 0；后续只处理表内列宽挤压（不属于页面溢出）。
3. 16 页 × 6 状态截图与断言已补齐（96/96，0 失败）；空态是否保留 Tab 脚手架已由 `WorkbenchPage`/`PageStateOverlay` 的真实状态面回答。
4. 设置界面仍是产品 gap：先定义入口/字段/持久化；事件波形数据源已支持 capture/replay/example 标识，仍需接真实 capture 索引与 100k 压测。
5. 保持测试 542 全绿；更新蓝图/台账；提交、推送、打 tag。

## 6. 相关入口

- 目标与 WBS：`docs/seal/GOAL.md`
- 蓝图与门槛：`docs/BLUEPRINT.md`
- 模块台账与证据索引：`docs/seal/LEDGER.md`
- 封板报告：`docs/seal/SEAL-A-REPORT.md`
- 清理台账：`docs/seal/cleanup-ledger.md`
- 续跑入口：`docs/seal/RESUME.md`
- 审计报告（阶段二）：`audit/AUDIT-REPORT.md`

