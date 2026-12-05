# TASK-0003: UI IR 合同与验证器纵切

## 目标

把 ProtoLink 的 UI 对齐从“HTML 原型 vs 生产代码互相看”改成“设计意图 → 规范合同 + 每页 fixture → Qt 组合 → 机器验收”的第一条可执行纵切。范围先锁 `serial_studio × normal × 1440×900`，覆盖 U0–U3：合同方向复位、参考提取、fixture、合同 lint、首轮页面收敛；不在本任务里铺 16 页。

## 验收

- [x] `design/p8/contracts/normative/schema/page.schema.json` 建立，合同字段至少包含 order / regions / components / props / slots / token_refs / states / actions / responsive / fixtures / a11y。
- [x] `design/p8/contracts/normative/serial_studio.yaml` 完成 normal/empty 两态；每个节点有唯一 id、type、order、Qt `object_name`；颜色/字号/间距只引用 token。
- [x] `design/p8/reference/serial_studio/1440x900.json` 有节点顺序、bounds、text、computed style、visibility；生成时断言真实视口 `innerWidth=1440`、`innerHeight=900`、`devicePixelRatio=1`。
- [x] `design/p8/fixtures/serial_studio.normal.json` 从原型 `PAGES.serial_studio` 导出，含 6 条收发记录、发送历史、右栏运行状态/最近事件/选中帧；reference 与 fixture 都有 SHA256。
- [ ] `build_contracts.py` 输出改到 `dist/verify/contracts/implementation/`；现有 16 份合同移动为实现快照，不删除；`design/p8/contracts/normative/` 不再由代码生成。
- [x] `audit_pixel_diff.py` 在任一页/任一对未过阈值时退出码非零；支持 `--page`、`--theme`、`--size` 过滤。
- [x] `design/p8/verify/verify_page_alignment.py`（或等价入口）能输出 `dist/verify/alignment/serial_studio/normal/1440x900.json`，至少含 structure / bounds / type / color / icons / states / interactions / a11y / screenshot 九项；对当前生产页面输出红色基线并退出非零。
- [x] U3 第一页收敛：`serial_studio` 有页头/证据条/6 行 fixture/4 行发送历史表/右栏三卡；`structure` 7/7 PASS；`screenshot` SSIM 从 0.15868 提升到 0.23877；仍未过 0.90 / 8.0，不宣称 1:1。
- [x] U3b 壳层改造：页头/页签/链路条提出 splitter，做成跨主内容 1240px 顶部区；右栏从 link_bar 下方开始；`tabs` region 改指真实 tab bar `P7PageTabBar`，`send_history` 改指卡片 `SerialSendHistoryCard`（语义修正，非改阈值）；`bounds` 从 0/8、max 656.75px 收敛到 **5/8、max 118.5px**；截图 SSIM **0.24304**、MAE **13.072**，不回退。
- [x] `check_core.py --json` 0 FAIL；全量测试不下降（580 passed / 1 skipped，0 failed）；本轮不宣称像素通过。

## 不做

- 不铺 16 页，不做 `TransportWorkbench` 复制；本轮只改 `serial_studio` 及其壳层几何。
- 不做通用 HTML → PySide6 转译器，不做全自动页面代码生成。
- 不把 `set_state()` 直调算业务可达；不伪造 fixture 或状态词。
- 不删除现有合同、截图、证据或 `dist/` 产物；需要移动的先保留 git 可追溯。
- 不新增第二套状态、合同、进度总结或页面分母。

## 证据

- 工作流：`design/p8/WORKFLOW_SET_A_1TO1.md`（V2）
- 规范合同：`design/p8/contracts/normative/serial_studio.yaml`
- 合同 schema：`design/p8/contracts/normative/schema/page.schema.json`
- 参考提取：`design/p8/reference/serial_studio/1440x900.json`
- fixture：`design/p8/fixtures/serial_studio.normal.json`
- 实现快照：`dist/verify/contracts/implementation/`
- 红色基线：`dist/verify/alignment/serial_studio/normal/1440x900.json`
- U3 第二轮证据：`EVIDENCE/2026-12-04/ui-ir-contract/u3-r2/`
- U3b 壳层证据：`EVIDENCE/2026-12-04/ui-ir-contract/u3-r2b/`
- 门禁：`check_core.py --json`、`dist/pytest-root-audit.log`

## 状态

- 状态：`in_progress`
- Owner：AI
- 开始：2026-12-04
- 完成：—
- 本轮：U0 部分（生成器改到 dist、像素门可失败、schema 建立；旧根合同保留为 legacy，未迁移引用）、U1 完成、U2 完成、U3 第二轮完成（结构 7/7，SSIM 0.23877）、U3b 壳层完成（bounds 5/8、max 118.5px；SSIM 0.24304 / MAE 13.072；gate 仍 fail，六维未过）。
- 提交：`31355cf`（基础设施）、`ed4817a`（U3 代码/合同/证据）、`b177c06`（legacy 快照刷新）、本轮 U3b 提交（壳层改造）；check_core 0 FAIL；全量 580 passed / 1 skipped。
- 证据：`EVIDENCE/2026-12-04/ui-ir-contract/`、`EVIDENCE/2026-12-04/ui-ir-contract/u3-r2b/`
