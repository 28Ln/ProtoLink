# 回归清单 · REGRESSIONS

> 记录每轮 RSI 修复的回归风险、覆盖方式与验证结果。

## R1 · 2026-11-30（round-1）

| ID | 修复 | 回归风险 | 覆盖 | 结果 |
|---|---|---|---|---|
| R1-01 | dashboard 右栏路径改用 `ElidedLabel` | 路径显示被截断；tooltip 需保留完整路径 | `ElidedLabel` 保留 `full_text`+tooltip；`test_context_rail_has_no_horizontal_overflow[dashboard]` | 通过 |
| R1-02 | serial `FrameDetail` 复制按钮文案“复制原始帧”→“复制帧” | 按钮语义可读性 | 保留 tooltip“复制选中帧的原始 HEX”；`test_ui_serial_context.py` 断言 `copy_button.isEnabled()` 不受影响 | 通过 |
| R1-03 | `FrameDetailNav` padding 收紧、工具栏 `find_input`/`更早`/预设名宽度调整 | 输入可点区域变小、按钮文字截断 | 目视 + 无横向溢出；`test_ui_serial_panel.py` 全通过（含预设保存/删除点按） | 通过 |
| R1-04 | `rx_meta.setMinimumWidth(90)` | 1280 工具栏更挤 → 可能溢出 | `capture_cross_matrix` serial 1280 横向溢出=0；`audit_gui_layout@1280` serial clean | 通过 |
| R1-05 | `StateView` 内边距 18→(12,6,12,6)/间距 3 | 空/等待/故障态视觉密度变化 | `test_ui_state_primitives.py`、`test_ui_p7_primitives.py` 全通过；空态截图复核无文字裁切 | 通过 |
| R1-06 | `test_ui_main_window.py` 设 `QT_QPA_FONTDIR` | 其他 UI 测试环境一致性 | 全量 468 passed | 通过 |

## 已知非回归项（设计冲突，未修改）

| ID | 现象 | 结论 |
|---|---|---|
| R1-X1 | `audit_gui_layout@1280` 报 `module_context_not_collapsed` | 设计在 1280 保留右栏（14 张 1280 生产截图证明），不折叠。记 `DECISIONS.md`，待产品裁决。非缺陷。 |
| R1-X2 | `audit_gui_layout@1180/1366/1480` 报 packet_console 空态垂直挤压 | 这三个分辨率非主目标（主目标 1440/1280）；已在 1440/1280 修复为 clean。1180 为最小允许窗（`setMinimumSize(1180,760)`），极端窄窗下空态仍可能紧；登记为 P2 观察项。 |

## 覆盖率说明

- 468 测试 = 464 基线 + 4 新增回归；无删除、无 skip。
- 每轮修复后必须重跑：全量 pytest + 受影响矩阵项 + `compileall`。
