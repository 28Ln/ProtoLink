# RSI 第 1 轮 · round-1

> 日期：2026-11-30。基线：封板 tag `v9-sealed-a`（464 passed）。
> 五步：测 / 审 / 修 / 验 / 记。

## 1. 测（Measure）

| 指标 | 结果 |
|---|---|
| 全量 `pytest -q` | **464 passed, 0 failed, 0 skipped** |
| `compileall -q src` | OK |
| 交叉矩阵（15 页 × 暗/亮 × 1440/1280 = 60 组合） | **54 PASS / 6 FAIL**（横向溢出） |
| 键盘可达（15 页） | 15/15 PASS |
| GUI 布局审计 @1440×900 | clean |
| GUI 布局审计 @1280×800 | warn：serial `MetaLabel` 宽度不足；packet_console 空态垂直挤压；module_context 未折叠 |
| CLI 入口 | `protolink.exe --smoke-check` = ok；`python -m protolink --smoke-check` = ok；`--headless-summary` 15 模块/15 已落地 |
| release-preflight（带 smoke artifacts） | `ready: true`，`blocking_items: []`（2 轮循环均通过） |

## 2. 审（Triage）

| 级别 | 发现 | 复现 | 归因 |
|---|---|---|---|
| **P1** | dashboard 右栏 `ContextScrollArea` 横向溢出 12px@1440 / 34px@1280；serial 右栏 8px@1440 / 30px@1280 | `scripts/capture_cross_matrix.py` → `matrix-results.json` | dashboard：`PathLabel` 显示完整 workspace 路径（260px 最小宽，无省略）撑宽；serial：`FrameDetail` 底部 4 个导航按钮（复制原始帧=77px）撑到 282 宽 > 254 视口 |
| P2 | 1280 下 serial 接收工具栏 `MetaLabel`（“接收 0 帧 · 0 异常”）被压到 65<84 宽 | `audit_gui_layout.py @1280` | 工具栏 9 个固定宽控件 + 96px 查找框挤压 |
| P2 | packet_console 空态 `StateViewTitle/Detail` 垂直被压（可用 3px < 需 17px）@1440/1280 | `audit_gui_layout.py` | 共享 StateView 内边距 18px×2 + 间距 6px，最小高 88px > dock 区 76px |
| 设计冲突 | 1280 下 `module_context`（右栏概览）仍展开，审计启发式要求 ≤1366 折叠 | `audit_gui_layout.py` | P7 设计明确保留 278px 右栏@1280（14 张 1280 生产截图均含右栏）；折叠会破坏设计还原 → 见第 5 节，不擅自改业务/设计 |

## 3. 修（Fix）

| 项 | 变更 | 文件 |
|---|---|---|
| P1 dashboard | 新增 `ElidedLabel`（省略号 + tooltip 全路径），替换 dashboard 右栏路径 `QLabel` | `src/protolink/ui/widgets/elided_label.py`（新增）、`main_window.py`、`widgets/__init__.py` |
| P1 serial | `FrameDetail` 复制按钮“复制原始帧”→“复制帧”(+tooltip)；`FrameDetailNav` padding 3px 8px→3px 5px；工具栏 `find_input` 96→80、`更早` 38px；预设名输入 96→72 | `serial_context.py`、`theme_qt.py`、`serial_panel.py` |
| P2 MetaLabel | `rx_meta.setMinimumWidth(90)`（保证 hint 不被压） | `serial_panel.py` |
| P2 StateView | 内边距 18→(12,6,12,6)，间距 6→3（密度提升，全共享原语受益） | `widgets/state_view.py` |
| 回归测试 | 新增 4 例：dashboard/serial × 1440/1280 右栏横向溢出 ≤8px；并让 `test_ui_main_window.py` 设 `QT_QPA_FONTDIR` 对齐生产字体 | `tests/test_ui_main_window.py` |

> 全部为 UI 布局/间距/文案变更；未改 service、协议语义或业务字段。

## 4. 验（Verify）

| 指标 | 修复后 |
|---|---|
| 全量 `pytest -q` | **468 passed**（464 + 4 新回归），0 failed |
| `compileall -q src` | OK |
| 交叉矩阵 60 组合 | **60/60 PASS，0 横向溢出** |
| 键盘可达 | 15/15 PASS |
| GUI 审计 @1440×900 | **clean（0 warn / 0 error）** |
| GUI 审计 @1280×800 | clean 模块 + packet_console；仅剩 1 条 `module_context_not_collapsed`（设计冲突，见第 5 节） |
| release-preflight（带 artifacts） | ready=true |

测试数据不得减少：468 ≥ 464 ✓；无 skip 换绿 ✓。

## 5. 设计冲突处理（允许停下情形 3 的记录）

`module_context_not_collapsed @1280` 是审计脚本对 ≤1366 宽度的启发式建议，与 v9/P7 设计**显式保留 278px 右栏@1280** 冲突。证据：`design/a-ultimate-v9/p7-production-shots/shots/*-1280x800.png`（14 张，均含右栏），以及设计规范 1440/1280 双断点。折叠右栏会降低信息密度、偏离封板设计，故**不擅自改**；已记录于 `docs/seal/DECISIONS.md` 待产品裁决。审计脚本阈值本身不做放宽（硬约束 5）。

## 6. 记（Record）

- 评分更新见 `audit/SCORECARD.md`；回归清单见 `audit/REGRESSIONS.md`。
- 状态更新：`docs/STATUS.md` 测试基线 468。
- 净改进：P1 横向溢出清零（6→0 FAIL）、P2 MetaLabel/StateView 清零、+4 测试。**有净改进，进入下一轮评估**。
