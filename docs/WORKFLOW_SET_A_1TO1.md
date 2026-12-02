# ProtoLink Set A 1:1 全量对齐 Workflow

> 目标：把生产 Qt UI 按 `design/p8/set-a/index.html` 做到可验证的 1:1，而不是“结构像”“壳层尺寸对”。
>
> 本文是执行工作流，不是工期计划。只按阶段门禁和实际产物推进，不做人天估算。
>
> **当前状态（本轮实际推进）：W0 通过，W1 通过，W2 组件基线已生成但状态矩阵未完成，W3 壳层门禁在 1440/1180/1920 通过，W4 Dashboard 结构已重建但像素门未通过。W5–W8 未开始。按门禁总进度 25%。**
>
> 已完成：门禁脚本现在会在 error>0 时非零退出，并新增指标卡拉伸、侧栏溢出、标题栏越界、Dock 浮钮、帮助抽屉宽度断言；Set A token 24 项全覆盖；组件画廊暗/亮落盘；侧栏/右栏宽度按参考 CSS 的 200/182/220/176 与 300/278/360/238 对齐；Dashboard 增加 24h 图、最近会话、模块健康、风险表、事件波形与运行状态。
>
> 未完成：W2 的 17 类组件全状态矩阵；W4 Dashboard 像素门仍 0/6；W5 其余 15 页逐页布局未开始；W6 弹框/下拉/6 状态业务可达性未补；W7/W8 最终回归和交付未做。当前像素门 mean SSIM 0.22187、MAE 11.659，0/16 页通过；这不是可交付的 1:1。

## 0. 当前基线

- 项目根：`C:\Users\Administrator\Desktop\ProtoLink`
- 当前 HEAD：`29f8b7c P8 closeout: 96/96 states, geometry gate, pixel baselines`
- 参考原型：`design/p8/set-a/index.html`
- 参考截图：`design/p8/set-a/shots/`，148 张
- 参考资源包：`src/protolink/ui/assets/set-a/`
- 参考资源 zip：`dist/protolink-set-a-reference-assets.zip`
- 审计报告：`docs/audit/GUI-AUDIT.md`
- 已知缺陷：P0 4 条、P1 7 条、P2 12 条
- 当前像素门：0/16 页通过，mean SSIM 0.22187，MAE 11.659（较起点 0.19502 / 13.065 有提升，但仍未过 0.90 / 8）
- 当前布局门：1440/1180/1920 为 clean；1280 待复跑
- 当前关键 UI 测试：24 passed（main_window / page_primitives / packet_console）
- 当前“96/96 状态”：loading / error 两类 0/16 有业务触发路径

### 0.1 不得再使用的口径

| 禁止说法 | 原因 |
|---|---|
| “96/96 几何门 = 对齐” | 只测 sidebar/titlebar/rail/dock/splitter 五个外框数字，96 张只有 3 种 shell |
| “96/96 状态 = 业务完整” | loading/error 仅审计脚本直调，业务不可达 |
| “1:1 61% = 基本对齐” | 像素项 35 分得分为 0，逐页像素门 0/16 |
| “原型 100% = 生产实现完整” | 原型完整度是设计交付物口径，不是生产 UI 质量 |

### 0.2 当前参考资源事实

Set A 没有外链图片、外链字体、独立图标文件：

- `<img>`：0
- `url(...)` 素材：0
- `@font-face`：0
- 页面图标：16 个 Unicode 文本字符
- 波形：1 个动态 inline SVG
- 字体：Windows 系统字体 Segoe UI / Microsoft YaHei / Cascadia Mono / Consolas

因此“素材对齐”指：CSS 令牌、组件规则、文本图标、SVG 波形、截图基准和页面元数据的对齐，不是下载图片。

## 1. 工作流总览

| 阶段 | 内容 | 门禁 | 权重 |
|---|---|---|---:|
| W0 | 基线冻结、门禁变红、资源包入库 | G0 | 5% |
| W1 | 设计令牌与字体/间距/圆角对齐 | G1 | 10% |
| W2 | 基础组件库对齐 | G2 | 15% |
| W3 | 应用壳层与响应式对齐 | G3 | 10% |
| W4 | Dashboard 单页 1:1 试点 | G4 | 15% |
| W5 | 其余 15 页逐页对齐 | G5 | 30% |
| W6 | 弹框/下拉/6 状态与业务可达性 | G6 | 10% |
| W7 | 门禁、证据、回归 | G7 | 3% |
| W8 | 最终验收、提交、推送 | G8 | 2% |

进度只按门禁计算：门禁未过，阶段百分比不增加。页面数量、截图数量、测试数量都只能作为证据，不能替代门禁。

## 2. W0：基线冻结与门禁变红

### 任务

- W0-01 建分支 `ui/set-a-alignment`，工作区改动分组提交：
  - 资源抽取脚本与资源包
  - 首屏 P0 临时修复
  - 审计报告 `docs/audit/` 单独提交或保留为证据分支
- W0-02 将 `src/protolink/ui/assets/set-a/` 纳入版本控制，确认 `manifest.json` 的源哈希与 16 页/48 Tab/16 图标/148 截图计数。
- W0-03 修复 `scripts/audit_gui_layout.py`：
  - `main()` 在 `error > 0` 时返回非零；
  - 增加内容区断言，不再只比 shell 五元组；
  - 增加 1920×1080 视口；
  - 输出逐页、逐视口的断言明细。
- W0-04 重新采集基线：
  - 16 页 × 4 视口 × 2 主题；
  - 暗/亮、1440/1280/1180/1920；
  - 记录当前 P0/P1 为红色，不允许“全绿”。

### 门禁 G0

- 现有 P0 4 条在门禁中至少触发 4 个 error；
- 门禁进程退出码非零；
- 资源包文件齐全，`manifest.json` 可复核；
- 基线截图与 JSON 入库；
- 没有“96/96 PASS”式聚合结论。

## 3. W1：设计令牌对齐

### 任务

- W1-01 建 `src/protolink/ui/design_tokens.py`（或 `theme_tokens.py`），从 `assets/set-a/tokens.json` 读取/映射，禁止面板里散落 hex。
- W1-02 颜色映射：
  - `bg / panel / panel2 / line / text / muted / dim`
  - `gold / gold2 / green / red / blue / violet`
  - 暗/亮两套必须逐项对应 Set A。
- W1-03 字体与字号：
  - 正文 13px；H1 21px；H2 18px；卡片标题 11.5px；辅助 10.5px；mono 10.5px。
  - 最多 8 档字号；禁止当前 17 档 QSS 字面量。
- W1-04 间距与圆角：
  - 间距模数 4/8/12/16；卡片 8px；按钮 6px；输入 5px；弹框 10px。
  - 用 token 常量替换 257 处非模数散值。
- W1-05 阴影/渐变：
  - 弹框、popover、drawer 按原型加 `QGraphicsDropShadowEffect`；
  - 波形/卡片渐变按原型 CSS 实现；无法实现时登记 exception，不得静默省略。
- W1-06 生成 token 覆盖报告：`design/p8/verify/set-a-tokens.json`。

### 门禁 G1

- token 覆盖率 100%，未映射项为 0；
- QSS 与 panel 代码中不再出现未登记 hex；
- 字号档位 ≤8，间距非模数散值 = 0（允许清单外）；
- 暗/亮 token 对照表逐项通过；
- 组件样例截图与 Set A 对照，差异项有明确 exception 记录。

## 4. W2：基础组件库对齐

### 组件清单

| 组件 | 生产对象 | 参考原型 |
|---|---|---|
| 品牌标识 | `TitleBarMark` / `logo-pl.svg` | `.brand .mark` |
| 导航项 | `ModuleList` delegate | `.nav-item` |
| 页面头 | `PageHeader` | `.pagehead` |
| Tab | `PageTabs` | `.tabs` / `.tab` |
| 卡片 | `Panel` / `WorkspaceCard` | `.card` / `.card-h` / `.card-b` |
| 指标卡 | `MetricCell` | `.metric` |
| 表格 | `RecordTable` | `table` / `th` / `td` |
| 标签 | `StateChip` / tag | `.chip` / `.tag` |
| 按钮 | `P7PageAction` / `QPushButton` | `.btn` / `.iconbtn` |
| 输入/下拉 | `QLineEdit` / `QComboBox` | `.field input/select` |
| 弹框 | `QDialog` | `.modal` |
| 抽屉 | `HelpDrawer` / extensions | `.drawer` |
| Toast | `Toast` | `.toast` |
| 状态点 | `P7LinkDot` | `.dot` |
| 滚动条 | QScrollBar QSS | 原型滚动条 |
| 空态 | `EmptyState` | `.empty` |
| 波形 | `EventWaveformPanel` | `.wave-svg` |

### 任务

- W2-01 先做组件画廊 `design/p8/verify/components-set-a/`，每个组件暗/亮、默认/hover/disabled/selected/error。
- W2-02 组件尺寸与内边距按原型 CSS 对齐，不按现有 QSS 猜测。
- W2-03 组件状态必须可由真实属性驱动，不能只在截图脚本里 setProperty。
- W2-04 每个组件至少 1 组参考截图 + 1 组生产截图 + 差异记录。

### 门禁 G2

- 上表 17 类组件全部有生产实现或明确 exception；
- 组件截图 17×2 主题完成；
- 尺寸差 ≤2px，颜色差在 token 允许范围内；
- 组件状态不只默认态；
- 组件库测试通过，禁止面板内联重复 QSS。

## 5. W3：应用壳层对齐

### 任务

- W3-01 标题栏：38px，`PL` 标识、品牌、上下文、LINK/MEM、主题/动效、窗口按钮；所有子控件在 38px 内。
- W3-02 侧栏：200px @1440、182px @1280/1180；16 项全部可见；分组眉、图标、计数、选中态按原型。
- W3-03 内容网格：主区 + 右栏 300/278/360；间距 10/8；页面头 padding 12/16；卡片 padding 8/10。
- W3-04 底部 Dock：32px 紧凑态；无残留浮动按钮；不遮侧栏/状态栏。
- W3-05 状态栏：workspace / 本地优先 / 原始字节保留 / MEM / 版本；字号 9.5px mono。
- W3-06 1920 宽屏：右栏 360，主区不无限拉伸；内容最大宽或网格策略明确。

### 门禁 G3

- 4 视口 × 2 主题，壳层截图完成；
- 侧栏 1440 下 16/16 项可见，无纵向滚动条；
- 标题栏无子控件越界；
- 无外部浮窗造成的截图误报（截图前清理屏幕浮层）；
- 壳层几何 + 视觉双通过，不只是五元组。

## 6. W4：Dashboard 单页 1:1 试点

### 任务

- W4-01 按 Set A dashboard 重建首屏：
  - 4 指标卡（活跃会话、今日帧、异常、证据完整度）
  - 最近会话表
  - 模块健康矩阵
  - 24h 吞吐柱状图
  - 待处理风险表
  - 右栏快捷动作 / 运行状态 / 证据保留
- W4-02 24h 吞吐图用 `QPainter` 自绘，不用截图贴图；柱宽、间距、颜色、轴标签按原型。
- W4-03 空态单独设计：无会话时显示有意义的空态和下一步动作，不用空白撑满。
- W4-04 建立“同数据 fixture”渲染：
  - 参考原型和生产端使用同一组固定数据（3 会话、184,320 帧、1 异常、1 风险）；
  - fixture 只用于视觉验收，标注“模拟数据，不是实测”；
  - 空态对比也使用同一空 fixture。
- W4-05 逐项对齐：卡片高度、表头、行高、右栏宽度、图表高度、字体层级。

### 门禁 G4

- Dashboard 在 1440×900 暗/亮下与 Set A 同 fixture 截图对比：
  - SSIM ≥ 0.90
  - MAE ≤ 8
- 1280/1180 无溢出、无裁切、无 254–413px 卡空洞；
- 24h 柱状图真实存在，不是一行文字；
- 空态不是大面积空白；
- Dashboard 未过，不得铺其他 15 页。

## 7. W5：其余 15 页逐页对齐

### 分批

| 批次 | 页面 |
|---|---|
| B1 传输流 | serial_studio、tcp_client、tcp_server、udp_lab、mqtt_client、mqtt_server |
| B2 协议调试 | modbus_rtu_lab、modbus_tcp_lab、register_monitor |
| B3 自动化 | automation_rules、script_console |
| B4 共享能力 | packet_inspector、event_waveform、data_tools |
| B5 运维诊断 | network_tools |

### 每页流程

1. 读 `pages.json` 对应记录与 Set A 截图；
2. 对齐页面头、Tab、LinkBar、主区、右栏、底部证据条；
3. 对齐表格列宽、行高、标签、空态；
4. 采集 1440/1280/1180/1920 + 暗/亮；
5. 同 fixture 像素对比；
6. 未过不进入下一页。

### 门禁 G5

- 16/16 页逐页通过 SSIM ≥0.90、MAE ≤8；
- 48/48 Tab 可切换且无布局塌陷；
- 每页 4 视口无裁切/溢出；
- 每页证据路径写入 `design/p8/verify/set-a/pages/<page>/`；
- 禁止用“平均分”或“16 页总通过”替代单页失败。

## 8. W6：弹框、下拉、状态与业务可达性

### 范围

- 11 类 modal：新建规则、确认、会话配置、导出、会话详情、扩展详情、安装扩展、新建工作区、设置、快捷键、命令面板。
- 1 个 drawer：扩展管理。
- 1 个帮助面板。
- 2 个自定义下拉：工作区切换、预设。
- 11 个原生 select。
- 16 页 × 6 状态。

### 任务

- W6-01 给每个 modal/drawer/dropdown 建立状态矩阵：default / empty / loading / error / disabled / focus。
- W6-02 loading / error 必须由真实业务流程触发；不能只靠 `set_state()` 截图。
- W6-03 焦点与键盘：Tab 顺序、Esc 关闭、遮罩点击、焦点回退。
- W6-04 弹框尺寸/阴影/圆角/按钮排布按 Set A。
- W6-05 状态统计改为：
  - `业务可达状态数`（当前预计 64/96，需实测）
  - `端点渲染状态数`（96/96）
  - 两个数字并列，不混用。

### 门禁 G6

- 11 modal + 1 drawer + 1 help + 2 dropdown + 11 select 全部有截图/交互证据；
- loading/error 业务可达，或明确降级为“仅端点”；
- 键盘焦点链无死焦点；
- 状态矩阵不再把“脚本直调”算业务覆盖。

## 9. W7：门禁与证据系统

### 任务

- W7-01 `scripts/audit_gui_layout.py`：
  - error 退出码非零；
  - 内容区断言：KPI 卡最大高、侧栏 16 项可见、标题栏子控件边界、帮助抽屉最小宽、弹框居中偏移、无横向滚动。
- W7-02 `scripts/audit_pixel_parity.py`：
  - 支持同 fixture 对比；
  - 逐页输出 SSIM/MAE/边缘/变化像素；
  - 单页失败不影响其他页，但总退出码非零。
- W7-03 `scripts/verify_set_a_assets.py`：
  - 校验 tokens/pages/icons/logo/SVG/manifest；
  - 校验无外链资源、字体栈、16 页/48 Tab。
- W7-04 证据索引：
  - `design/p8/verify/set-a/index.json`
  - 每页截图、diff、断言、commit hash、fixture hash。

### 门禁 G7

- 三条门禁脚本均可失败；
- 注入一个已知缺陷（例如卡高 +20px）必须让门禁变红；
- 每条缺陷可追溯到页面/视口/截图/代码行；
- 文档不再出现“门禁通过=对齐”的表述。

## 10. W8：最终回归与交付

### 任务

- W8-01 全量 pytest；
- W8-02 `compileall`；
- W8-03 16 页 × 4 视口 × 2 主题截图；
- W8-04 16 页像素门 + 状态矩阵 + 浮层矩阵；
- W8-05 更新 `docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md`；
- W8-06 提交并推送 `ui/set-a-alignment`，合并到 `main`。

### 门禁 G8

- 16/16 页像素门通过；
- 48/48 Tab、6 状态业务可达口径明确；
- 11 modal + 1 drawer + 2 dropdown 覆盖；
- 全量测试通过；
- 文档数字与证据文件一致；
- 没有任何“未过却说对齐”的表述。

## 11. Agent 分工与写权限

| 角色 | 负责 | 写权限 |
|---|---|---|
| A0 总控 Organizer | 阶段推进、门禁、合并 | 全局协调，不直接改 UI |
| A1 Design System | W1 token、QSS、组件规范 | `theme_qt.py`、`design_tokens.py`、`assets/set-a/` |
| A2 Shell | W3 标题栏/侧栏/网格/Dock | `main_window.py`、shell widgets |
| A3 Pages | W4/W5 页面 | 各 panel、page primitives |
| A4 States/Overlays | W6 modal/drawer/dropdown/state | overlay widgets、state mapping |
| A5 Gate/Evidence | W7 门禁、截图、报告 | `scripts/audit_*`、`design/p8/verify/` |
| A6 Red Team | 独立复核，只读 | 无写权限，只产出报告 |

并行规则：

- W1 完成前，A2/A3 不开始大改；
- W2 可与 W3 并行；
- W4 dashboard 未过 G4，A3 不开 W5；
- 每个 agent 独立 worktree/分支，按页/组件小提交，A0 合并；
- 任何 agent 不得修改 `docs/audit/GUI-AUDIT.md` 的结论，只能追加自己的证据。

## 12. 进度计算公式

总进度 = 已通过门禁权重之和。

| 门禁 | 权重 |
|---|---:|
| G0 | 5 |
| G1 | 10 |
| G2 | 15 |
| G3 | 10 |
| G4 | 15 |
| G5 | 30 |
| G6 | 10 |
| G7 | 3 |
| G8 | 2 |

页面进度单独报：`通过像素门的页数 / 16`，不得用“平均分”或“状态数”替代。

## 13. 立即执行的第一批

1. 建 `ui/set-a-alignment` 分支，提交资源包和当前首屏修复。
2. 修 `scripts/audit_gui_layout.py`：退出码 + 内容断言 + 1920 覆盖，让现有 P0 变红。
3. 建 `design_tokens.py`，把 `assets/set-a/tokens.json` 映射到 Qt；先跑 token 覆盖报告。
4. 做组件画廊，先对齐 Button / Card / Metric / Table / Tag / Tab 六类。
5. 再开 Dashboard 试点，未过 G4 不铺其他页。

## 14. 完成定义

只有同时满足以下条件，才允许说“Set A 1:1 完成”：

- 16/16 页像素门通过（同 fixture，SSIM≥0.90，MAE≤8）；
- 48/48 Tab 通过；
- 11 modal + 1 drawer + 1 help + 2 dropdown + 11 select 有证据；
- 6 状态业务可达口径明确，loading/error 不再虚报；
- 4 视口 × 2 主题无裁切/溢出；
- 设计令牌覆盖率 100%，无未登记 hex/字号/间距；
- 门禁可失败，且失败能阻断；
- 全量测试通过；
- 文档与证据一致，无“结构 1:1 冒充像素 1:1”。

