# B 路：状态与交互审计

> **历史审计分路（HEAD 29f8b7c，2026-12-01）。** 证据目录已归档到 `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/`；当前真值见 `docs/STATUS.md`。

## 0. 审计范围与方法

- **审计对象**：ProtoLink 工业通信工作台（PySide6），工作区 `C:\Users\Administrator\Desktop\ProtoLink`。
- **审计方式**：全部使用离屏新进程驱动（`QT_QPA_PLATFORM=offscreen`，自有 `QApplication`），未触碰任何实时窗口；未修改 `src/`、`design/`、`tests/`，未执行 git commit/checkout/restore。
- **驱动脚本**（本路自有，存于 `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/`）：
  - `drive_matrix.py`：16 页 × 状态矩阵渲染与几何测量；
  - `drive_interaction.py`：浮层定位、焦点链、切页残留、缩放/最大化测量；
  - `probe_alignment.py` / `probe_block_center.py`：状态表面与文本块居中测量；
  - `probe_owners.py` / `matrix_table.py` / `summarize_matrix.py`：端点枚举与汇总。
- **证据目录**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/`；截图 `shots/` 与 `shots/overlay/`；测量数据 `matrix.json`、`interaction.json`、`block_center.json`、`alignment.json`。
- **视口**：1440×900（主），缩放档 1180×760 / 1280×800 / 1920×1080；主题 dark（全量）、light（默认态全量 + empty/fault 抽样）。
- **判定口径**：只认本次离屏重新渲染的结果；历史契约/状态快照的通过与通过率不作为证据。"状态存在于代码分支" 不计为"状态成立"。
- **状态分类图例**：✅ 可渲染且成立 ｜ ⚠️ 可渲染但有问题 ｜ ❌ 不可达（端点调用失败/表面不可见） ｜ ⬜ 未实现或本次未验证。

## 1. 覆盖矩阵：16 页 × 6 状态

> 注：表内"可渲染"指本路脚本通过页面状态端点直接注入后，状态表面在离屏窗口中真实可见；"业务可达"另见 §2。页面 key 与中文页名对照见每行括号。

| 页面 | 默认 | 空数据 | 加载中 | 错误 | 部分数据 | 极端长文本 |
|---|---|---|---|---|---|---|
| 工作台总览 (`dashboard`) | ✅ | ✅ | ⚠️ | ⚠️ | ⬜ | ⬜ |
| 串口工作台 (`serial_studio`) | ✅ | ✅ | ⚠️ | ⚠️ | ⬜ | ⬜ |
| TCP 客户端 (`tcp_client`) | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| TCP 服务端 (`tcp_server`) | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| UDP 工作台 (`udp_lab`) | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| MQTT 客户端 (`mqtt_client`) | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| MQTT 服务端 (`mqtt_server`) | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| Modbus RTU 调试台 (`modbus_rtu_lab`) | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| Modbus TCP 调试台 (`modbus_tcp_lab`) | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| 寄存器监视 (`register_monitor`) | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| 自动化规则 (`automation_rules`) | ✅ | ✅ | ⚠️ | ⚠️ | ⬜ | ⬜ |
| 脚本控制台 (`script_console`) | ✅ | ✅ | ⚠️ | ⚠️ | ⬜ | ⬜ |
| 报文分析台 (`packet_inspector`) | ✅ | ✅ | ⚠️ | ⚠️ | ⬜ | ⬜ |
| 事件波形 (`event_waveform`) | ✅ | ✅ | ⚠️ | ⚠️ | ⬜ | ⬜ |
| 数据工具 (`data_tools`) | ✅ | ✅ | ⚠️ | ⚠️ | ⬜ | ⬜ |
| 网络诊断 (`network_tools`) | ✅ | ✅ | ⚠️ | ⚠️ | ⬜ | ⬜ |

**矩阵计数**（本路口径）：

- 默认：16/16 ✅；空数据：16/16 ✅。
- 加载中：16/16 端点可渲染，但 **0/16 有业务触发路径**（⚠️）。
- 错误：16/16 端点可渲染，但 **0/16 有业务触发路径**（⚠️；真实失败一律落到 fault）。
- 部分数据：8/16 ✅（通用列表注入样例行成功），8/16 ⬜（自定义数据容器，见 B-state-10）。
- 极端长文本：8/16 ✅（500 行 + 长载荷，存在单元格硬裁切，见 B-state-05），8/16 ⬜。

## 2. 状态不可达 / 仅直调可达

### 2.1 业务刷新路径实际发射的状态

逐面板核对源码 `_refresh_*` / 快照映射后，业务路径只产生四类状态：`empty` / `waiting` / `fault` / `normal`。

- 传输链路 7 页（TCP 客户端、TCP 服务端、UDP、MQTT 客户端、MQTT 服务端、Modbus RTU、Modbus TCP）：`empty`、`waiting`、`fault`、`normal`。
- 工具/自动化 9 页（寄存器监视、自动化规则、脚本控制台、报文分析台、事件波形、数据工具、网络诊断、串口工作台、工作台总览）：`empty`、`fault`、`normal`；无 `waiting` 分支。
- `loading`：**无任何服务/面板发射**。
- `error`：**无独立分支**；连接/解码/执行失败统一映射到 `fault`。

### 2.2 仅能由审计脚本直调端点渲染的状态

`loading`、`error` 两类在产品运行流程中不可见；本次矩阵中它们之所以"可见"，是脚本直接调用 `set_state(...)` 注入的结果。历史状态验收只校验端点存在、表面可见、回读名称一致，未校验业务可达性，这是"96/96"口径里最主要的虚高部分（详见 B-state-03）。

### 2.3 端点形式

- Workbench 页（12 页）：`page.set_state(state, title, detail, ...)`；
- Overlay 页（串口工作台、数据工具、网络诊断）：`panel.state_overlay.set_state(...)`；
- 事件波形：`panel.set_state(state)`（单参）。
- 抽样居中测量（`block_center.json`）：空态文本块在状态表面内水平/垂直偏移均为 0px，空态居中文本结构成立。

## 3. 缺陷条目

### B-state-01 临时交接包对话框未相对父窗口水平居中

- **位置**：全局浮层 · 临时交接包对话框（`temp_handoff_dialog.py`，由 `main_window.py::_open_temp_handoff` 打开）。
- **视口**：1440×900；**主题**：dark；**状态**：浮层打开。
- **证据**：
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/handoff-widget-dark.png`
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/handoff-context-dark.png`
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/interaction.json` → `handoff_dialog.geometry`
- **期望**：对话框中心与主窗口客户区中心重合（水平/垂直偏移 ≈ 0）。
- **实际**：对话框几何 `[300, 290, 500, 320]`，中心 `(549, 449)`；父窗口客户区中心 `(719, 449)`；**offset_x = -170px**，offset_y = 0。垂直方向居中，水平方向整体偏左 170px。对话框构造后未做任何居中定位。
- **性质**：[布局错]
- **严重度**：P1
- **置信度**：中（offscreen 平台的对话框默认定位可能与真机有差异，需真机复核 -170px 量级；但代码中确实缺少居中逻辑）。
- **备注**：构造函数 `setModal(False)`，生产路径走 `dialog.exec()`；遮罩行为另见 §4.3。

### B-state-02 帮助抽屉宽度塌缩至约 110px，说明文本逐字换行不可读

- **位置**：右侧帮助抽屉（`help_drawer.py`，主窗口右 Dock）。
- **视口**：1440×900；**主题**：dark；**状态**：抽屉展开。
- **证据**：
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/help-drawer-widget-dark.png`
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/help-drawer-context-dark.png`
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/interaction.json` → `help_drawer.geometry` = `[1330, 0, 110, 838]`
- **期望**：抽屉具备可读最小宽度（≥280px），说明文本按正常行宽换行。
- **实际**：抽屉宽仅 110px，正文每行 1–2 个汉字，呈竖排式逐字换行，快捷键/安全边界等段落无法阅读；未设置最小宽度或宽度约束。
- **性质**：[布局错]
- **严重度**：P1
- **置信度**：高。

### B-state-03 "加载中"与"错误"状态无业务可达路径，仅直调 API 可渲染

- **位置**：16 页状态机（全量）。
- **视口**：1440×900；**主题**：dark；**状态**：`loading`、`error`。
- **证据**：
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/matrix.json`（16 页 loading/error 直调可渲染记录）
  - 源码路径：`tcp_client_panel.py:277-330`、`tcp_server_panel.py:310-335`、`udp_panel.py:306-331`、`mqtt_client_panel.py:334-359`、`mqtt_server_panel.py:282-307`、`modbus_rtu_panel.py:347-369`、`modbus_tcp_panel.py:356-378`、`register_monitor_panel.py:343-363`、`automation_rules_panel.py:412-433`、`script_console_panel.py:252-273`、`packet_inspector_panel.py:110-119`
- **期望**：计入状态覆盖矩阵的状态，应能由真实业务流程触发并被用户看到。
- **实际**：各面板刷新路径只映射 `empty` / `waiting` / `fault` / `normal`；失败统一落到 `fault`，不存在独立 `error` 分支；`loading` 无任何服务发射。这两类只有在审计/测试脚本直接调用 `set_state` 时才出现画面。
- **性质**：[待定]（口径/可达性缺陷，不是渲染崩溃）
- **严重度**：P1
- **置信度**：高。
- **备注**：该项直接影响"96 状态全绿"的成立性——其中 loading、error 两类在产品运行中不可见，不能按"已验证到位"计。

### B-state-04 命令面板垂直方向未居中（整体上移约 84px）

- **位置**：命令面板浮层（`command_palette.py`）。
- **视口**：1440×900；**主题**：dark；**状态**：面板展开。
- **证据**：
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/palette-widget-dark.png`
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/interaction.json` → `palette.geometry`
- **期望**：面板在父窗口内水平、垂直居中；若为刻意偏上设计，应有明确依据。
- **实际**：几何 `[449, 229, 540, 274]`，中心 `(718, 365)`，父窗口中心 `(719, 449)`；offset_x = -1px（水平居中），**offset_y = -84px**。定位代码 `command_palette.py:74` 使用 `pos.y() - 220` 固定上移。
- **性质**：[布局错]
- **严重度**：P2
- **置信度**：中（可能是有意的"靠上弹起"设计，需产品确认是否保留）。

### B-state-05 报文列表长载荷在单元格内硬裁切，无省略号与悬浮提示

- **位置**：传输链路各 `RecordTable`（TCP 客户端/服务端、UDP、MQTT×2、Modbus×2）。
- **视口**：1440×900；**主题**：dark；**状态**：极端长文本（500 行、220 字符/载荷）。
- **证据**：
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/udp_lab-longtext-dark.png`
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/tcp_client-longtext-dark.png`
- **期望**：超长摘要/载荷以省略号截断并提供 tooltip 查看全文，或支持横向滚动读取完整内容。
- **实际**：表格 `wordWrap=False`，末列 stretch；220 字符载荷在视口右缘直接被裁掉，未见省略标记，单元格未配置 tooltip。
- **性质**：[布局错]
- **严重度**：P2
- **置信度**：中。

### B-state-06 Toast 长文本单行排版，超长将在右侧裁切

- **位置**：全局 Toast（`toast.py`）。
- **视口**：1440×900；**主题**：dark；**状态**：长文本提示（126 字符）。
- **证据**：
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/toast-widget-dark.png`
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/interaction.json` → `toast.geometry` `[172, 821, 1095, 45]`，label sizeHint `1045×15`
- **期望**：超长 Toast 自动换行或按宽度省略，不把内容裁出可视区。
- **实际**：单标签单行排版，126 字符即占 1045px；更长文本会在右缘裁切，无换行/省略策略。
- **性质**：[布局错]
- **严重度**：P3
- **置信度**：中。

### B-state-07 焦点链未显式排序，隐藏/禁用控件仍留在焦点链中

- **位置**：全局焦点导航。
- **视口**：1440×900；**主题**：dark；**状态**：默认。
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/interaction.json` → `focus`（132 个可焦点控件；123 个不可见、15 个禁用仍在链中）。
- **期望**：Tab 顺序符合视觉顺序；隐藏/禁用控件不进入可焦点链。
- **实际**：代码未设置 `setTabOrder`；链中包含大量隐藏页签/表单控件与禁用按钮（如 `TxSend`、`SerialPauseButton`、`FrameDetailNav` 等）。Qt 运行时会跳过不可见/禁用控件，本次离屏无法复现真机逐 Tab 步进，实际 Tab 落点需真机复核。
- **性质**：[待定]
- **严重度**：P3
- **置信度**：低。

### B-state-08 组合框下拉弹窗裁切情况未取得可视证据

- **位置**：各页 `QComboBox` 下拉。
- **视口**：1440×900；**主题**：dark；**状态**：弹窗展开。
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/combo-context-dark.png`、`combo-popup-view-dark.png`。
- **期望**：弹窗不被窗口/父容器裁切；右缘下拉完整可见。
- **实际**：离屏平台下 popup 视图抓取为空白（视图截图约 1.8KB），几何测量显示弹窗未越出窗口右缘，但渲染裁切与否无法在离屏环境判定。
- **性质**：[待定]
- **严重度**：待定
- **置信度**：低。

### B-state-09 最大化→还原在离屏平台几何失真，未完成真机复核

- **位置**：主窗口最大化/还原。
- **视口**：1440×900 起；**主题**：dark。
- **证据**：
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/shots/overlay/maximized-dark.png`、`resize-1920-dark.png`
  - `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/interaction.json` → `maximized` / `restored` / `resize_overlap`
- **期望**：最大化后布局按屏幕重算；还原后几何与控件位置正确；1180→1920 拉伸过程无控件重叠。
- **实际**：离屏平台最大化几何为 `[0,0,800,800]`（平台默认屏尺寸），不能代表真机；还原后回到 1920×1080。缩放四档（1180×760 / 1280×800 / 1440×900 / 1920×1080）同父控件两两重叠检测均为 0 对。
- **性质**：[待定]
- **严重度**：待定
- **置信度**：低（最大化/还原必须在真机窗口管理器下复测）。

### B-state-10 无通用列表页面的"部分数据 / 极端长文本"态未验证

- **位置**：工作台总览、串口工作台、自动化规则、脚本控制台、报文分析台、事件波形、数据工具、网络诊断（共 8 页）。
- **视口**：1440×900；**主题**：dark；**状态**：部分数据、极端长文本。
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/matrix.json` → 上述八页 `partial.tables_filled = 0`；截图如 `automation_rules-partial-dark.png`、`script_console-partial-dark.png`、`data_tools-partial-dark.png`、`network_tools-partial-dark.png`、`packet_inspector-partial-dark.png`、`event_waveform-partial-dark.png`、`dashboard-longtext-dark.png`、`serial_studio-partial-dark.png`。
- **期望**：少量业务数据与超长文本/路径/设备名下，表单、模板树与文本区布局成立。
- **实际**：这八页的数据容器是自定义规则树、模板树、报文控制台模型、事件采集流或输入/输出文本框，通用 `RecordTable` 注入不生效；本次未构造业务样例填充，矩阵两格标 ⬜，既不判成立也不判失败。
- **性质**：[待定]
- **严重度**：待定
- **置信度**：中。

## 4. 交互行为测量记录（非缺陷项备查）

### 4.1 浮层定位实测

| 浮层 | 几何（相对/全局） | 水平偏移 | 垂直偏移 | 关闭路径 | 残留 |
|---|---|---|---|---|---|
| 命令面板 | `[449, 229, 540, 274]` | -1px | -84px（B-state-04） | Esc 关闭，回读 `visible=false` | 无残留 |
| 交接对话框 | `[300, 290, 500, 320]` | **-170px**（B-state-01） | 0px | Esc 关闭，回读已关闭 | 无残留 |
| 帮助抽屉 | `[1330, 0, 110, 838]` | 贴右缘 | 满高 | 抽屉开关 / Esc 均关闭 | 无残留 |
| Toast | `[172, 821, 1095, 45]` | 水平居中 | 底部 -34 基准 | `dismiss()` 后隐藏 | 无残留 |

### 4.2 遮罩与叠加顺序

- 命令面板为 `Qt.Popup`，无独立模态遮罩；点击外部由 Popup 机制关闭。
- 交接对话框无自绘遮罩；生产路径 `exec()` 弹出。
- 帮助抽屉为右侧 Dock，展开时占据右缘，未遮罩主体。
- 本次未复现多浮层同时叠加（面板/抽屉/Toast 同时在场）的 z-order 冲突；B-state 范围内未观察到关闭后控件残留。

### 4.3 焦点与键盘

- 命令面板打开后焦点落在搜索 `QLineEdit`（`focus_widget=QLineEdit`），符合预期。
- 快捷键：全局 `Ctrl+K` 打开面板；发送 `Ctrl+Return` / `Ctrl+Enter` 绑定在发送控制台内部；未发现与输入框直接冲突的全局快捷键。
- 默认按钮：交接对话框未显式 `setDefault`，Enter 触发哪个按钮依赖 Qt autoDefault 顺序；本次离屏未实测 Enter 提交路径，列为真机复核项。
- 焦点环：QSS 已配置 focus 样式；离屏未取到可见聚焦控件样本，真机复核见 B-state-07。

### 4.4 切页残留

- **表格选中**：TCP 客户端注入 4 行后选中第 0 行 → 切到工作台总览 → 切回，选中行仍为 0 行（选中被保留，符合"隐藏页不重建"设计）。
- **滚动位置**：回切后可见页面外层滚动条归 0；各隐藏面板内部滚动状态未跨页串味。
- **主题残留**：dark → light → dark 往返后，抽样侧边栏/面板配色恢复 dark，未发现个别控件残留旧主题配色。
- **筛选/排序**：本次未构造已筛选/已排序样本做跨页复核，列为后续真机项。

### 4.5 窗口缩放

- 1180×760 / 1280×800 / 1440×900 / 1920×1080 四档，同父控件两两重叠检测均为 0 对；未在中间过程发现控件重叠（B-state-09 的最大化项除外）。

## 5. 结论摘要

1. 16 页的默认、空数据状态端点均可真实渲染且居中文本结构成立；加载中、错误两类虽能被脚本直调渲染，但**产品业务流程中不可达**，历史"状态全绿"把这两类按已验证计入口径虚高。
2. 交接对话框水平偏左 170px 未居中；帮助抽屉宽度塌缩到 110px、文本逐字换行不可读，是两处可在截图上直接指认的布局问题。
3. 8 个含通用列表的页面可承受 500 行 + 长载荷，但长载荷在单元格内硬裁切、无省略号与 tooltip；其余 8 页的数据容器为自定义实现，部分数据/长文本态本次未能验证。
4. 切页选中保留、主题往返恢复、四档宽度无重叠；Esc 关闭路径、面板焦点落点符合预期；焦点序、弹窗裁切、最大化还原三项受离屏环境限制，需真机复核。
5. 综合判断：现有"96/96"只证明代码分支与端点存在，不证明状态在屏幕上成立——loading/error 业务不可达、两处浮层布局缺陷已被本次离屏证据确认。

**最严重的 3 条**：B-state-03、B-state-02、B-state-01。
