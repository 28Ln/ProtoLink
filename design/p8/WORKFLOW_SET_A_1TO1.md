# ProtoLink Set A 1:1 对齐 Workflow（V2）

> 2026-12-04 修订。V1 的 W0–W3（基线、token、壳层）保留为已完成资产；W4–W8 的排序和“合同由代码生成”做法废止。
>
> 本文是当前唯一 UI 对齐执行工作流，不是进度看板；状态数字以 `docs/STATUS.md` 与 `STATE.json` 为准。
>
> 目标：把 `design/p8/set-a/index.html` 的设计意图，变成 PySide6 生产页面可机器验收的 1:1，而不是再做一套演示壳。

## 0. 当前硬事实

- 页面存在：16/16；页内 Tab：48/48；状态端点：96/96。
- 像素门：0/16 页、0/96 对通过；mean SSIM `0.21152`，mean MAE `11.939`；阈值 SSIM ≥ 0.90、MAE ≤ 8.0。
- `serial_studio`：SSIM `0.1876`、MAE `14.22`；`dashboard`：`0.1675` / `13.96`。
- 严格 20 项覆盖：60/300；组件状态矩阵：2/78；业务状态可达：0/16；布局几何门 72/72 clean。

这组数字说明：壳层、token、四视口不溢出已经做了；**页面级产品对齐还没有开始**。不能把 96/96 状态端点、72/72 几何、Dashboard demo 同源说成 1:1。

## 1. 根因

1. **HTML 是绘制结果，不是生产规格。** `div + class` 没有组件边界、props、slots、数据契约、状态机和平台语义；直接抄 CSS 只能得到“看起来像”的壳。
2. **合同方向反了。** `design/p8/contracts/build_contracts.py` 的 docstring 明确写的是 “Generate the 16 page contracts from the running code”。当前合同是**实现快照**，只能证明“代码和代码自己一致”，不能证明“原型要求什么”。这是 16/16 合同与 0/16 像素可以同时存在的根本原因。
3. **normal 态数据不同源。** 原型 normal 是满数据，生产 normal 是空数据；只有 Dashboard 有一份 demo fixture。空表对满表，像素比较没有意义。
4. **像素门只报告、不阻断。** `audit_pixel_diff.py` 在像素未过时仍可返回 0；页面可以一直红着通过其他门禁。
5. **验证只到壳层。** 现在验的是外框尺寸、状态端点、页面可切换；没有逐页验结构顺序、bounds、字号角色、颜色 token、图标映射、状态转换和交互。

## 2. 真值层级

| 层 | 来源 | 规则 |
|---|---|---|
| 设计意图 | `design/p8/set-a/index.html`、`SET-A-SPEC.md`、145 张截图 | 布局、层级、密度、视觉语言，原型赢；原型与规格冲突时先裁决并改合同 |
| 业务能力 | `catalog.py`、service、snapshot、错误码 | 字段、状态词、能力边界，程序赢；原型不得自造 |
| 规范合同 | `design/p8/contracts/normative/*.yaml` | 唯一“应该长什么样”；从设计意图 author，不从生产代码反向生成 |
| 实现快照 | `dist/verify/contracts/implementation/*.yaml` | 只描述当前代码，不用于验收 |
| 证据 | `dist/verify/alignment/<page>/<state>/<size>.json` | 截图、bounds、断言、哈希；只增不改 |

冲突裁决顺序：

1. 业务字段/状态词冲突 → 程序赢，原型改。
2. 布局/层级冲突 → 原型赢，程序改。
3. 原型要求放不进生产最小视口 → 原型改，合同记录例外。
4. 功能本身不存在 → 记 `product_gap`，不许用原型补功能。

## 3. 目标架构

```mermaid
flowchart LR
  A[HTML 原型 + SET-A-SPEC] --> B[参考提取 reference.json]
  C[tokens.json + pages.json] --> D[规范合同 normative/*.yaml]
  B --> D
  E[每页 fixture] --> D
  D --> F[Qt 页面组合 / 共享控件]
  F --> G[Qt adapter: 控件树 + geometry + font + palette]
  B --> H[Verifier]
  E --> H
  G --> H
  H --> I[alignment-report.json]
  I --> J{8 维门禁}
  J -->|PASS| K[冻结 / 复制下一页]
  J -->|FAIL| F
```

不做的事：

- 不做通用 HTML → PySide6 转译器。
- 不做“合同生成页面”的全自动代码生成。
- 不把 HTML、QSS、合同三份手工同步。
- 不把像素 diff 当成唯一验收。

做的是：

- **窄 UI IR/规范合同**：只描述 ProtoLink 的页面结构、组件、props、slots、token 引用、状态、动作、响应式和 fixture。
- **Qt adapter/verifier**：把真实控件树、geometry、字体、颜色、可见性、状态和交互 dump 出来，对合同做断言。
- **复杂页面手写**：合同负责约束和验收，不负责生成不可维护的 Qt 代码。
- **重复家族抽共享控件**：先 `serial_studio`，再抽 `TransportWorkbench` 复制到 TCP/UDP/MQTT。

## 4. 工作流总览

| 阶段 | 目标 | 主要产物 | 门禁 |
|---|---|---|---|
| U0 | 真值复位、门禁变红 | 规范合同目录、实现快照目录、可失败的像素门 | G-U0 |
| U1 | `serial_studio` 参考提取 | reference JSON、normal fixture | G-U1 |
| U2 | 规范合同与合同 lint | `normative/serial_studio.yaml`、schema | G-U2 |
| U3 | Qt 页面组合与首轮对齐 | 页面代码、alignment report、截图 | G-U3 |
| U4 | 状态、视口、交互 | 6 态证据、1280/1180、焦点链 | G-U4 |
| U5 | 传输族复制 | `TransportWorkbench` + 5 页 | G-U5 |
| U6 | 其他页面族 | Dashboard、Modbus、证据、自动化族 | G-U6 |
| U7 | 浮层、可达性、功能 E2E | modal/drawer/dropdown、业务路径 | G-U7 |
| U8 | 全量收口 | 16/16 页、全量测试、文档 | G-U8 |

**总规则：一页不过，不进下一页；一个状态只有 `set_state()` 不算业务可达。**

## 5. U0：真值复位与门禁

不改 UI，只改生成方向和验收工具。

- U0-01 把 `build_contracts.py` 的输出改到 `dist/verify/contracts/implementation/`；`design/p8/contracts/normative/` 只放从设计意图写的合同。
- U0-02 现有 16 份合同移动到 `implementation/` 作为快照保留，不删除；git 历史可追溯。
- U0-03 `audit_pixel_diff.py`：任一页/任一对未过阈值时返回非零；增加 `--page`、`--theme`、`--size` 过滤。
- U0-04 建 `alignment-report` JSON schema；固定字段：structure / bounds / type / color / icons / states / interactions / a11y / screenshot。
- U0-05 复跑基线：16 页 × 2 主题 × 3 视口，记录 0/16、60/300、2/78、0/16 不变；不修改 UI。

**G-U0**

- 当前 0/16 可复现；
- 像素门在失败时退出码非零；
- `normative/` 与 `implementation/` 不再混用；
- 本轮无 UI 改动。

## 6. U1：`serial_studio` 参考提取

选 `serial_studio × normal × 1440×900` 作为第一条纵切。它是核心链路、像素最差（0.1876），且能抽出传输族共享工作台。

- U1-01 用真实浏览器视口截取 `serial_studio?state=normal&theme=dark&w=1440`，断言 `innerWidth=1440`、`innerHeight=900`、`devicePixelRatio=1`；不能用 `--window-size` 截图裁切代替视口。
- U1-02 从原型 `PAGES.serial_studio` 导出 6 条收发记录、发送历史、右栏运行状态/最近事件/选中帧，写入 `design/p8/fixtures/serial_studio.normal.json`。
- U1-03 生成 `design/p8/reference/serial_studio/1440x900.json`：节点 id、order、type、text、bounds、computed style、visibility、icon。
- U1-04 人工对照 `design/p8/set-a/shots/serial_studio-dark-1440.png` 与 `SET-A-SPEC.md`；原型与规格冲突先记入合同，不直接生成代码。

**G-U1**

- reference JSON 与 fixture JSON 都有 SHA256；
- 节点顺序能对应原型：页头 → 链路条 → Tabs → 收发记录 → 发送台 → 发送历史 → 右栏 → 证据条；
- fixture 的 6 条记录与原型截图一致；
- 不使用旧生产截图作为参考真值。

## 7. U2：规范合同与 fixture

`design/p8/contracts/normative/serial_studio.yaml` 至少包含：

- `schema: protolink.ui-contract/v2`
- `page` / `name` / `family`
- `canvas: {base: [1440, 900], unit: px, dpr: 1.0}`
- `order[]`：页面区块顺序
- `regions[]`：每个区块的 required / component / object_name / slot
- `components`：type、props、slots、token_refs
- `states`：`normal`、`empty` 先写；`loading`、`waiting`、`error`、`fault` 声明并标 `todo`
- `actions`：动作 ID、触发控件、预期状态转换
- `responsive`：1440/1280/1180 的不变量，不写 CSS 断点
- `fixtures`：每态 fixture id
- `a11y`：焦点顺序、最小点击区、可读名称

合同 lint 必须检查：

- 每个节点有唯一 id、type、order、Qt `object_name`；
- 每个状态有 fixture 或明确 `todo`；
- 每个 action 有触发控件和可观察结果；
- 没有 `generated_at`、`source_commit` 指向生产代码的字段；
- 合同里的颜色/字号/间距只能引用 token，不写裸 hex。

**G-U2**

- schema 校验通过；
- `serial_studio` 的 normal/empty 合同字段齐全；
- 每个 region 都能映射到真实 Qt 控件或明确 `product_gap`；
- 合同不是从代码生成的。

## 8. U3：Qt 页面组合与首轮对齐

- U3-01 增加通用 fixture 加载入口：`PROTOLINK_FIXTURE_PAGE=serial_studio` 或扩展现有 `PROTOLINK_DEMO`；只在演示/验证模式生效，不写入生产默认路径。
- U3-02 按合同组合页面：页头、链路条、Tabs、收发记录表、发送台、发送历史、右栏、证据条；复用现有 `SerialStudioPanel`、`ReceiveLogView`、`TxConsole`、`SerialContextPanel`，不另写一套。
- U3-03 给合同要求的容器补稳定 `objectName`；不靠 `findChildren` 顺序猜组件。
- U3-04 写 `verify_page_alignment.py`：
  - dump Qt 控件树：class / objectName / geometry / text / font / palette / visible；
  - 对比合同 order、required、bounds；
  - 检查字号角色、颜色 token、图标映射；
  - 截取同视口、同主题、同 fixture 的 PNG；
  - 输出 `dist/verify/alignment/serial_studio/normal/1440x900.json`。
- U3-05 像素 diff 放在第四层，不替代结构、bounds、字号、颜色、图标断言。

**G-U3**

- 结构顺序 100%，missing/extra 为 0；
- 关键 bounds 偏差 ≤ 2px；
- 字号角色 100% 命中 token；
- 硬编码 hex 为 0；
- 图标映射 100%；
- SSIM ≥ 0.90、MAE ≤ 8（同 fixture、同主题、同视口）；
- 任何一项失败，U3 不通过，不进入 U4。

## 9. U4：状态、视口、交互

- U4-01 `empty` 用真实空数据路径；`loading` / `waiting` / `error` / `fault` 由 service 或测试钩子触发；测试钩子必须标 `test_only`，不能算业务可达。
- U4-02 1280×800、1180×760 重跑同一合同；只允许合同里写明的响应式差异。
- U4-03 验证键盘焦点链：Tab 顺序、Esc 关闭、焦点回退、主操作可见。
- U4-04 验证关键动作：打开配置、扫描端口、发送、暂停、复制诊断、切换 Tab；每个动作有 before/after 状态断言。
- U4-05 生成 6 态 × 3 视口的矩阵；缺一态就是未完成。

**G-U4**

- `serial_studio` 6/6 状态有证据；至少 normal/empty 是业务路径，其余有明确触发方式；
- 3/3 视口无裁切、无页面级横向溢出；
- 关键动作全部有交互断言；
- 页面冻结，登记 `FROZEN.md`。

## 10. U5：传输族复制

- U5-01 从 `serial_studio` 抽出 `TransportWorkbench`：Tabs、收发表、发送台、发送历史、右栏、证据条、fixture 注入点。
- U5-02 参数化：Tab 文案、表格列、发送能力、右栏卡片、fixture id。
- U5-03 复制到 `tcp_client`、`tcp_server`、`udp_lab`、`mqtt_client`、`mqtt_server`；每页只允许改参数和业务能力，不允许复制布局代码。
- U5-04 每页独立跑 U3/U4 门禁，不允许用一组平均分代替单页失败。

**G-U5**

- 6/6 传输页 normal 通过；
- 6/6 传输页至少 normal/empty 通过；
- 每页 3 视口通过；
- 共享控件测试通过，页面无重复布局 hack。

## 11. U6：其他页面族

按页面族推进，不按 16 页平铺：

| 族 | 页面 | 样板 |
|---|---|---|
| A 总览 | dashboard | dashboard |
| C 协议 | modbus_rtu_lab、modbus_tcp_lab、register_monitor | modbus_rtu_lab |
| D 证据/表格 | packet_inspector、event_waveform、data_tools、network_tools | packet_inspector |
| E 自动化 | automation_rules、script_console | automation_rules |

每个族先做一页到 U4，再参数化复制。**Dashboard 不再是前置；它属于 A 族，在传输纵切之后做。**

**G-U6**

- 16/16 页 normal 通过；
- 每族样板页 6 态通过；
- 页面族共享控件有测试；
- 严格 20 项覆盖按 `PROTOTYPE-COVERAGE-SPEC.md` 的冻结分母报，不另造分母。

## 12. U7：浮层、可达性、功能 E2E

- 11 类 modal、1 个 drawer、帮助面板、2 个自定义下拉、11 个原生 select；
- 每个浮层有 default / empty / loading / error / disabled / focus 状态；
- 键盘焦点无死点，Esc/遮罩/焦点回退可用；
- loading/error 必须由真实业务路径触发，或明确降级为 `test_only`；
- 功能 E2E 与视觉验收分列；没有真实设备就写“未验”，不拿模拟结果冒充真机。

**G-U7**

- 浮层矩阵 100% 有截图/交互证据；
- 关键业务路径有 before/after 断言；
- `business_reachable` 与 `endpoint_render` 两个数字并列；
- 无死焦点、无不可关闭浮层。

## 13. U8：全量收口

- 16 页 × 2 主题 × 3 视口截图；
- 16/16 页通过 8 维门禁；
- 48/48 Tab 可切换且不塌陷；
- 78/78 组件状态有证据，或明确 exception；
- 严格 20 项按冻结分母全部通过；
- 全量 pytest、`compileall`、`check_core.py`、根审计、治理检查全过；
- `docs/STATUS.md`、`STATE.json`、`HANDOFF.md`、`TASKS/` 同步；
- 没有“平均分”“结构 1:1”“demo 同源”冒充像素通过。

**G-U8**

- 16/16 页像素门通过；
- 6 态业务可达口径明确；
- 浮层/下拉/键盘覆盖完成；
- 全量测试与证据一致；
- 文档不再出现互相冲突的百分比。

## 14. 验收报告格式

每个 `page × state × viewport` 一行，不允许只报一个总分：

```json
{
  "page": "serial_studio",
  "state": "normal",
  "viewport": {"w": 1440, "h": 900, "dpr": 1.0, "theme": "dark"},
  "contract": "normative/serial_studio.yaml@sha256",
  "fixture": "serial_studio.normal@sha256",
  "structure": {"order": 9, "missing": 0, "extra": 0},
  "bounds": {"checked": 12, "max_delta_px": 1.5},
  "type": {"roles": 8, "mismatch": 0},
  "color": {"tokens": 29, "hardcoded_hex": 0},
  "icons": {"used": 4, "mapped": 4},
  "states": {"declared": 6, "business_reachable": 2},
  "interactions": {"checked": 8, "passed": 8},
  "a11y": {"min_target_px": 32, "focus_order": true},
  "screenshot": {"ssim": 0.91, "mae": 7.2}
}
```

像素只是最后一项；前面任何一项失败，`aligned` 都为 false。

## 15. 命令与产物

现成基线：

```powershell
.\.venv\Scripts\python.exe design/p8/verify/audit_pages.py
.\.venv\Scripts\python.exe design/p8/verify/audit_pixel_diff.py
```

U1/U3 新增工具（待实现）：

```powershell
.\.venv\Scripts\python.exe design/p8/verify/extract_set_a_reference.py --page serial_studio --size 1440x900
.\.venv\Scripts\python.exe design/p8/verify/verify_page_alignment.py --page serial_studio --state normal --size 1440x900
```

目标目录：

```text
design/p8/contracts/normative/
  schema/page.schema.json
  serial_studio.yaml
design/p8/reference/serial_studio/1440x900.json
design/p8/fixtures/serial_studio.normal.json
dist/verify/contracts/implementation/*.yaml
dist/verify/alignment/serial_studio/normal/1440x900.json
dist/verify/alignment/serial_studio/normal/1440x900.png
```

## 16. 能自动 / 不能自动

| 能自动 | 必须手写或人工裁决 |
|---|---|
| 合同 schema/lint、fixture 哈希 | 页面结构怎么组合、哪些区块必须保留 |
| Qt 控件树/geometry/font/palette dump | 复杂交互、线程、事件循环、业务状态触发 |
| 结构 order、required、bounds 断言 | 原型与规格冲突的裁决 |
| token/硬编码 hex/图标映射扫描 | 平台可访问性决策（焦点顺序、可读名称） |
| 同画布截图与 SSIM/MAE | 视觉质量的人工复核 |
| 状态端点与交互断言 | 真机/HIL/弱网/长稳验证 |

通用 HTML → 任意项目语言的转换器目前不存在；本项目也不做。可迁移的是“设计意图合同 + 目标平台 adapter + 机器验收”，不是某个厂商的生成器。

## 17. 完成定义

只有同时满足以下条件，才允许说“Set A 1:1 完成”：

- 16/16 页通过 8 维门禁；
- 48/48 Tab 通过；
- 6 态业务可达口径明确，`test_only` 不计入；
- 78/78 组件状态有证据或 exception；
- 浮层/下拉/键盘覆盖完成；
- 3 视口 × 2 主题无裁切、无页面级溢出；
- 严格 20 项按冻结分母全过；
- 全量测试、编译、`check_core.py`、根审计、治理检查全过；
- 文档与证据一致，无“壳层通过 = 页面完成”。

## 18. 立即执行

1. U0：把合同生成方向复位，像素门改为可失败。
2. U1：做 `serial_studio × normal × 1440×900` 的 reference + fixture。
3. U2：写 `normative/serial_studio.yaml` 与 lint。
4. U3：按合同组合页面，出第一份红色/绿色 alignment report。

当前任务卡：`TASKS/TASK-0003-ui-ir-contract.md`（覆盖 U0–U2）。
