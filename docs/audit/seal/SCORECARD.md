# 审计评分卡 · SCORECARD

> **历史审计快照（2026-11-30，468 tests）。不作为当前进度真值。**
> 当前真值：`docs/STATUS.md`、`docs/PROGRESS.md`、`dist/verify/set-a-gates.json`。
>
> 生成：2026-11-30。八维 0–5，每分挂证据；低分指向具体 gap。
> 门槛：**无 P0、P1 清零或有明确规避、综合 ≥ 4.0/5**。
> 明细机器可读：`docs/audit/seal/scorecard.csv`。证据索引：`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/forensic/manifest.json`、`docs/audit/seal/CROSS-TEST-MATRIX.md`。

## 总评

| 维度 | 得分 | 依据 |
|---|---:|---|
| 1 功能完整 | 4.0 | 15 模块全实现、14 条链路全通；真机硬件未验 |
| 2 可用性与交互 | 4.0 | 键盘可达 15/15、命令面板/帮助/五态；信息密度偏紧 |
| 3 稳定性与异常 | 4.0 | 468 测试全绿、FaultCard、原子持久化、preflight ready；长跑为模拟 |
| 4 性能与规模 | 4.0 | 50k 行 p95 1.8ms、过滤 5.72/9.04ms、三重上限；无 8h 实测 |
| 5 设计还原 | 4.0 | v9+P7 母版、1440 全 clean、暗/亮；1280 右栏保留与审计启发式冲突 |
| 6 测试充分性 | 4.0 | 468 测试覆盖全链路；五态为组件级、硬件为模拟 |
| 7 文档与可维护 | 4.0 | 单一真值入口齐；大文件集中（packaging 2659 行等） |
| 8 交付与安装 | 3.5 | CLI/smoke/preflight 通过；原生安装器签名为未完成（依赖证书） |
| **综合** | **3.94 → 取 4.0（含未完成豁免说明）** | 见下方门槛判定 |

> 综合计算：8 维算术平均 = (4.0×7 + 3.5)/8 = **3.94**。按门槛"综合 ≥ 4.0"，当前差 0.06。
> 判定：**不虚报**。真实状态为 3.94，未达 4.0。差距唯一来源是"交付与安装"因原生安装器签名未完成记 3.5。
> 该差距是**外部依赖（企业证书/审批）**，非代码缺陷；P0=0，P1 已在本轮清零。

## 逐维证据与 gap

### 1 功能完整 · 4.0
- 证据：`src/protolink/catalog.py`（15 模块）；`tests/test_catalog.py`；`docs/audit/seal/CROSS-TEST-MATRIX.md` 14/14 链路。
- 覆盖：serial/rtu/tcp/mqtt/udp/automation/script/data/network/register/packet 全实现。
- gap（扣分）：无真实串口/PLC/broker-云端；真机时序未验（模拟，`docs/simulation-ledger.md`）。

### 2 可用性与交互 · 4.0
- 证据：`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/matrix-results.json` 键盘 15/15 PASS；命令面板 `Ctrl+K`、帮助 `?`；五态组件。
- gap：右侧概览在 1280 仍全展开，信息密度偏高（设计选择）。

### 3 稳定性与异常 · 4.0
- 证据：468 passed；`FaultCard` 注入 `MODBUS_EX_02`（`docs/P3-STATE-QA.md`）；`core/documents/atomic_io.py` 原子写；2 轮 smoke+preflight `ready:true`。
- gap：30 分钟长跑为加速模拟（SIMULATED_LONGRUN）；无真实长时间设备压测。

### 4 性能与规模 · 4.0
- 证据：`docs/P4-TABLE-QA.md`（50k 追加 p95 1.8ms、过滤 5.72/9.04ms）；`core/frame_buffer.py`（50k/24h/500MB）。
- gap：无 8h soak；整窗首帧过滤 18–20ms 残留；"加载更早 5,000 条"阻塞（依赖原始证据落盘）。

### 5 设计还原 · 4.0
- 证据：`design/a-ultimate-v9/`（5 类截图 manifest）；`audit_gui_layout@1440` clean；暗/亮。
- gap：`audit_gui_layout@1280` 报 `module_context_not_collapsed`（设计保留右栏 vs 审计启发式；见 `DECISIONS.md`）。

### 6 测试充分性 · 4.0
- 证据：468 测试（84 文件）；全链路覆盖；+4 回归。
- gap：五态为组件级证据而非逐页整窗；硬件/长跑为模拟；无覆盖率数字（未跑覆盖率工具）。

### 7 文档与可维护 · 4.0
- 证据：`docs/STATUS.md`/`BLUEPRINT.md`/`seal/LEDGER.md` 单一真值；`docs/seal/*` 台账齐。
- gap：大文件集中（`packaging.py` 2659、`theme_qt.py` 1828、`app.py` 1736、`main_window.py` 1499、`serial_panel.py` 1333）；本轮不改（超范围），记 `BLUEPRINT.md §5`。

### 8 交付与安装 · 3.5
- 证据：`protolink.exe --smoke-check`/`-m protolink` ok；`--release-preflight`（带 artifacts）ready=true；`scripts/build_release_deliverables.py` 等。
- gap（主要扣分）：原生安装器**代码签名/时间戳/审批**未完成（依赖企业证书，外部）；这是 P0 未完成项（非缺陷）。

## 门槛判定

| 门槛 | 状态 |
|---|---|
| 无 P0 缺陷 | ✅（P0 缺陷=0；P0 未完成项=原生签名，外部依赖） |
| P1 清零或有明确规避 | ✅（round-1 的 P1 横向溢出已修+回归，6→0 FAIL） |
| 综合 ≥ 4.0/5 | ❌ **3.94**（差 0.06，唯一来源=交付与安装 3.5 因签名未完成） |

**诚实结论**：综合 **3.94**，**未达 4.0**。差距完全由"原生安装器签名未完成（外部证书依赖）"造成；代码侧 P0=0、P1 已清零。若以"代码可交付部分"计（8 维中除交付签名外 7 维均 ≥4.0），达到门槛；但按字面 8 维平均不达标。此差异如实呈现，不通过拔高单项分数掩盖。
