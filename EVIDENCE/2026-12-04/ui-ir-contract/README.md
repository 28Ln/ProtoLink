# UI IR / V2 纵切证据 — 2026-12-04

任务卡：`TASKS/TASK-0003-ui-ir-contract.md`（`in_progress`）
范围：U0（部分）、U1、U2、U3 红色基线；不改生产 UI 代码。

## 结论

- 原型 reference 与 fixture 已从真实视口提取，合同已从设计意图写，不再由生产代码反生成。
- 第一页 `serial_studio × normal × dark × 1440×900` 的九维报告已生成，结论是 **红色基线**，不是对齐通过。
- 逐页像素仍 **0/16**；全量 96 对 mean SSIM **0.21152**、MAE **11.939**。
- 1:1 门禁仍 **25/100**；本轮新增的是可执行基础设施与第一页的失败证据，不是新的页面通过。
- 全量测试 **579 passed / 97 files，0 failed**；`check_core.py --json` 0 FAIL（1 个已知 WARN：根目录 `dist/`）；root audit **23/23 PASS**。
- 提交：`31355cf`。

## 产物

| 产物 | 位置 | SHA256 / 关键值 |
|---|---|---|
| 规范合同 | `design/p8/contracts/normative/serial_studio.yaml` | 8 region / 8 state / 7 action |
| 页面 schema | `design/p8/contracts/normative/schema/page.schema.json` | draft 2020-12 |
| 报告 schema | `design/p8/contracts/normative/schema/alignment-report.schema.json` | v1 |
| reference | `design/p8/reference/serial_studio/1440x900.json` | `173e72a28bd4e9e922be2f39c6b38f723316944597e6fadbaa66f4dbc76232b1` |
| reference 截图 | `design/p8/reference/serial_studio/1440x900.png` | 1440×900 |
| fixture | `design/p8/fixtures/serial_studio.normal.json` | `b5d52a851814447babe43fd0c8c77689b6347cd11c07499f5e93307fb24d9d46` |
| 合同 lint | `contract-lint.json` | PASS；1 WARN：`page_header` 是 product_gap |
| 对齐报告 | `alignment/serial_studio-normal-1440x900.json` | verdict `red_baseline`，gate `fail` |
| 对齐截图 | `alignment/serial_studio-normal-1440x900.png` | 1440×900 |
| Qt 控件树 | `alignment/serial_studio-normal-qt-tree.json` | 真实 offscreen 控件树 |
| 像素全量 | `pixel-summary.json` | 96/96 对，0 通过 |

## 九维红色基线

| 维度 | 结果 |
|---|---|
| structure | 6/7 required region 映射；缺 `page_header`；`page_header` 为 product_gap |
| bounds | 0/4 通过；max Δ 541.75px（tolerance 2px） |
| type | 4 项检查，1 项 line-height 匹配；完整 type-role 映射未接 |
| color | 0 项可比较；palette 与 reference 背景未接 token |
| icons | 未接 icon map |
| states | endpoint 1/2（normal 通过，empty 未对）；业务可达仍 0/16 |
| interactions | 4/7 触发控件找到 |
| a11y | 4 项最小尺寸检查，0 个 accessible name；focus chain 未验 |
| screenshot | SSIM 0.15868、MAE 13.358；阈值 0.90 / 8.0，FAIL |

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

- 本轮没有修改 `src/protolink/ui`，生产页仍是空数据、无 `P7PageHeader`、右栏不是三张常驻卡片。
- U0 只改了生成器输出和像素门退出码；根 `design/p8/contracts/*.yaml` 仍是 legacy，registry/root audit 仍引用它们。
- `empty/loading/waiting/processing/error/fault/paused/pressure` 只有合同声明或 `todo`，没有逐态 reference。
- 页面分母仍未拍板：当前沿用 15 个产品页 × 20 = 300 + `event_waveform` 独立 20；备选 16 × 20 = 320。
