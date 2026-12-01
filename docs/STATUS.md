# ProtoLink Status

> **单一状态入口。** 其他文档只引用本文件，不复述版本/进度/测试基线数字。
> 最后更新：2026-12-01（P8 生产接管轮：16 页 Tab、事件波形、生产矩阵）
> 维护者：交付负责人（本文件为唯一真值；任何冲突以本文件为准并回改其他文档）

## 1. 版本与基线

| 项 | 值 |
|---|---|
| 产品版本 | `0.2.5`（`pyproject.toml` / `src/protolink/__init__.py`） |
| Python | 3.11–3.13（本机 3.13.18，`.venv`） |
| UI | PySide6 6.8.3 |
| 分支 | `main` |
| 测试基线 | **541 passed, 1 skipped, 0 failed**（2026-12-01 接管复跑；跳过项为环境依赖，不是失败） |
| 测试命令 | `.\.venv\Scripts\python.exe -m pytest -q` |
| 编译门禁 | `.\.venv\Scripts\python.exe -m compileall -q src` → OK |
| 工作区 | 封板轮清理后干净（旧世代截图由 `.gitignore` 覆盖，不入库） |

## 2. 总进度（按轨道，不虚构单一百分比）

| 轨道 | 进度 | 口径 |
|---|---|---|
| 核心工程基线 | 已收敛 | `PL-012` 交付基线、`PL-013` 瘦身硬化已闭；测试 541 全绿（1 环境跳过） |
| 原生安装器 `PL-014` | 构建链就绪，签名未上 | scaffold / toolchain / MSI build / signature verify CLI 齐；正式签名发布 lane 未完成（依赖企业证书，非代码阻塞） |
| 串口 v9 生产改造 | 18/18 | 17 已完成 + 1 模拟完成（P6-02 加速长跑，见 `simulation-ledger.md`） |
| P7 统一 14 页改造 | 19/19 | 全产品 15 页均迁移到 A/B/C/D 母版 |
| P8 逐页原型 | 16/16 页 | Set A 每页含壳层/页头/3 个真实 Tab/链路条/主区/右栏/证据条/Dock；6 状态、完整弹框/抽屉/侧边栏、四尺寸；16 页含事件波形提案 |
| P8 生产页面 | 16/16 页 | `event_waveform` 已接入 catalog/主窗口；16 页均有页内真实 Tab（B 族 5 页、A 族 dashboard、C 族 3 页、D 族 5 页、W 族 1 页） |
| P8 生产验证 | 96 组合 + 36 波形 | `design/p8/verify/pages/` 96 张（16×2×3），0 失败、0 页面级横向溢出；`waveform/` 36 张全 PASS |
| P8 视觉方向 | 3/3 套 | Set B 工业仪表 / Set C 工程手册 / Set D 指挥中心，各为 16 页换肤（由 Set A 生成） |
| P8 原型自动审计 | 236 布局 + 119 交互 | `audit_layout.py` 236/236 PASS；`audit_interactions.py` 119/119 PASS；0 横向溢出 |
| P8 像素级 1:1 | 未完成 | 结构 1:1 与生产几何基线已交；逐页 ≤2px / ΔE≤2 / 结构 ≥0.90 diff 未做 |
| 全产品页面深度覆盖 | 16/16 | 16 个 catalog 模块（含 `event_waveform`）全部有独立页面 |
| 本轮封板 + 取证审计 | 阶段一 100%；阶段二主体完成 | 详见 `audit/AUDIT-REPORT.md`、`docs/seal/GOAL.md` |

## 3. 未完成事项（真实清单）

| 级别 | 项 | 状态 |
|---|---|---|
| P0 | 原生安装器正式签名/时间戳发布 lane | 未完成；需企业证书与审批，代码链已就绪 |
| P0 | 保持 CI / 文档 / 交付脚本同一真值 | 本轮进行中（本文件建立即为此） |
| P1 | 签名/时间戳受控流程定义 | 未完成（见 `docs/NATIVE_INSTALLER_PLAN.md`） |
| P1 | 扩展 Class B review / Class C 执行边界 | 部分；Class A runtime load 已入门禁 |
| P1 | 页级 6 状态覆盖 | 15/16 页仅 normal/empty/waiting/fault，缺 loading/error；`event_waveform` 6/6；契约已自动登记缺口 |
| P1 | 原型像素级几何对齐 | 几何基线已采（`design/p8/verify/pages/`）；逐页 diff 未完成 |
| P1 | 1180 宽度生产页横向溢出 | 页面级 0（表内横向滚动不计入页面溢出）；1440/1280/1180 均通过 |
| P1 | 设置界面产品定义 | 产品只有 `active_workspace` / `recent_workspaces`；原型中为提案，未进代码 |
| P1 | GUI 最后一轮视觉收口与产品化文案统一 | 进行中 |
| P2 | P4-03「加载更早 5,000 条」 | **阻塞**：依赖原始证据落盘（见 `docs/P4-TABLE-QA.md`） |
| P2 | HIL / 长稳回归能力 | 未开始；本机以模拟/soak 脚本替代 |
| P2 | 演示脚本 `docs/DEMO-SCRIPT.md` | 已完成（含 `audit/demo/` 实跑截图） |

## 4. 阻塞

- **原生安装器签名**：需企业代码签名证书与发布审批，非代码可解；不作为封板阻塞。
- **P4-03 更早 5,000 条加载**：依赖原始证据落盘能力，当前挂起；已有代理层性能达标（见 `P4-TABLE-QA.md`）。
- **网络推送**：本次已成功推送 `f58f756` / `47fde5b` 到 `origin/main`；此前 `Recv failure` 为临时网络问题。

## 5. 下一步

1. 逐页做 Set A ↔ 生产 Qt 的几何 diff：以 `design/p8/verify/pages/*.json` 为基线，按 `ALIGNMENT-PROTOCOL.md` 四道门修到 ≤2px / ΔE≤2 / 结构 ≥0.90。
2. 修 1180×760 下表内横向滚动与列宽挤压（页面级已 0）；优先 B 族、Modbus、network、automation。
3. 补 16 页 × 6 状态截图与断言；当前生产矩阵只覆盖 normal/default，`WorkbenchPage` 的空态会替换 Tab 主体，需决定空态是否保留 Tab 脚手架。
4. 设置界面仍是产品 gap：先定义入口/字段/持久化；事件波形数据源已支持 capture/replay/example 标识，仍需接真实 capture 索引与 100k 压测。
5. 保持测试 541 全绿；更新蓝图/台账；提交、推送、打 tag。

## 6. 相关入口

- 目标与 WBS：`docs/seal/GOAL.md`
- 蓝图与门槛：`docs/BLUEPRINT.md`
- 模块台账与证据索引：`docs/seal/LEDGER.md`
- 封板报告：`docs/seal/SEAL-A-REPORT.md`
- 清理台账：`docs/seal/cleanup-ledger.md`
- 续跑入口：`docs/seal/RESUME.md`
- 审计报告（阶段二）：`audit/AUDIT-REPORT.md`
