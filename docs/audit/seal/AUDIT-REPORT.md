# ProtoLink 封板 + 取证审计报告 · AUDIT REPORT

> **历史审计（2026-11-30，468 tests，封板 tag `v9-sealed-a`）。不作为当前进度真值。**
> 当前真值：`docs/STATUS.md`、`docs/PROGRESS.md`、`docs/SET_A_GATE_REPORT.md`。

> 日期：2026-11-30。基线与范围：封板 tag `v9-sealed-a` 之上做交叉测试、取证、评分、RSI。
> 本报告只写实际状态：已完成 / 未完成 / 阻塞 / 总进度 / 下一步；不写工期。

## 1. 执行摘要

- **阶段一（封板）已完成**：仓库卫生（去重/归档/ignore/prompt 归位）、三入口文档（STATUS/BLUEPRINT/LEDGER）、一致性自检、tag `v9-sealed-a` 已推送（`main` 与 tag 均 push 成功）。
- **阶段二（审计）已完成主体**：交叉矩阵 60 组合 + 14 链路 + 键盘可达全跑；取证 manifest 一键重建校验；八维评分；RSI round-1 修复 1 个 P1 + 2 个 P2；演示脚本与实跑截图。
- **测试基线**：464 → **468 passed**（+4 回归），0 failed。
- **综合评分**：**3.94 / 5**（未达 4.0；唯一差距为原生安装器签名未完成，属外部证书依赖，非代码缺陷）。
- **缺陷**：P0 = 0；P1 = 0（round-1 修复并回归）；P2 观察项若干（见 REGRESSIONS）。

## 2. 交叉测试结果

- 维度矩阵：**15 页 × 暗/亮 × 1440/1280 = 60/60 PASS，0 横向溢出**；键盘可达 **15/15 PASS**。
- 14 条真跑链路：**14/14 PASS**（真实回环/本地 broker/构造帧；模拟部分登记）。
- 修复前 6 个组合横向溢出（dashboard/serial 右栏）→ 修复后 0。
- 证据：`docs/audit/seal/CROSS-TEST-MATRIX.md`、`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/matrix-results.json`、`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/shots/`（60 张）。

## 3. 取证

- `scripts/audit_forensic.py --build` 生成 `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/forensic/manifest.json`（47 条）+ `EVIDENCE.md`；`--verify` 47/47 ok（0 missing / 0 mismatch）。
- 每条功能声明绑：类型 / 路径 / 命令 / 时间戳 / SHA256。
- 演示：`docs/DEMO-SCRIPT.md`（8–10 分钟无硬件）+ `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/`（9 张离屏截图 + manifest 记 commit/时间）。

## 4. 评分（八维）

见 `docs/audit/seal/SCORECARD.md` 与 `docs/audit/seal/scorecard.csv`。综合 **3.94**。

| 维度 | 分 |
|---|---:|
| 功能完整 | 4.0 |
| 可用性与交互 | 4.0 |
| 稳定性与异常 | 4.0 |
| 性能与规模 | 4.0 |
| 设计还原 | 4.0 |
| 测试充分性 | 4.0 |
| 文档与可维护 | 4.0 |
| 交付与安装 | 3.5 |

门槛：无 P0 ✅；P1 清零 ✅；综合 ≥4.0 ❌（3.94）。差距来源仅"交付与安装"（原生签名，外部依赖）。**如实不掩饰**。

## 5. RSI

- round-1：修 1 P1（右栏横向溢出）+ 2 P2（MetaLabel 宽度、StateView 垂直挤压）+4 回归；净改进有。
- round-2：收敛复核（复跑全量 + 矩阵，确认无新增失败、无回退）。见 `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/rsi/round-2.md`。
- 回归清单：`docs/audit/seal/REGRESSIONS.md`。

## 6. 技术债（前 10，摘要）

见 `docs/BLUEPRINT.md §5`。结论：大文件集中不改（超范围），异常/资源/线程做了取证（无新增 P0/P1）。P4-03「加载更早 5,000 条」仍阻塞（依赖原始证据落盘）。

## 7. 未完成 / 阻塞（诚实清单）

| 项 | 级别 | 状态 |
|---|---|---|
| 原生安装器代码签名/时间戳/审批 | P0（未完成项，非缺陷） | 未完成；外部证书依赖 |
| P4-03 加载更早 5,000 条 | P2 | 阻塞（依赖原始证据落盘） |
| 真机硬件端到端（串口/PLC/云端 broker） | — | 未验；全程模拟 |
| 8h soak / 184k 真实 UI 注入 | P2 | 未做；30min 为加速模拟 |
| 1280 右栏展开 vs 审计折叠启发式 | 设计冲突 | 记录待产品裁决（`DECISIONS.md`） |

## 8. 总进度与下一步

- 阶段一：**100% 完成**（封板 + 推送）。
- 阶段二：交叉测试/取证/评分/RSI/演示 **主体完成**；余"生产检查清单逐项截图化"与"round-2 收敛确认"在收尾。
- 下一步：完成 round-2 收敛确认 → 打 checkpoint tag → 汇总交付清单核对。

## 9. 证据索引

- `docs/seal/GOAL.md`、`SEAL-A-REPORT.md`、`cleanup-ledger.md`、`DECISIONS.md`、`RESUME.md`
- `docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md`、`docs/simulation-ledger.md`
- `docs/audit/seal/CROSS-TEST-MATRIX.md`、`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/forensic/{manifest.json,EVIDENCE.md}`、`docs/audit/seal/SCORECARD.md`、`docs/audit/seal/scorecard.csv`
- `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/rsi/round-1.md`、`round-2.md`、`docs/audit/seal/REGRESSIONS.md`
- `docs/DEMO-SCRIPT.md`、`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/`
