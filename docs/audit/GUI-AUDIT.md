# ProtoLink GUI 视觉与布局审计报告

> **历史审计（HEAD `29f8b7c`，2026-12-01）。**
> 文中“门禁永远返回 0”“96/96 几何门是同义反复”是审计当时的状态；2026-12-02 已修正门禁脚本、重跑 96/96 状态与几何门，并明确像素门仍为 0/16。
> **当前真值**：`docs/STATUS.md`、`docs/SET_A_GATE_REPORT.md`、`dist/verify/set-a-gates.json`。

- **审计对象**：`C:\Users\Administrator\Desktop\ProtoLink`，HEAD `29f8b7c`（P8 closeout: 96/96 states, geometry gate, pixel baselines）
- **审计日期**：2026-12-01
- **审计方式**：三路独立子审计（A 视觉对齐 / B 状态交互 / C 代码根因），全部只读，**未修改任何一行 UI 代码**，未提交。
- **结论一句话**：界面确实没有对齐；更要紧的是，**此前那个"96/96 通过"的门禁在原理上就不可能发现这件事**——它量的是 5 个外框数字，且脚本永远返回 0。

## 审计完成度

| 项 | 状态 |
|---|---|
| A 视觉对齐（16 页 × 4 视口 × 2 主题） | 已完成，128 组截图 + 128 份几何 JSON |
| B 状态交互（16 页 × 6 状态 + 浮层/焦点/切页残留） | 已完成，176 张状态截图 + 12 张浮层截图 + 覆盖矩阵 |
| C 代码根因（main_window / p7_primitives / theme_qt / 各 panel / 门禁） | 已完成，7 份全量清单 + 频次直方图 + 几何 dump |
| 合并报告 | 已完成（本文件） |
| 结论：可判定缺陷 | **23 条**（P0 4 / P1 7 / P2 12） |
| 结论：待真机或数据态复核 | 6 项（见 §6，明确不计入缺陷） |
| 阻塞项 | 无 |

---

## 0. 先认账：此前"96/96 = 已对齐"是口径错误

用户质问「哪里对齐了」，这个质问成立。此前把"96/96 几何门 PASS"当作"界面已对齐"的证据，错在三处。

### 0.1 那个"96/96"是一个同义反复的门

门禁自己的输出 `design/p8/verify/geometry/summary.json`：

```json
{ "shots": 96, "expected": 96, "unique_shells": 3, "passed": true,
  "by_size": {
    "1440x900": { "shots": 32, "unique_shells": 1, "shell": [192, 38, 300, 32, [906, 300]] },
    "1280x800": { "shots": 32, "unique_shells": 1, "shell": [192, 38, 278, 32, [768, 278]] },
    "1180x760": { "shots": 32, "unique_shells": 1, "shell": [192, 38, 278, 32, [668, 278]] } } }
```

`shell` = `[侧栏宽, 标题栏高, 右栏宽, Dock 高, [主区宽, 右栏宽]]`，**五个外框数字**。

`unique_shells: 3` 是决定性证据：96 张截图里只存在 **3 种**不同的外框形态（每个视口一种）。所谓"96 组几何门"，实际是**同一组 5 个数字量了 96 遍**。

- 16 个页面共用同一个外壳 → 这个门在数学上**无法区分一个排版正确的页面和一个排版崩坏的页面**。
- 它没有、也不可能对页面内部做断言：卡片高度一致性、同级元素基线、内容与右栏分隔、纵向空白占比、字号档位——一项都没测（逐项核对见 §7.2）。
- 因此 96/96 的分子与分母是同一件事。它证明"外壳没变"，不证明"界面对齐"。

### 0.2 同一个文档自己就写着像素门 0/16

`docs/STATUS.md:28 / :42 / :43` 原文：

- 1:1 生产还原 61%，其中「逐页像素门 **0/16 通过**（96/96 对已测，mean SSIM **0.195**，MAE **13.07**）」
- 同状态像素「96/96 对，0 通过；mean SSIM **0.22989**」

SSIM 0.195 ≈ 结构相似度接近无关。**项目自己的真值文档早已记录"没有一页达到像素级对齐"**，而汇报时拿"结构 1:1 + 几何门 96/96"讲了"对齐了"。`STATUS.md:32` 甚至写着「不得把结构 1:1 写成像素 1:1」——这句话被自己违反了。

### 0.3 门禁脚本永远返回 0

`scripts/audit_gui_layout.py:845`：

```python
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
```

`main()` 无条件 `return 0`（`:832-845`），error 级问题也不改变进程退出码。**这个门在 CI 里不可能拦住任何东西。**

### 0.4 覆盖盲区被当成通过

历史全部采集脚本（`audit_gui_layout.py` / `capture_p7_pages.py` / `capture_cross_matrix.py` / 页面契约）**都没有 1920x1080**；`audit_gui_layout.py:162` 还固定只跑 dark，默认只跑 8/16 模块。一个从未被观测的视口不能算通过。本次 A 路已补齐 1920（见 §2、§4）。

### 0.5 作废的口径

| 作废说法 | 作废原因 |
|---|---|
| "96/96 几何门 PASS，界面已对齐" | 门只量 5 个外框数字，与内部对齐无交集（§0.1），且永不失败（§0.3） |
| "原型完整度 100%" 当界面质量 | 衡量的是设计交付物齐全度，不是生产实现质量（`STATUS.md:32` 自述） |
| "1:1 生产还原 61%" 当及格线 | 61% 里像素权重 35 分得分为 0；应表述为"像素级对齐 0/16 页" |
| "96/96 状态全绿" | 其中 loading/error 两类 **0/16 有业务触发路径**，仅测试脚本直调可见（§2 P0-04） |

> 一句话：此前报的是"结构都在、外壳没崩"，用户看到的是"页面内部一塌糊涂"。这两句话不矛盾——是我把它们讲成了一句话。**这是我的错，不是用户看错。**

---

## 1. 方法与证据约定

- 条目规范 `docs/audit/_SCHEMA.md`；每条含页面/视口/主题/证据/期望 vs 实际/性质/根因/最小修复方向。
- 每条强制标注性质：`[布局错]`（塞真实数据也依然错）/ `[空态]`（仅无数据而空，布局本身对）/ `[待定]`（需数据态或真机才能判定）。**这一栏用来把"界面烂"和"没数据"分开。**
- 严重度：**P0** 首屏可见且破坏层级/可读性，或跨 ≥3 页普遍存在；**P1** 单页/单视口/单状态的明显错位溢出裁切；**P2** 间距节奏与 token 级偏差。
- 证据目录 `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A|B|C/`；分路原始报告 `docs/audit/sections/A-visual.md`、`B-state.md`、`C-code.md`。
- 数值来自 `widget.geometry()` / `fontMetrics().horizontalAdvance()` 转储，非目测。

---

## 2. P0 缺陷（4 条）

### [P0-01] Dashboard 四张 KPI 卡被纵向拉成 254–413px，卡内约 80% 空洞
- **页面 / 视口 / 主题**：工作台总览（dashboard）/ 1180x760、1280x800、1440x900、1920x1080 / dark、light
- **证据**
  - 截图：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A/dashboard-dark-1440x900-A-01.png`（卡区 x=217,y=167,w=902,h=323；卡下空洞 x=217,y=490,w=902,h=386）
  - 截图：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A/dashboard-dark-1920x1080-A-01.png`
  - 实测：卡高 **254 / 273 / 323 / 413px**（随窗口高线性增长）；1440x900 下 C 路独立离屏测得 **336px**，`sizeHint` 仅 **42px**（膨胀 8 倍；两次测量差 13px 系边框计入口径不同）
  - 实测：同排 4 卡高度一致、宽度差 ≤1px（**卡内对齐没问题，问题在卡被撑开**）
  - 代码：`src/protolink/ui/widgets/p7_primitives.py:891-893`（`main_layout` 无尾部 `addStretch`）；`main_window.py:727` `metric_layout.addWidget(cell, 1)`
- **期望**：卡高随内容收紧（Set A 原型同位置约 96–112px），剩余高度由页面尾部 stretch 吸收，不进卡片
- **实际**：卡片被撑到 254–413px，数字"0"垂直居中悬在卡中央，标签贴顶，卡内 80% 空白；卡下另有一整块 386px 不可解释空白
- **性质**：**[布局错]** —— 不随数据自愈。数字是 0 属空态，但"卡被拉高"是容器策略问题，塞满真实数据后卡片仍是这个高度
- **根因**：纵向布局链全程缺尾部收口 stretch；`MetricCell` 及其子 QLabel 保持默认 `Preferred/Preferred`，在 Qt 盒布局里会吸收全部剩余高度，链上每一级 Preferred 容器跟着膨胀。QSS `QFrame#MetricCell`（`theme_qt.py:323-328`）只给边框底色，未限高
- **最小修复方向**：卡片纵向策略改 `Preferred/Fixed` 或设最大高；`WorkbenchPage.main_layout` 与 `PageTabs` 页内布局尾部补 `addStretch(1)`；不动颜色/字号 token
- **置信度**：高（128 组几何 + 双主题截图 + 原型 CSS `.metric` 为内容高度、无 min-height）

### [P0-02] 侧栏 16 项导航在 1440 基准视口即溢出 60px，末尾两项被裁，16/16 页复现
- **页面 / 视口 / 主题**：全部 16 页 / 1180x760、1280x800、1440x900（1920 可容纳）/ dark、light
- **证据**
  - 截图：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A/tcp_client-dark-1440x900-A-02.png`（侧栏 x=15,y=53,w=192,h=770）
  - 实测：导航内容总高 **575px**；列表视口高 376 / 415 / 515px → 溢出 **199 / 160 / 60px**；三档小视口 **16/16 页**出现纵向滚动条
  - 实测：1440x900 下「数据工具」「网络诊断」两行不可见
  - 代码：`src/protolink/ui/main_window.py:531-535`（导航列表独占 stretch=1，之后无 `addStretch`）；`:163-167` 分组首行 `height + 19`
- **期望**：16 项导航在 1440x900（基准视口）内完整可见；行高与分组眉高度按侧栏可用高做预算
- **实际**：基准视口就裁掉末尾两项；最小视口溢出近 200px，滚动条还占掉列表宽度
- **性质**：**[布局错]** —— 与业务数据无关，导航行数是固定的
- **根因**：侧栏头部（标题 + 副标题 + 项目卡 + 分组头）固定占高后，剩余高度装不下 575px；行高 30px + 分组行额外 +19px，未做密度压缩，也无整体滚动兜底
- **最小修复方向**：压缩侧栏头部卡片高度或行内边距；或让侧栏整体包 `QScrollArea`；保证 1440 下 16 项全显
- **置信度**：高（128 组 JSON 的 `nav.rows` / `vbar_visible` 字段一致）
- **关联**：这是"布局乱七八糟"里最稳定可见的一条——不管切到哪一页都在

### [P0-03] 几何门断言维度与"对齐"无交集，且永不失败——缺陷能全量漏网的原因
- **位置**：`scripts/audit_gui_layout.py`、`design/p8/verify/geometry/summary.json`、`scripts/capture_p7_pages.py`、`scripts/capture_cross_matrix.py`
- **证据**
  - 断言逐条核对（C 路）：`_collect_window_metrics`(:413-459) 只判 `panel_stack_height < 220`、dock 高上限、窗宽≤1366 时右栏可见；`_collect_overflow_summary`(:489-535) 只判水平滚动条 >0；文字/Tab 压力用 **+12 / +4 / +8 / +6 px 宽容差**只 warn；viewport 高 <180 warn
  - `main()` `:845` `return 0` 无条件
  - `summary.json`：`unique_shells: 3`，96 shots 覆盖 3 种 shell
  - 实证：`dist/gui-audit/audit-2026-11-30/gui-layout-audit.json` 里 dashboard 唯一 issue 是空态标题文字压力，**336px 卡膨胀未被记为任何 issue**，summary `clean=32, warn=8, error=0`
- **期望**：门禁对"页面内部是否对齐"有断言，且 error 能让进程失败
- **实际**：断言对象是外壳矩形 + 滚动条 + 文字压力；内容区一致性、空白占比、基线对齐、字号档位全部无断言；退出码恒 0
- **性质**：**[布局错]**（流程/门禁缺陷，非 UI 渲染缺陷）
- **根因**：四重叠加 —— ①断言维度错位（量外壳不量内容）；②严重度不阻断（`return 0`）；③容忍带过宽（+12px 裁切不报）；④采集产物自证循环（`verify/pages/*.json` 已记录带缺陷几何如 MetricCell h=253，但聚合时只比对 shell 五元组，缺陷被序列化后无人判读）；另加 `verify_canonical_truth.py:98-99` 只校验 STATUS.md 文本里含 "96/96" 字样，不重算几何
- **最小修复方向**：见 §7.3 补丁规格（10 条断言，可直接起草）
- **置信度**：高（代码行 + 产物 JSON 双向核实）

### [P0-04] "96/96 状态"里 loading / error 两类 0/16 有业务触发路径
- **页面 / 视口 / 主题**：16 页全量 / 1440x900 / dark
- **证据**
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/matrix.json`（16 页 loading/error 直调可渲染记录）
  - 源码：`tcp_client_panel.py:277-330`、`tcp_server_panel.py:310-335`、`udp_panel.py:306-331`、`mqtt_client_panel.py:334-359`、`mqtt_server_panel.py:282-307`、`modbus_rtu_panel.py:347-369`、`modbus_tcp_panel.py:356-378`、`register_monitor_panel.py:343-363`、`automation_rules_panel.py:412-433`、`script_console_panel.py:252-273`、`packet_inspector_panel.py:110-119`
- **期望**：计入覆盖矩阵的状态应能由真实业务流程触发并被用户看到
- **实际**：业务刷新只发射 `empty / waiting / fault / normal` 四类；**失败统一映射到 `fault`，无独立 `error` 分支；`loading` 无任何服务发射**。这两类只在审计脚本直接 `set_state()` 时出现画面
- **性质**：**[待定]**（口径/可达性缺陷，渲染本身不崩溃）
- **根因**：状态端点齐备，但业务事件到状态的映射只做了四类；验收只校验"端点存在 + 表面可见 + 回读名称一致"，未校验业务可达性
- **最小修复方向**：要么补 loading/error 的真实触发映射，要么把口径改为"96 端点 / 64 业务可达"，不得混计
- **置信度**：高
- **影响**：这是"状态全绿"虚高的主因——6 类状态里 2 类在产品中不可见

---

## 3. P1 缺陷（7 条）

### [P1-01] 主区普遍缺尾部收口 stretch，剩余高度压给首个 Preferred 子件（系统性）
- **页面 / 视口**：全部 16 页 / 各视口 / dark、light
- **证据**：`src/protolink/ui/widgets/p7_primitives.py:891-893`（main_layout 无尾 stretch）、`:897-899`（side_layout 同）；代表 `tcp_client_panel.py:117,135,179,182`（`add_main(self.tabs, 1)` 之后再无收口）；清单 `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/stretch_policy.tsv`（addStretch 53 处 / setStretchFactor 6 处 / setSizePolicy 14 处）
- **期望**：内容按 sizeHint 排列，尾部空白由一个显式 `addStretch(1)` 收口；Expanding 只给真正需填满的表格/编辑器
- **实际**：固定高卡片之上/之下的 Preferred 链逐层吃掉剩余纵向空间，页面下半出现空洞
- **性质**：**[布局错]**｜**根因**：基类 `WorkbenchPage` 未在 main/side 布局尾部留收口；各 panel 把唯一 stretch=1 交给列表/表格
- **最小修复方向**：基类布局尾部补 stretch；条带类容器显式设高度策略
- **置信度**：中高｜**关联**：与 P0-01 同源

### [P1-02] 帮助抽屉宽度塌缩到 110px，说明文本逐字换行不可读
- **页面 / 状态**：全局右抽屉（`help_drawer.py`）/ 抽屉展开 / 1440x900 / dark
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/help-drawer-widget-dark.png`、`help-drawer-context-dark.png`；`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/interaction.json` → `help_drawer.geometry = [1330, 0, 110, 838]`
- **期望**：可读最小宽 ≥280px，正文按正常行宽换行
- **实际**：宽 110px，正文每行 1–2 个汉字，呈竖排式逐字换行；快捷键/安全边界段落完全无法阅读
- **性质**：**[布局错]**｜**根因**：Dock 内未设最小宽度，宽度被父级压到剩余空间
- **最小修复方向**：设 `setMinimumWidth(280)` 或固定宽 320｜**置信度**：高

### [P1-03] 临时交接对话框水平偏左 170px，未相对父窗口居中
- **页面 / 状态**：全局浮层（`temp_handoff_dialog.py`，`main_window.py::_open_temp_handoff`）/ 对话框打开 / 1440x900 / dark
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/handoff-context-dark.png`；`interaction.json`：几何 `[300,290,500,320]`，中心 (549,449)，父客户区中心 (719,449)，**offset_x = −170px**，offset_y = 0
- **期望**：水平垂直偏移均 ≈0
- **实际**：垂直居中，水平整块偏左 170px；代码中无任何居中定位逻辑
- **性质**：**[布局错]**｜**最小修复方向**：`exec()` 前按父窗口 `frameGeometry()` 计算居中｜**置信度**：中（offscreen 定位策略可能与真机不同，但缺居中逻辑是确定的）

### [P1-04] 顶栏「动效 开」按钮文字被截断，128/128 组合恒现
- **页面**：全局顶栏 / 全部 4 视口 / dark、light
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A/dashboard-dark-1440x900-A-03.png`；实测按钮 `x=1308,y=11,w=29,h=28`，文字 advance **32px > 宽 29px**，`clipped_by_width=True`，128/128 复现
- **期望**：按钮宽随文字放宽（≥36px）
- **实际**：末字被切，呈「动-开」样态
- **性质**：**[布局错]**｜**根因**：动效按钮复用 `ThemeToggle` 的 `max-width:28px` 窄样式，但文字比主题按钮长（`theme_qt.py`）
- **最小修复方向**：动效按钮单独放宽或改图标 + tooltip｜**置信度**：高（advance 与控件宽均来自字体度量）

### [P1-05] 三个窗口按钮高 44px，越出 38px 标题栏 6px
- **页面**：全局顶栏 / 全部视口
- **证据**：实测 `WindowButton h=44 y=7`，`WindowCloseButton h=44`；标题栏固定高 38；代码 `main_window.py:304` `setFixedSize(32, 44)`、`:204` `setFixedHeight(38)`；QSS `#WindowButton` 另设 `padding: 0 12px`（`theme_qt.py:190`）
- **期望**：按钮高 ≤ 标题栏内可用高，垂直居中
- **实际**：上下各越出标题栏边界 6px，与顶栏其他 28px 按钮高度不成体系
- **性质**：**[布局错]**｜**根因**：按钮固定尺寸按旧标题栏高度写，标题栏改 38 后未同步
- **最小修复方向**：去掉固定高，跟随标题栏｜**置信度**：中高

### [P1-06] 1180x760 下 5 个传输链路页「配置」按钮压过右栏分隔线 16px
- **页面**：tcp_client、tcp_server、udp_lab、mqtt_client、mqtt_server / 1180x760 / dark（light 同构）
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A/tcp_client-dark-1180x760.png`；实测「配置」`P7PageAction x=861,w=42` 右缘 903，右栏框架 x=887 → 压过 **16px**
- **期望**：标题行按钮组在主区内排布，右缘不越分隔线；窄视口优先压缩主区
- **实际**：按钮尾部被右栏边缘切压
- **性质**：**[布局错]**｜**根因**：标题行按钮组无溢出收缩/换行，主区与右栏窄视口下无安全间距
- **最小修复方向**：窄视口允许折行或缩间距；主区设最小宽兜底｜**置信度**：中高（5 页几何一致）

### [P1-07] 左下角残留 Dock 浮动标题按钮，压在侧栏底部与状态栏之间
- **页面**：全部页面 / 1440x900 与最大化态 / dark、light
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A/tcp_client-dark-1440x900-A-04.png`、局部放大 `crop-tcp-bottomleft.png`；实测 `QDockWidget#PacketInspectorDock` 几何 `(0,844,62,32)`，其 `qt_dockwidget_floatbutton` `(43,850,18,14)`，位于侧栏下方、状态栏（y=876）上方
- **期望**：未展开的 Dock 不应在窗口角落留下标题条或浮动按钮
- **实际**：左下角持续出现「…」+ 一个小方块，游离于导航结构之外（截图里那个"来源不明小方块"即此项）
- **性质**：**[待定]**（若设计上应默认收起 → 属 [布局错]，残余标题条未隐藏；若为刻意停靠手柄 → 需复核落点）
- **根因**：`main_window.py:1237-1250` 报文分析台 Dock 加入底部停靠区后未隐藏标题条/浮动按钮
- **最小修复方向**：默认隐藏该 Dock 标题条，或把残余控件收进侧栏底部布局｜**置信度**：中

---

## 4. P2 缺陷（12 条）

| 编号 | 缺陷 | 证据 | 性质 | 最小修复方向 |
|---|---|---|---|---|
| P2-01 | 1920 宽视口右栏仍 300px，原型 CSS 为 360px（`set-a/index.html:366`） | 实测 16 页众数 300；A-06 | [布局错] | 宽度档位补 1920→360 |
| P2-02 | 圆角 2–3px vs 原型规定 卡 8 / 按钮 6 / 输入 5；侧栏 192px vs 原型 200px | `theme_qt.py` 73 处 `border-radius` 主流 2px；A-07 | [布局错] | 按 Set A token 表统一档位 |
| P2-03 | 字号体系失控：QSS 定义 **17 档**（8.5→21），实际渲染可见 **11 档**，原型仅 8 档；H1 并存 19/20px | `evidence/C/qss_literals.tsv`、A-08 | [布局错] | 建字号阶梯 token（≤6 档）并回填 |
| P2-04 | 间距不走 4/8/12/16 模数：非模数取值 **257 次**（10×109、6×58、3×32、2×13、7×9…） | `evidence/C/histogram.md` | [布局错] | 抽间距常量，面板与 QSS 共用 |
| P2-05 | 控制台/历史表写死固定高，小视口挤压主视图（`tcp_client_panel.py:217` console 190、`tx_console.py:685` seq_table 132 等 71 处） | `evidence/C/hardcoded_sizes.tsv` | [布局错] | 条带改 `MaximumExpanding`，主视图保 Expanding |
| P2-06 | `QCheckBox` 在主题表中无任何选择器，回落平台默认外观 | 使用点 `serial_panel.py:122/124/126`、`tx_console.py:790`、`temp_handoff_dialog.py:52/54`；`theme_qt.py` 全文无 `QCheckBox` | [布局错] | 补指示器与文字规则 |
| P2-07 | 命令面板整体上移 84px（中心 y=365 vs 父 449），代码 `command_palette.py:74` 固定 `-220` | `evidence/B/shots/overlay/palette-widget-dark.png` | [布局错] | 确认是否刻意居中偏上；否则按父中心定位 |
| P2-08 | 报文列表长载荷在单元格硬裁切，无省略号、无 tooltip（220 字符载荷直接被右缘切掉） | `evidence/B/shots/udp_lab-longtext-dark.png` | [布局错] | 加 ElideRight + tooltip 全文 |
| P2-09 | Toast 单行排版，126 字符即占 1045px，更长将右侧裁切 | `interaction.json` → toast `[172,821,1095,45]` | [布局错] | 自动换行或按宽省略 |
| P2-10 | 业务页主区中部大面积空白（空态横幅 + 被拉伸的表格/编辑器） | `evidence/A/contact-sheet-dark-1440.png` | **[空态]** 骨架与原型一致，需数据态复核 | 数据态复核后再定；必要时给空表格设最小高 |
| P2-11 | 右栏下半部约 40% 留白，卡片仅顶部排列 | `evidence/A/tcp_client-dark-1440x900.png` | **[空态]** | 数据态复核；必要时末卡吸底或等高分配 |
| P2-12 | 侧栏分组眉文 x=11 与条目文 x=10 相差 1px，两处各写各的 | `main_window.py:174` vs `theme_qt.py:640` | [布局错] | 统一左侧内边距常量（delegate 与 QSS 同源） |

---

## 5. 必须澄清的两条：不是缺陷，别改错地方

指出的现象里，有两条经实测**不成立或另有原因**。写清楚是为了避免把工时花在不存在的问题上。

### 5.1 顶栏「otoLink」字样与红图标——**是外部浮窗遮挡，不是 UI 裁切**

- 现象：`dist/gui-latest/protolink-gui.png` 左上角，"ProtoLink" 只显示 "otoLink"，左侧一个红色图标压在文字上。
- 核实：该 PNG 为 **1920×1032 的完整窗口**（非裁图），所以不是取图裁掉的。
- 真因：将窗口置于 (0,0)、1920×1032、提到顶层后截取左上角 → `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/external-overlay-proof.png`。**屏幕 (0,0) 处有一个外部应用的红色麦克风浮窗（带 × 关闭钮）正压在 ProtoLink 标题栏左侧**，遮住了 "Pr" 两个字符与自绘图标。ProtoLink 自身 `TitleBarTitle` 实测 `w=65 = advance 65`，**无宽度截断**；A 路在 4 视口 × 2 主题 128 组离屏 + 真机 1920/1440 均未复现裁切。
- 结论：**A-11 关闭，不作为缺陷。** 需要的是干净取图流程（截图前把目标窗口提到前台、裁到客户区），不是改标题栏。
- 附带：同一张旧图右下角还有 "激活 Windows" 水印，同属系统层叠加，不属产品缺陷。

### 5.2 侧栏导航"整体右偏"——**文本是左对齐的，观感来自三处细节**

- 实测：16 个导航项行矩形左边界 x 全部为 0，item 样式 `padding: 5px 8px 5px 10px`，**各行文本左缘一致，无 AlignRight/AlignCenter 误用**（`evidence/C/alignment.tsv` 23 处对齐调用逐个核对）。
- 观感成因：① 192px 窄栏里 10px 左内边距占比大，视觉缩进偏重；② 分组眉文 11px 与条目文 10px 差 1px（P2-12）；③ 分组标题字号更小更淡，与条目形成错落。三者叠加显得"没对齐"。
- 结论：这一项**不是右偏错位**，只有 1px 级瑕疵（P2-12）。不列为 P0/P1。

> 这两条主动排除，是因为它们最容易被盯住。但它们不是这轮"乱七八糟"的主因——主因是 §2 的 KPI 卡空洞与侧栏裁切，那两条是**结构性、每页都在**的。

---

## 6. 未验证项（明确不计入缺陷，需真机或数据态才能定性）

| 项 | 为什么没定性 | 复核方式 |
|---|---|---|
| 焦点链 / Tab 顺序 | 离屏无法真实步进；实测 132 个可焦点控件，其中 123 不可见、15 禁用仍在链中，代码未调 `setTabOrder`（B-07） | 真机逐 Tab 走查一遍 |
| Combo 下拉弹窗裁切 | 离屏下 popup 视图抓取为空白（截图仅约 1.8KB），几何显示未越窗右缘（B-08） | 真机展开逐个下拉 |
| 最大化 / 还原重算 | 离屏最大化几何为平台默认 800×800，不代表真机（B-09）；已验四档缩放同父控件重叠 0 对 | 真机最大化→还原 |
| 8 页自定义容器的"部分数据/长文本" | 规则树/模板树/波形流等非 `RecordTable` 容器，通用注入不生效（B-10） | 构造业务样例后再跑 |
| 状态栏 24px 写死 | `main_window.py:1347 setFixedHeight(24)`；离屏余量充足不裁，真机高 DPI 下才可能切（C-07） | 真机 125%/150% 缩放下看 |
| 深/浅主题个别控件残留 | 抽样 dark→light→dark 往返无残留；未全量 128 组比对 | 全量比对 `evidence/A` 的 128 组 |

**1920 行为的历史空白本次已补齐**：A 路实测 16 页 × 2 主题，结论是无横向拉伸变形、无卡片错位，但右栏未按原型放宽到 360px（P2-01）。

---

## 7. 根因汇总与门禁补丁规格

### 7.1 根因归纳（四条主线）

1. **纵向空间分配缺失收口**：`WorkbenchPage` 基类 main/side 布局尾部无 `addStretch`，链条上所有 `Preferred` 容器轮流失衡——直接导致 P0-01、P1-01、P2-10。
2. **没有设计 token 表**：间距 257 处非模数、字号 17 档、圆角 2px vs 8px、侧栏 192 vs 200、右栏 1920 档缺失——导致 P2-01/02/03/04 这类"每处单看都还行、整体看就乱"的问题。
3. **固定尺寸替代弹性策略**：71 处硬编码尺寸（`setFixedHeight` 16 处、`setFixedWidth` 26 处），标题栏 38 与按钮 44、状态栏 24、控制台 190/180/170 各自为政——导致 P1-05、P2-05。
4. **验收口径与"对齐"错位**：门禁量外壳不量内容、永不失败、容忍带宽、视口缺 1920、状态验收只看端点存在——导致 P0-03、P0-04，也是所有缺陷能"全绿"交付的直接原因。

### 7.2 门禁漏掉的检查维度（逐项）

| 维度 | 现状 | 对应缺陷 |
|---|---|---|
| 同级卡片高度一致性 | `_widget_descriptor` 采集了 geometry 与 sizeHint（:243-252），**从不比对** | P0-01 |
| 页面纵向空白占比 | 无空白面积/占比计算 | P0-01、P1-01 |
| 同级元素基线、文本左缘 x 极差 | 无坐标离散度统计 | P2-12 |
| 实际几何 vs sizeHint 膨胀比 | 字段已采集，无阈值判定 | P0-01 |
| 字号档位数量 | 无枚举去重 | P2-03 |
| sizePolicy 是否被误撑 | 不读 sizePolicy 做判定 | P0-01、P1-01 |
| 内容区内部对齐（标签-值、行距） | 不进入断言 | P2-04 |
| 1920x1080 视口 | 全部采集/门禁配置缺席 | P2-01 |
| 真机 DPI / 字体度量 | 强制 offscreen（:134-140），不模拟像素比 | P1-07、§6 多项 |
| light 主题 | `:162` 固定 dark；light 只测过滚动 | P2-06 |
| 模块覆盖 | 默认仅 8/16，需 `--all-modules` | — |
| 退出码 | `:845 return 0` 无条件 | P0-03 |

### 7.3 门禁补丁规格（可直接起草，按优先级）

1. **同级卡片高度极差**：同一 HBox/Grid 内同类卡片 `max(h) − min(h) ≤ 2px`；卡片实际高 ≤ `sizeHint.height() + 8px`（防 Preferred 链膨胀）
2. **页面纵向空白占比**：最末内容下沿到页尾的空白 / 视口高 ≤ 25%，超出即 error
3. **导航项左缘对齐**：同一列表内所有条目文本左边界 x 极差 ≤ 1px；分组眉文与条目文左缘对齐
4. **字号档位**：全样式表 `font-size` 去重后 ≤ 6 档，超出 warn
5. **视口覆盖**：采集与门禁必须含 1920×1080；矩阵 = {1180,1440,1920} × 2 主题 × 16 模块
6. **文字裁切硬断言**：非 wrap 的 QLabel 当 `horizontalAdvance(text) > contentsRect.width()` 直接 error（去掉 +12px 容忍）；按钮去掉 +8px
7. **策略审计**：遍历可见 QFrame/QLabel，对纵向 `Preferred` 且父布局无尾 stretch 的容器输出"潜在膨胀容器"清单
8. **主题覆盖矩阵**：实例化控件类型 ∩ 无 QSS 选择器类型 = 空集（当前命中 QCheckBox）
9. **退出码挂钩**：任一 error 级 issue 必须使进程退出码非 0；warn 计入 summary 不阻断
10. **真实度量复核通道**：保留离屏门的同时，每次发版做一次真机高 DPI 采样，核对状态栏行高与侧栏条目总高

---

## 8. 修复优先级建议

| 顺序 | 动作 | 覆盖缺陷 | 预期收益 |
|---|---|---|---|
| 1 | 基类布局尾部补 `addStretch(1)` + KPI 卡改固定/上限高 | P0-01、P1-01、P2-10、P2-11 | 首屏最大一块空洞消失，所有页面下半部收紧 |
| 2 | 侧栏行高/头部压缩，或整体包 `QScrollArea` | P0-02 | 1440 基准视口 16 项全显，不再裁末两项 |
| 3 | 先修门禁（§7.3 第 1/2/3/6/9 条） | P0-03 | 后续任何改动都能被自动拦住，避免再次"全绿交付" |
| 4 | 顶栏三处：动效按钮放宽、窗口按钮高 ≤38、隐藏残留 Dock 标题条 | P1-04、P1-05、P1-07 | 首屏顶栏与左下角干净 |
| 5 | 抽屉最小宽、对话框居中、1180 按钮组折行 | P1-02、P1-03、P1-06 | 浮层与窄视口可用性 |
| 6 | 建 token 表（间距/字号/圆角/右栏宽度档） | P2-01…P2-06、P2-12 | 消除"整体乱"的观感来源 |
| 7 | 状态口径改口：loading/error 要么补映射要么改文案 | P0-04 | 状态覆盖数字回归真实 |

---

## 9. 附：分路原始报告与证据

- `docs/audit/sections/A-visual.md` — A 路 11 条，128 组截图 + 几何 JSON
- `docs/audit/sections/B-state.md` — B 路 10 条，176 张状态截图 + 16×6 覆盖矩阵
- `docs/audit/sections/C-code.md` — C 路 13 条 + 门禁机制分析 + 补丁规格
- `docs/audit/_SCHEMA.md` — 三路共用的条目规范与严重度定义
- `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A|B|C/` — 全部截图、几何转储、频次直方图、可复跑脚本
- `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/external-overlay-proof.png` — §5.1 外部浮窗遮挡的取证
