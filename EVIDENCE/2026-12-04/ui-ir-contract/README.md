# UI IR / V2 纵切证据 — 2026-12-04

任务卡：`TASKS/TASK-0003-ui-ir-contract.md`（`in_progress`）
范围：U0（部分）、U1、U2、U3 首轮红色基线、U3 第二轮收敛。

## 结论

- 原型 reference 与 fixture 已从真实视口提取，合同已从设计意图写，不再由生产代码反生成。
- 第一页 `serial_studio × normal × dark × 1440×900` 已从红色基线推进到 **structure 7/7 PASS**；screenshot SSIM 从 `0.15868` 提升到 `0.23877`，MAE 从 `13.358` 到 `13.297`。
- 仍未通过：`bounds` 0/8（max Δ 656.75px）、screenshot 远低于 `0.90 / 8.0`；gate 仍 `fail`，不能宣称 1:1。
- 逐页像素仍 **0/16**；1:1 门禁仍 **25/100**。本轮新增的是第一页结构打通与可见收敛，不是页面通过。
- 全量测试 **580 passed / 1 skipped，0 failed**；`check_core.py --json` 0 FAIL（1 个已知 WARN：根目录 `dist/`）；root audit **23/23 PASS**。
- 提交：`31355cf`（基础设施）、`ed4817a`（U3 代码/合同/证据）、`b177c06`（legacy 快照刷新）。

## 产物

| 产物 | 位置 | SHA256 / 关键值 |
|---|---|---|
| 规范合同 | `design/p8/contracts/normative/serial_studio.yaml` | 8 region / 8 state / 7 action；4 个 product_gap 已清除 |
| 页面 schema | `design/p8/contracts/normative/schema/page.schema.json` | draft 2020-12 |
| 报告 schema | `design/p8/contracts/normative/schema/alignment-report.schema.json` | v1 |
| reference | `design/p8/reference/serial_studio/1440x900.json` | `173e72a28bd4e9e922be2f39c6b38f723316944597e6fadbaa66f4dbc76232b1` |
| reference 截图 | `design/p8/reference/serial_studio/1440x900.png` | 1440×900 |
| fixture | `design/p8/fixtures/serial_studio.normal.json` | `b5d52a851814447babe43fd0c8c77689b6347cd11c07499f5e93307fb24d9d46` |
| 合同 lint | `contract-lint.json` | PASS；0 WARN |
| 首轮基线 | `alignment/serial_studio-normal-1440x900.json` | verdict `red_baseline`，SSIM 0.15868 / MAE 13.358 |
| U3 第二轮报告 | `u3-r2/serial_studio-normal-1440x900.json` | structure 7/7，bounds 0/8，SSIM 0.23877 / MAE 13.297 |
| U3 第二轮截图 | `u3-r2/serial_studio-normal-1440x900.png` | 1440×900 |
| U3 第二轮 Qt 树 | `u3-r2/serial_studio-normal-qt-tree.json` | 真实 offscreen 控件树 |
| 像素全量 | `pixel-summary.json` | 96/96 对，0 通过（本轮未重跑全量） |

## U3 第二轮九维结果

| 维度 | 结果 |
|---|---|
| structure | **7/7 required region 映射，missing=[]，product_gap=[]；PASS** |
| bounds | 0/8 通过；max Δ 656.75px（tolerance 2px）；页头/页签/链路条仍只有左侧 908px，reference 要求 1240px |
| type | 4 项检查，1 项 line-height 匹配；完整 type-role 映射未接 |
| color | 0 项可比较；palette 与 reference 背景未接 token |
| icons | 未接 icon map |
| states | endpoint 1/2（normal 通过，empty 未对）；业务可达仍 0/16 |
| interactions | 4/7 触发控件找到 |
| a11y | 4 项最小尺寸检查，0 个 accessible name；focus chain 未验 |
| screenshot | SSIM 0.23877、MAE 13.297；阈值 0.90 / 8.0，FAIL |

## 本轮实际改动

- `SerialStudioPanel`：页头 `P7PageHeader`、证据条 `P7EvidenceStrip`、6 行 fixture、4 行发送历史表、页内 Tab 置顶、发送台与历史卡进入 `收发记录` 页；`enable_page_chrome()` 控制宿主页 chrome。
- `SerialContextPanel`：右栏从“状态/帧详情”两个 Tab 改为运行状态/最近事件/选中帧三张常驻卡片；新增 `SerialRunSummary`、`SerialRailCard`。
- `ProtoLinkMainWindow`：serial 页隐藏全局 Hero，加入 `P7_HEADER_PAGES`；壳层外边距 0、侧栏 200、splitter 20、titlebar 47；fixture 环境变量只在显式设置时生效。
- `verify_page_alignment.py`：normal fixture 存在时自动设置 `PROTOLINK_FIXTURE_PAGE/PATH`。

## 复跑

```powershell
# 1. 合同 lint
.\.venv\Scripts\python.exe design\p8\verify\check_contracts.py

# 2. 从原型重取 reference / fixture（会覆盖同名文件）
.\.venv\Scripts\python.exe design\p8\verify\extract_set_a_reference.py --page serial_studio --state normal --theme dark --width 1440 --height 900

# 3. 九维对齐（当前预期退出 1）
.\.venv\Scripts\python.exe design\p8\verify\verify_page_alignment.py --page serial_studio --state normal --theme dark --width 1440 --height 900

# 4. 像素门单页（当前预期退出 1）
.\.venv\Scripts\python.exe design\p8\verify\audit_pixel_diff.py --page serial_studio --theme dark --size 1440x900

# 5. 全量像素报告（report-only 不阻断）
.\.venv\Scripts\python.exe design\p8\verify\audit_pixel_diff.py --report-only
```

## 已知边界

- 页头/页签/链路条仍在左侧 splitter 内，没有像 reference 一样跨主列 + 右栏；右栏起始 y 仍早约 95px。这是下一轮 U3b 的首要结构改动。
- 右栏卡片已常驻，但运行状态卡内容密度、事件行数、选中帧字段仍与 reference 有差异。
- `send_history` 已是 4 行表格，但真实发送只保留最近 4 条；重发按钮未实现。
- U0 只改了生成器输出和像素门退出码；根 `design/p8/contracts/*.yaml` 仍是 legacy，registry/root audit 仍引用它们。
- `empty/loading/waiting/processing/error/fault/paused/pressure` 只有合同声明或 `todo`，没有逐态 reference。
- 页面分母仍未拍板：当前沿用 15 个产品页 × 20 = 300 + `event_waveform` 独立 20；备选 16 × 20 = 320。
