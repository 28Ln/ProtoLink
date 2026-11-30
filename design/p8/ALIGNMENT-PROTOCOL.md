# 项目与原型对齐协议

> 回答一个问题：运行中的 ProtoLink 和原型稿，怎么从"各画各的"变成"同一页的两种渲染"。
> 适用：P8 Set A，以及以后每次页面改版。

## 1. 先把"真值"分开

对齐失败的根本原因，是双方都在争当唯一真值。拆成三个：

| 真值 | 来源 | 谁赢 |
|---|---|---|
| 功能真值 | 运行程序：`catalog.py`、service、snapshot、错误码 | 字段、状态词、业务能力，**程序赢** |
| 视觉真值 | v9 串口稿 + P7 四套母版 | 层级、布局、密度、视觉语言，**原型赢** |
| 尺寸真值 | 生产约束：默认 1480×920、最小 1180×760、主区 1440≈880px / 1280≈720px | 硬约束，**双方都让** |

冲突裁决顺序：

1. 业务字段/状态词冲突 → 程序赢，原型改。
2. 布局/层级冲突 → 原型赢，程序改。
3. 原型要求放不进 720px 主区 → 原型改，不许压缩生产表到 400px 以下。
4. 功能本身不存在（如设置界面） → 记产品 gap，不许用原型"补"出来。

## 2. 中间层：一份页面契约

原型和 Qt 都不再互相对照，而是各自实现同一份 `contracts/<page>.yaml`。契约是唯一的"应该长什么样"。

契约至少包含：

```yaml
page: tcp_client
name: TCP 客户端
family: B
contract_version: 1
source_commit: <git sha>
regions:      # 页头 / 链路条 / 主表 / 发送台 / 右栏 / 证据条 / Dock
  - {id: header, required: true}
states:       # normal-empty / normal-filled / loading / waiting / processing / error / fault / paused / pressure
overlays:     # 会话配置、导入导出、确认框、下拉展开、菜单
controls:     # 输入框、下拉、Tab、表格列、按钮
copy_source: src/protolink/catalog.py
sizes: [1440x900, 1280x800]
acceptance: {geometry_px: 2, delta_e: 2, structure: 0.90}
```

模板见 `design/p8/contracts/_TEMPLATE.yaml`。没有契约的页面，不允许开工。

## 3. 两条对齐路径，必须同时走

### A. 原型 → 项目（视觉落地）

1. 按契约改共享壳层，一次改完全局生效：hero 隐藏、页面 `PageHeader`、右栏 `context_widget`、Dock 高度、页面 Tab。
2. 页面只组合 P7 原语，不另写一套。串口已经验证过这条路。
3. 每页改完跑单测 + 截图，进入验收。

### B. 项目 → 原型（几何复刻）

1. offscreen 启动真实主窗口，dump 控件树：`class/objectName/geometry/text/font/palette`。
2. 用 geometry + `tokens.json` 生成 HTML，不靠目测描边。
3. Chrome 同尺寸截图，和 Qt 截图比对。

两条路径的产物必须落在同一状态：同一页、同一主题、同一尺寸、同一数据量。**空态比满态，永远对不上。**

## 4. 什么叫"对齐了"

一页只有同时满足下面四条，才允许标 `aligned`：

| 条件 | 阈值 |
|---|---|
| 契约齐全 | regions/states/overlays/controls 无空项 |
| 几何 | 关键容器与 geometry 偏差 ≤ 2px |
| 颜色 | 抽样点 ΔE ≤ 2 |
| 结构 | 降采样边缘相关 ≥ 0.90 |
| 追溯 | 记录 contract 版本 + 原型版本 + app commit + 截图 SHA256 |

缺一条就是"部分对齐"，按 `PROTOTYPE-COVERAGE-SPEC.md` 的 L0–L4 标级，不许写"基本一致"。

## 5. 施工顺序

先全局，后单页；先骨架，后状态；先一族，后下一族。

1. **壳层一次到位**：hero、页头、右栏宽度 300/278、Dock 34/132、页面 Tab 规则。
2. **串口冻结**：它是唯一 L2 基线，先把它的 20 项补到 L3，作为样板。
3. **dashboard**：A 族只有一页，先把"4 指标 + 最近会话 + 模块健康 + 吞吐"跑通。
4. **B 族 5 页**：tcp_client / tcp_server / udp / mqtt_client / mqtt_server，共用链路条 + 收发表 + 发送台。
5. **C 族 3 页**：modbus_rtu / modbus_tcp / register_monitor，共用请求组装 + 响应表 + 帧详情。
6. **D 族 5 页**：packet_inspector / automation / script / data_tools / network_tools，共用全宽表 + 详情 + 导出。

每页固定循环：契约 → 改 Qt → 采 geometry/截图 → 生成 HTML → diff → 修 → 冻结 → 下一页。一页不过，不进下一页。

## 6. 三类差距分别怎么处理

| 差距 | 处理方 | 做法 |
|---|---|---|
| 空态 vs 满数据 | 采集侧 | 用 service API 灌 demo 数据，只在采集脚本里开，不进默认运行 |
| 壳层不一致（LINK 顶栏 vs 面包屑） | 项目侧 | 二选一，写进契约；不允许两套并存 |
| 页面 Tab 缺失 | 项目侧 | 要么补 `QTabBar`，要么契约删掉 Tab，不能只画不实现 |
| 右栏 1280 展开 vs 折叠 | 产品决策 | 定一条规则，同时改审计启发式和设计稿 |
| 设置界面不存在 | 产品侧 | 先定义入口/字段/持久化，再谈原型 |
| 下拉/菜单展开态 | 原型侧 | 59 个下拉逐个出 open 态，不许只画闭合 |

## 7. 禁止事项

1. 拿旧截图当基准对齐。
2. 为对齐改 service 或协议语义。
3. 自造字段、假状态词、lorem ipsum。
4. 用 CSS 缩放冒充 1280 布局。
5. 只对齐 normal 态就宣布完成。
6. 用组件截图代替整窗状态。

## 8. 产出

`design/p8/contracts/*.yaml`、每页 `ALIGNMENT.md`（契约版本、diff 结果、gap）、`verify/<page>.json`、成对截图（Qt / HTML，同状态同尺寸）、`FROZEN.md`（已冻结页面清单）。
