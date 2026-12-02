# ProtoLink 封板 + 取证审计 · 目标与验收门槛

> **历史阶段目标（2026-11-30，464 tests）。**
> 其中“唯一目标真值”只适用于当轮封板；当前真值已切换到 `docs/STATUS.md`、`docs/PROGRESS.md`、`docs/SET_A_GATE_REPORT.md`。
> 文中 `docs/prompts/` 已归档到 `dist/archive/pre-hygiene-2026-12-02/docs/prompts/`。

> 本文件是本轮工作的唯一目标真值。每完成一项立即回写状态。
> 角色：交付负责人 + 审计负责人 + 发布负责人。自主提交、推送、重启、续跑。
> 开工基线（2026-11-30 复核）：`main` 领先 `origin/main` **7** 个提交；工作区仅 430 个未跟踪截图（0 个已跟踪改动）；测试基线 **464 passed**；`compileall -q src` 通过。

## 1. 两阶段目标

### 阶段一 · 封板（Seal）
把仓库收敛为"可交付、可复现、文档单一真值"的封板状态，打 tag `v9-sealed-a` 并推送。

- 仓库卫生：去重、归档/删除调试产物（逐条记账）、旧截图 ignore、根目录只留产品文件、prompt 归 `docs/prompts/`。
- 文档真值：建立 `docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md` 三个单一入口；同步全部进度文档到当前事实；四处一致性自检（进度数字 / 任务状态 / 产物路径 / 测试基线）。
- 收口：工作区干净、测试全绿、tag `v9-sealed-a`、push `main` + tag。

### 阶段二 · 交叉测试与取证审计（Audit）
在封板基线上做真实链路交叉测试、逐条取证、八维评分、RSI 迭代，产出可复核的审计报告与演示脚本。

- 交叉矩阵：15 模块 × 暗/亮 × 1440/1280 × 五态 × 键盘可达 + 14 条必须真跑的链路。
- 取证：`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/forensic/manifest.json` + `EVIDENCE.md` + `scripts/audit_forensic.py`（一键重建 + 校验哈希）。
- 评分：八维 0–5，每分挂证据；`docs/audit/seal/SCORECARD.md` + `scorecard.csv`；门槛 无 P0、P1 清零或有明确规避、综合 ≥ 4.0/5。
- RSI：每轮测/审/修/验/记；最多 6 轮；连续两轮无净改进停该方向。
- 演示：`docs/DEMO-SCRIPT.md` + `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/` 实跑截图；生产检查（启动/退出/持久化/五态/打包/宽度/30 分钟压力）。

## 2. 工作分解（WBS）

| # | 阶段 | 工作项 | 产出 | 状态 |
|---|------|--------|------|------|
| 0 | 前置 | 复核基线（分支/工作区/测试） | 本文件基线行 | ✅ 已完成 |
| A1 | 封板 | 仓库体检（status/count-objects/体积/哈希去重） | `docs/seal/cleanup-ledger.md` | ✅ 已完成 |
| A2 | 封板 | 去重 + 归档/删除调试产物，逐条记账 | `design/archive/`、cleanup-ledger | ✅ 已完成 |
| A3 | 封板 | 旧截图 `.gitignore`，`git status` 干净 | `.gitignore` | ✅ 已完成 |
| A4 | 封板 | 根目录只留产品文件，prompt 归 `docs/prompts/` | 根目录、`docs/prompts/` | ✅ 已完成 |
| A5 | 封板 | 每次提交前 pytest + compileall | 全绿 | ✅ 已完成 |
| B1 | 封板 | 三个单一入口 `STATUS`/`BLUEPRINT`/`LEDGER` | docs | ✅ 已完成 |
| B2 | 封板 | 同步 README/CHANGELOG/TASKS/UI进度/progress/P3-P4QA/v9 文档 | 各文档 | ✅ 已完成 |
| B3 | 封板 | 一致性自检（四处对得上） | 自检记录 | ✅ 已完成 |
| B4 | 封板 | 收口 tag `v9-sealed-a` + push | tag、`SEAL-A-REPORT.md` | ✅ 已完成 |
| C1 | 审计 | 交叉矩阵 `CROSS-TEST-MATRIX.md` | audit | ✅ 已完成 |
| C2 | 审计 | 14 条链路真跑 + 模拟台账 | 证据、`docs/simulation-ledger.md` | ✅ 已完成 |
| C3 | 审计 | 取证 manifest + EVIDENCE + 校验脚本 | `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/forensic/`、`scripts/audit_forensic.py` | ✅ 已完成 |
| C4 | 审计 | 八维评分 | `SCORECARD.md` + `.csv` | ✅ 已完成（综合 3.94，如实记录） |
| D1 | RSI | 每轮测/审/修/验/记 | `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/rsi/round-N.md` | ✅ 已完成（round-1 修复；round-2 收敛） |
| D2 | RSI | 技术债前 10 项与改/不改结论 | `BLUEPRINT.md` 技术债节 | ✅ 已完成 |
| E1 | 演示 | `DEMO-SCRIPT.md` + 实跑截图 + 重启恢复 | `docs/DEMO-SCRIPT.md`、`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/` | ✅ 已完成（9 张截图；重启恢复见 RSI） |
| E2 | 演示 | 生产检查（启动/退出/持久化/五态/打包/1280·1440/30min 压力） | 报告 | ✅ 已完成（1440 clean；打包 CLI ok；30min 加速模拟） |
| F | 交付 | `AUDIT-REPORT.md` + 全部交付清单核对 | audit | ✅ 已完成 |

## 3. 验收门槛（Definition of Done）

### 阶段一封板门槛
1. `git status` 干净（仅允许 ignore 覆盖的旧截图不出现）。
2. 全量 `pytest -q` 全绿，测试数 ≥ 464，无 skip 换取绿色。
3. 仓库新增 ≤ 40 MB，单文件 < 50 MB（新增内容，非历史已入库体积）。
4. `docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md` 三入口互不矛盾。
5. 进度数字 / 任务状态 / 产物路径 / 测试基线 四处一致。
6. tag `v9-sealed-a` 存在；push 成功或记录网络失败并最后重试。

### 阶段二审计门槛
1. 交叉矩阵覆盖 15 模块 × 暗/亮 × 1440/1280 × 五态 × 键盘可达 + 14 条链路。
2. 每条功能声明有证据（类型/路径/命令/时间戳/SHA256）；模拟项进 `simulation-ledger.md`。
3. 八维评分每分挂证据；无 P0；P1 清零或有明确规避；综合 ≥ 4.0/5。
4. `audit_forensic.py` 能一键重建并校验哈希通过。
5. 演示脚本无硬件可跑 8–10 分钟，实跑并截图，中途重启证明可恢复。

## 4. 证据清单（Evidence Checklist）

| 证据 | 路径 | 状态 |
|------|------|------|
| 仓库体检与清理台账 | `docs/seal/cleanup-ledger.md` | ✅ |
| 决策记录 | `docs/seal/DECISIONS.md` | ✅ |
| 阶段一报告 | `docs/seal/SEAL-A-REPORT.md` | ✅ |
| 续跑入口 | `docs/seal/RESUME.md` | ✅ |
| 状态单一入口 | `docs/STATUS.md` | ✅ |
| 蓝图单一入口 | `docs/BLUEPRINT.md` | ✅ |
| 模块台账 | `docs/seal/LEDGER.md` | ✅ |
| 交叉测试矩阵 | `docs/audit/seal/CROSS-TEST-MATRIX.md` | ✅ |
| 取证清单 | `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/forensic/manifest.json` + `EVIDENCE.md` | ✅ |
| 取证校验脚本 | `scripts/audit_forensic.py` | ✅ |
| 评分卡 | `docs/audit/seal/SCORECARD.md` + `scorecard.csv` | ✅ |
| RSI 轮次 | `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/rsi/round-*.md` + `REGRESSIONS.md` | ✅ |
| 审计报告 | `docs/audit/seal/AUDIT-REPORT.md` | ✅ |
| 演示脚本 | `docs/DEMO-SCRIPT.md` + `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/` | ✅ |
| 模拟台账 | `docs/simulation-ledger.md` | ✅ |

## 5. 允许停下的三种情况

1. 需要改 service 或协议语义，影响面超出 UI 层。
2. 测试失败无法定位，继续改会扩大风险。
3. 设计与生产宽度或业务口径冲突，需产品决策。

其余自主推进。汇报只写：已完成 / 未完成 / 阻塞 / 总进度 / 下一步，不写工期。

## 6. 完成状态（2026-11-30 收尾）

- 阶段一（封板）：**完成**，tag `v9-sealed-a` 已推送。
- 阶段二（审计）：交叉矩阵 / 取证 / 评分 / RSI / 演示 **完成**；checkpoint tag `audit-checkpoint-1` 已打（本地），**推送待网络恢复**。
- 测试：468 passed（+4 回归）；矩阵 60/60；GUI 审计 1440×900 clean；取证 47/47。
- 综合评分 3.94/5（未达 4.0，唯一差距为原生安装器签名未完成，外部依赖）。
- 推送状态见 `RESUME.md`。
