# 续跑入口 · Resume

> **历史续跑快照（2026-11-30）。不要从这里接手当前任务。**
> 当前入口：`docs/STATUS.md`、`docs/PROGRESS.md`、`docs/INDEX.md`。
> 文中 `audit/` 路径已迁移：报告在 `docs/audit/seal/`，大证据在 `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/`。

> 新会话读本文件即可继续。最后更新：2026-11-30（审计轮收尾）。

## 当前状态

| 项 | 值 |
|---|---|
| 阶段 | 阶段一（封板）**完成**；阶段二（取证审计）**主体完成** |
| 分支 | `main` |
| 最后 commit（本地） | `86d9ab2` Add cross-test matrix, forensic evidence, scorecard and demo（其上 `51ec8d5` UI 修复） |
| 绿色 tag（本地） | `v9-sealed-a`（封板，已推送）、`audit-checkpoint-1`（审计，**待推送**） |
| 测试基线 | **468 passed, 0 failed, 0 skipped** |
| 编译 | `compileall -q src` OK |
| 交叉矩阵 | 60/60 PASS，0 横向溢出；键盘 15/15 PASS |
| GUI 审计 | @1440×900 clean；@1280 仅 1 条设计冲突 warn |
| 取证校验 | `audit_forensic.py --verify` 47/47 ok |
| 工作区 | 干净（本轮改动已提交） |

## 关键文件

- 目标/WBS：`docs/seal/GOAL.md`
- 状态真值：`docs/STATUS.md`
- 蓝图/门槛/技术债：`docs/BLUEPRINT.md`
- 模块台账/证据索引：`docs/seal/LEDGER.md`
- 封板报告：`docs/seal/SEAL-A-REPORT.md`；决策：`DECISIONS.md`；清理：`cleanup-ledger.md`
- 审计报告：`docs/audit/seal/AUDIT-REPORT.md`；矩阵：`docs/audit/seal/CROSS-TEST-MATRIX.md`；评分：`docs/audit/seal/SCORECARD.md`
- 取证：`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/forensic/{manifest.json,EVIDENCE.md}`；校验：`scripts/audit_forensic.py`
- RSI：`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/rsi/round-1.md`、`round-2.md`；回归：`docs/audit/seal/REGRESSIONS.md`
- 演示：`docs/DEMO-SCRIPT.md` + `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/`
- 模拟台账：`docs/simulation-ledger.md`

## 环境

- Python：`.\.venv\Scripts\python.exe`（3.13.18）
- 测试：`.\.venv\Scripts\python.exe -m pytest -q`
- 编译：`.\.venv\Scripts\python.exe -m compileall -q src`
- 矩阵：`.\.venv\Scripts\python.exe scripts/capture_cross_matrix.py`
- 取证：`.\.venv\Scripts\python.exe scripts/audit_forensic.py --build|--verify`
- 演示截图：`.\.venv\Scripts\python.exe scripts/capture_demo.py`
- GUI 审计：`.\.venv\Scripts\python.exe scripts/audit_gui_layout.py --resolution 1440x900 --resolution 1280x800`
- 生产入口：`.\.venv\Scripts\python.exe -m protolink` / `.\.venv\Scripts\protolink.exe`

## 未完成 / 阻塞（真实）

1. **推送未完成**：`main`（含 `10370cb` P8 prompt + 本轮 2 提交）与 tag `audit-checkpoint-1` 未推送——网络 `Connection was reset / 无法连接 443`。已在末尾再试一次；仍失败则需恢复网络后 `git push origin main && git push origin audit-checkpoint-1`。
2. **原生安装器签名**：外部证书依赖，未完成（非代码缺陷）。
3. **P4-03 加载更早 5,000 条**：依赖原始证据落盘，阻塞。
4. **1280 右栏展开 vs 审计折叠启发式**：设计冲突，待产品裁决（`DECISIONS.md`）。

## 下一步（若续跑）

1. 网络恢复后推送 `main` 与 `audit-checkpoint-1`，确认 `git status -sb` 无 ahead。
2. 若需继续提分到 ≥4.0：唯一杠杆是"交付与安装"维（原生签名）——需外部证书，不是代码工作。
3. 可选：把 1180/1366/1480 分辨率下 packet_console 空态密度再优化（P2，非主目标）。

## 推送记录

- 2026-11-30：阶段一 `git push origin main`（`032de55..adce551`）与 `v9-sealed-a` 均成功。
- 2026-11-30：阶段二 `git push origin main` 与 `audit-checkpoint-1` → **网络失败**（`Recv failure: Connection was reset`），重试一次 → `Could not connect to port 443`。待网络恢复补推。
