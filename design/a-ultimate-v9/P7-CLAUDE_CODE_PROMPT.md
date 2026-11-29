# 给 Claude Code 的 P7 全量执行提示：14 页统一改造 3/19 → 19/19

> 用法：在项目根 `C:\Users\Administrator\Desktop\ProtoLink` 打开 Claude Code，把本文件全文作为第一条消息粘贴。
> 不要只读摘要。按第 1 节顺序读文件，按第 8 节逐任务执行，每完成一项立刻回写进度并跑验证。

---

## 0. 你的身份与唯一目标

你是 ProtoLink P7 的生产改造执行 agent，不是设计顾问，也不是只写计划的助手。

唯一目标：把 `design/a-ultimate-v9/` 的四套页面母版落到生产 PySide6 6.8 代码，按 `design/a-ultimate-v9/p7-tasks.yaml` 完成剩余 **16 项任务**，把 P7 从 **3/19** 推到 **19/19**。

必须做到：

1. 直接读仓库、直接改代码、直接跑测试、直接截图。
2. 不等待用户确认，不说“是否继续”，不把计划当结果。
3. 遇到无硬件、无网络、无外设，按第 10 节模拟规则继续，不停机。
4. 只有代码、测试、截图/文档、进度板全部落地，才允许把任务标为完成。
5. 最终报告只写真实结果：passed 数、截图数、残余风险、未完成项。不允许伪造 100%。

当前真实起点（不要假设更多）：

- P7：**3/19**。P7-01 基线、P7-02 四套母版、P7-03 共享原语已完成。
- 串口页 v9：18/18，是唯一完成页面级改造的页面，作为质量基线。
- 全量测试：**463 passed**；`compileall -q src` 通过。
- 14 个页面仍是旧 Tab/表单/文本框结构；`packet_inspector` 仍回落 dashboard。
- 工作区非干净，已有大量未提交改动。禁止 reset / checkout / clean / 自动 commit。

---

## 1. 开始前必读，按顺序读完

设计包：

```text
design/a-ultimate-v9/P7-14PAGES-PLAN.md
design/a-ultimate-v9/P7-EXECUTION_PROGRESS.md
design/a-ultimate-v9/p7-tasks.yaml
design/a-ultimate-v9/p7-pages/P7-PAGE-GRAMMAR.md
design/a-ultimate-v9/p7-pages/P7-页面母版.html
design/a-ultimate-v9/p7-baseline/README.md
design/a-ultimate-v9/p7-baseline/manifest.json
design/a-ultimate-v9/resources/tokens.json
design/a-ultimate-v9/resources/theme_dark.qss
design/a-ultimate-v9/resources/theme_light.qss
design/a-ultimate-v9/EXECUTION_PROGRESS.md
design/a-ultimate-v9/simulation-ledger.md
```

生产代码（先读壳层，再读页面）：

```text
src/protolink/ui/main_window.py
src/protolink/ui/theme_qt.py
src/protolink/ui/widgets/p7_primitives.py
src/protolink/ui/widgets/__init__.py
src/protolink/ui/widgets/tx_console.py
src/protolink/ui/widgets/receive_log.py
src/protolink/ui/serial_panel.py            # 唯一完成页，作为结构参照
src/protolink/ui/text.py
```

测试：

```text
tests/test_ui_p7_primitives.py
tests/test_ui_main_window.py
tests/test_ui_tcp_client_panel.py
tests/test_ui_serial_panel.py
tests/test_ui_owner_surface_consistency.py
```

页面文件在 `src/protolink/ui/` 下，逐页任务开始时再读对应文件，不要一次读完 14 页。

---

## 2. 绝对禁令

工作区：

1. 不执行 `git reset`、`git checkout`、`git clean`、`git stash`、`git commit`、`git push`。
2. 不删除、不移动 `design/` 下任何已有交付物，尤其是 `a-ultimate-v9/`。
3. 不改 `pyproject.toml` 依赖，不新建第二套 UI 框架，不引入 QWebEngine。
4. 不并行改 `main_window.py`、`theme_qt.py`、`widgets/` 三个共享文件；逐个任务串行改。
5. 页面任务只改 `p7-tasks.yaml` 里该任务 `scope` 列出的文件。需要动 service 才能完成时，停止并记为阻塞，不要偷偷改 service 语义。

代码：

6. 不新增第二套颜色。所有颜色来自 `theme_qt.Palette`；页面里不写十六进制色值。
7. 不新增第二套 QSS 文件；新选择器只追加到 `build_stylesheet()`。
8. 大数据表只用 `QTableView` + model；禁止 `QTableWidget` 承载报文/寄存器/消息流，禁止每行建 widget。
9. 不允许出现可见的 `DEMO / MOCK / TEMP / DEBUG / 原型示意 / 占位` 字样。
10. 不删除现有 `objectName`；旧页面回滚后必须仍可运行。

---

## 3. 生产架构约束（最容易做错的一节）

母版是按 1440 全宽画的，生产页面不是。先把预算算清楚：

| 项 | 数值 |
|---|---|
| 主窗口默认 | 1480×920，验收 1440×900 / 1280×800 |
| 左侧导航 | 固定 192px |
| 右侧上下文栏 | 340–430px；串口页收窄到 300/278px |
| 顶部 hero | 固定 74px |
| 底部报文台 Dock | 非串口页 132px 起；串口页 34px |
| 页面实际可用宽度 | **1440 约 880px；1280 约 720px** |

因此 P7 页面必须遵守四条硬规则：

### 3.1 一个页头，不许双标题

应用壳层的 hero 已经显示模块名和摘要。P7 页面如果再放一个 `PageHeader` 大标题，就是双标题。

规则：

- 迁移到 P7 的页面**隐藏全局 hero**，由页面自己的 `PageHeader` 承担页头（含状态、主/次动作、帮助入口）。
- 在 `main_window.py` 维护 `P7_HEADER_PAGES: set[str]`；`_render_module()` 里 `self.hero.setVisible(module.key not in P7_HEADER_PAGES)`。
- 页面 `PageHeader` 必须提供一个 `?` 次要动作，回调 `self.toggle_help_drawer()`（通过构造参数传入），保证帮助入口不丢。
- 未迁移页面保持 hero 可见，行为不变。

### 3.2 右栏用应用级上下文栏，不复制母版内嵌右栏

页面宽度只有 880/720，塞不下 300px 内嵌右栏。正确做法与串口页一致：

- 页面 `WorkbenchPage.set_side_visible(False)`，主列占满。
- 页面暴露 `context_widget` 属性（`QWidget`），内容是状态卡、详情卡、证据卡。
- `main_window.py` 注册时传 `context_widget=page.context_widget`；壳层负责 300/278px 宽度和滚动。
- `_render_module()` 里对 P7 页面复用 `_apply_serial_rail(True)` 的收窄逻辑（改名为 `_apply_compact_rail(active)`），把右栏锁到 300/278。

### 3.3 页面宿主是滚动区

页面被 `_wrap_panel()` 包进 `QScrollArea`。因此：

- 页面根布局不要设固定高度，不要 `setMinimumHeight` 大于 600。
- 不要设 `setMinimumWidth` 大于 680，否则 1280 必出横向滚动。
- 表内可以横向滚动；整页不允许横向滚动。

### 3.4 纵向预算

1440×900 下：页头 64 + 链路条 30 + 主区 1fr + 证据条 26 + Dock 132 + 状态栏 25。主区实际约 560–600px。

- 主表给 `stretch=1`，不要和发送台抢固定高度。
- 发送台固定 150–200px，不折叠、不藏第三个 Tab。
- 证据条一行 26px，不放第二行说明。

---

## 4. 四套页面语法（照此实现，不要自由发挥）

| 母版 | 页面 | 结构 |
|---|---|---|
| A 总览 | dashboard | 指标带 → 最近会话 → 模块健康 → 24h 吞吐；右栏快捷动作/运行状态/证据保留 |
| B 传输 | tcp_client、tcp_server、udp_lab、mqtt_client、mqtt_server | 30px 链路条 → 收发/消息流 → 常驻发送台 → 发送历史；右栏链路状态/最近事件/选中帧 |
| C 协议 | modbus_rtu_lab、modbus_tcp_lab、register_monitor | 请求组装 → 响应/寄存器表 → 请求历史；右栏帧详情/轮询保留/证据日志 |
| D 工具 | packet_inspector、automation_rules、script_console、data_tools、network_tools | 左侧工作对象 → 主区结果/编辑 → 右栏证据/日志 |

每页至少具备五种状态，用 `WorkbenchPage.set_state()` 或页面内 `EmptyState` 表达：

| 状态 | 必有的文案与动作 |
|---|---|
| empty | 说明为什么空 + 主操作 |
| waiting | 等待对象 + 已等待时长 + 取消 |
| processing | 进行中步骤 + 取消 + 查看证据 |
| fault | 错误码 + 原始证据 + 影响范围 + 重试 |
| normal | 数据 + 状态摘要 + 主操作可见 |

页面页签固定为：

- B：收发记录 / 发送历史 / 链路证据
- C：响应寄存器 / 请求历史 / 帧证据
- D：工作对象 / 详情 / 导出

不要保留旧页的“连接 / 发送 / 接收”三 Tab 拼贴。

---

## 5. 共享原语 API 契约（已实现，直接用，不要重写）

文件：`src/protolink/ui/widgets/p7_primitives.py`，已从 `protolink.ui.widgets` 导出。

```python
PageHeader()
  .set_page(eyebrow=..., title=..., subtitle=...)
  .set_state("normal|empty|waiting|processing|fault", "文案")
  .add_action("发送", primary=True, tooltip=..., callback=fn) -> QPushButton
  .clear_actions()
  .action_buttons -> tuple[QPushButton, ...]

WorkbenchPage()
  .header            # PageHeader
  .main / .main_layout
  .side / .side_layout
  .add_main(widget, stretch=0)
  .add_side(widget, stretch=0)
  .set_side_width(300)
  .set_side_visible(False)        # 生产页必须关掉内嵌右栏
  .set_evidence(EvidenceStrip())
  .set_state("waiting", "等待设备", "打开串口后开始轮询。",
             primary_text="打开串口", primary=fn,
             secondary_text="查看证据", secondary=fn)
  .body_visible() -> bool

LinkBar()
  .set_link("normal|empty|waiting|processing|fault", "已连接",
            endpoint="127.0.0.1:502", params="TCP / IPv4", metrics="TX 92,120 · RX 92,280")
  .set_action("断开", callback=fn)
  .state() -> str

EvidenceStrip()
  .set_evidence(total=184320, rendered=9, sampling="1:10",
                retention="24h / 500MB", errors=1, note="原始字节完整保留")

RecordTable()          # QTableView + model/view，27px 行高，自带空态
  .set_columns([{"key":"time","label":"时间","width":82},
                {"key":"summary","label":"摘要"},
                {"key":"bytes","label":"原始字节"}])
  .set_rows(rows, empty_title="暂无记录", empty_detail="...")
  .set_empty(True, "暂无记录", "...", action_text="打开连接", action=fn)
  .record_selected.connect(fn)     # 回调收到 dict
  .row_count() / .model / .table

DetailPane()
  .set_detail(title="选中报文", badge="#127 · 12 B",
              raw="00 01 00 00 00 06 01 03 00 00 00 0A",
              pairs={"事务 ID": "0x0001", "协议": "Modbus/TCP"})
  .set_raw(...) / .set_pairs(...)
  .copy_requested.connect(fn)

FormDrawer()
  .set_title("会话配置", "3 列 · 内联校验")
  .add_field("host", "主机", QLineEdit(), hint="IPv4 或域名")
  .set_field_error("host", "必填")
  .save_requested / .cancel_requested
  .field_count()

EmptyState()
  .set_state("fault", "链路异常", "...", primary_text="重试", primary=fn,
             secondary_text="复制证据", secondary=fn)
  .state() / .primary_clicked / .secondary_clicked
```

QSS 已就绪，对象名固定为：`P7PageHeader / P7PageTitle / P7PageAction / P7WorkbenchPage / P7LinkBar / P7EvidenceStrip / P7RecordTable / P7DetailPane / P7FormDrawer / P7EmptyState`。不要换名，不要另写样式。

允许的组合方式：

- 简单页（data_tools）可以不用 `WorkbenchPage`，直接用 `PageHeader` + 两列布局。
- 传输页必须用 `LinkBar + RecordTable + TxConsole`。
- 协议页必须用 `FormDrawer`（请求组装）+ `RecordTable`（响应/寄存器）。
- 工具页必须"左对象、中结果、右证据"。

---

## 6. 每页迁移的统一循环（8 步，不许跳）

对每个页面 key 执行：

1. **读**：`src/protolink/ui/<page>_panel.py` + `tests/test_ui_<page>_panel.py`，列出：service 依赖、现有控件、信号、对外属性（测试用到的）。
2. **保接口**：把测试里访问的属性名（如 `panel.host_input`、`panel.status_label`）保留为别名，指向新控件，避免大面积改测试。别名要写注释说明是兼容层。
3. **重排**：按母版结构调整布局；旧 Tab 删除；状态与空态接入。
4. **接上下文栏**：构建 `self.context_widget`，把状态/详情/证据放进去；`WorkbenchPage.set_side_visible(False)`。
5. **跑本页测试**：`pytest -q tests/test_ui_<page>_panel.py`，失败先修到绿。
6. **编译**：`.venv\Scripts\python.exe -m compileall -q src`。
7. **截图**：用第 9 节命令生成该页 1440 暗/亮 + 1280 暗三张，人工看一遍：无双标题、无横向滚动、无空白色块。
8. **回写**：更新 `p7-tasks.yaml` 的 `execution_state`、`P7-EXECUTION_PROGRESS.md` 对应行、`worklog.md` 追加一条。然后才进入下一页。

任何一步失败，不允许把任务标完成。

---

## 7. 先做的壳层改造（P7-04 之前）

在 `main_window.py` 完成三件事，再开始逐页迁移：

1. 新增 `P7_HEADER_PAGES: set[str]`，先放 `{"dashboard"}`，每迁移一页加入该页 key。
2. `_render_module()`：`hero.setVisible(module.key not in P7_HEADER_PAGES)`；对 P7 页面调用 `self._apply_compact_rail(True)`（把原 `_apply_serial_rail` 的宽度逻辑抽出，串口页与 P7 页共用）。
3. 新增 `_register_p7_page(key, page)`：`_register_panel_page(key, page, context_widget=page.context_widget)`，并在 `_apply_compact_rail(True)` 时把右栏锁 300/278。

改完先跑 `tests/test_ui_main_window.py` 与 `tests/test_ui_serial_panel.py`，确认串口页没被影响。

---

## 8. 逐任务执行卡

任务定义以 `p7-tasks.yaml` 为准；下面是执行要点与验收命令。**顺序不可跳**。

### P7-04 · dashboard → A 总览

scope：`src/protolink/ui/main_window.py`、`tests/test_ui_main_window.py`

必须做：

- `_build_dashboard_panel()` 重写：`PageHeader` + 4 指标（活跃会话/今日帧/异常/证据完整度）+ 最近会话表 + 模块健康矩阵 + 24h 吞吐占位图 + 右栏快捷动作/运行状态/证据保留。
- 最近会话用真实数据源：现有 inspector 的 recent entries；没有会话时进 `empty` 态，给"新建会话"动作。
- 模块健康按 catalog 分组，状态取 `module.status`，不要硬编码 15 行。
- 快捷动作 4 个：新建会话、解析一帧、运行脚本、网络诊断；分别跳到对应 key。
- 保留工作区路径与"本地优先"说明，但压成卡片一行，不再用 `QTextEdit` 罗列 4 条说明。
- 删除旧 checklist `QTextEdit`。

验收：

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_ui_main_window.py
.\.venv\Scripts\python.exe -m compileall -q src
```

不通过不改下一页。

### P7-05 · tcp_client → B 传输

scope：`src/protolink/ui/tcp_client_panel.py`、`tests/test_ui_tcp_client_panel.py`

必须做：

- `LinkBar` 显示 host:port、连接态、TX/RX 计数、断开动作。
- `FormDrawer` 收连接参数（host/port/编码/行尾/预设）；保存即应用，不再常驻大表单。
- 主区 `RecordTable` 收发表（时间/方向/摘要/长度/原始字节）+ 常驻 `TxConsole`（复用现有组件，不新写发送台）。
- 右栏 `context_widget`：链路状态、最近事件、选中帧 `DetailPane`。
- 保留 `TcpClientSessionSnapshot` 全部字段的映射：`host/port/send_mode/line_ending/send_text/connection_state/active_session_id/last_error/preset_names/selected_preset_name`。
- 保留编码 `HEX/ASCII/UTF8` 与行尾 `NONE/CR/LF/CRLF` 行为。
- 五态：未连接（empty）、连接中（waiting）、已连接（normal）、发送失败（fault）、接收暂停（processing）。

验收：本页测试 + compileall；截图 3 张。

### P7-06 · tcp_server → B

- `LinkBar`：监听地址、端口、客户端数。
- 主区：客户端会话表（左/上）+ 消息流；发送台支持"广播 / 选中会话"切换，默认选中会话。
- 右栏：选中会话状态、地址、连接时长、收发计数、证据。
- 广播必须只发所有活跃会话，不能误发已断开会话；沿用现有 service 行为，不改语义。

### P7-07 · udp_lab → B

- `LinkBar`：绑定地址、远端目标；UDP 无连接，状态文案用"已绑定/未绑定"，不要写"已连接"。
- 主区：数据报流 + 发送台；选中行更新右栏源地址/目的地址/长度/原始字节。
- 五态补齐"绑定失败""发送失败"。

### P7-08 · mqtt_client → B

- `LinkBar`：Broker 地址、连接态、订阅数。
- 主区：主题树（左，180–220px，可折叠）+ 消息流（右）；发布台常驻底部。
- 右栏：选中消息详情（主题/QoS/retain/负载原始字节/解码）。
- 保留订阅、发布、QoS、负载格式转换；空订阅给"添加订阅"。

### P7-09 · mqtt_server → B

- `LinkBar`：监听地址、端口、客户端数、启动/停止。
- 主区：客户端表 + 消息流；发送台支持广播/指定客户端。
- 右栏：客户端详情、认证状态、最近消息。
- 空态给"启动 Broker"。

### P7-10 · modbus_rtu_lab → C

- `FormDrawer` 做请求组装：从站/功能码/起始/数量/超时，3 列 2 行；发送前显示最终字节与 CRC 状态。
- 主区：响应/寄存器虚拟表（地址/名称/原始/解释/状态，26–27px 行）。
- 右栏：帧详情（原始帧、CRC、从站/功能、异常码）、轮询保留、证据日志。
- 保留 `serial_service` + `register_monitor_service` 绑定与 RTU 解析；中文映射不得改写原始字节。

### P7-11 · modbus_tcp_lab → C

- 复用 P7-10 的结构，差异：LinkBar 显示 TCP 目标、事务 ID；右栏加 MBAP 头（事务/协议/长度/单元）与 PDU。
- 不复制粘贴 RTU 面板；把可复用部分抽到 `modbus_*_panel` 共用的小工具或 `p7_primitives` 之外的局部 helper，但不要新建第三套母版。

### P7-12 · register_monitor → C

- 以寄存器表为主：地址/名称/原始/解码/单位/时间/状态，固定列宽，虚拟表。
- 请求组装降级为顶部工具条 + 抽屉；不占主区。
- 右栏：字节序、缩放、原始字节、来源链路。
- 保留导入/导出、点位模型、解码；长表滚动不冻结主操作。

### P7-13 · automation_rules → D

- 左栏规则列表（180–220px）+ 中间编辑器 + 右栏运行日志/命中详情。
- 保留启停、匹配、转换、响应流水线语义。
- 四态：空规则、运行中、失败、已禁用。

### P7-14 · script_console → D

- 左侧脚本列表/模板，中间编辑器，底部输出，右栏错误栈/耗时/工作区路径。
- 保留受限宿主与失败证据；运行/停止不阻塞 UI（沿用现有线程/调度）。

### P7-15 · packet_inspector 独立页

scope：新增 `src/protolink/ui/packet_inspector_panel.py`、`main_window.py`、`tests/test_ui_packet_console.py`

- 新建 `PacketInspectorPanel`，**复用** `PacketConsoleWidget` 或它的 model，不写第二套报文模型。
- 页面结构：筛选工具条 + 全宽虚拟报文表 + 右栏选中报文详情/解析树/证据导出。
- `packet_inspector` 注册独立页，不再回落 dashboard。
- 该页激活时把底部 Dock 收成 34px 摘要（复用串口页的 Dock 收窄逻辑），避免同一份证据上下重复两遍。
- 验证：`pytest -q tests/test_ui_packet_console.py tests/test_packet_inspector.py`，并断言 `window._panel_pages["packet_inspector"] is not window.dashboard_panel`。

### P7-16 · data_tools → D

- 左侧工具卡（Hex/Base64/JSON/CRC/时间戳…），中间输入，右侧结果/错误。
- 无链路也可用；非法输入内联报错；结果可复制、可清空。
- 保留现有工具函数与转换语义。

### P7-17 · network_tools → D

- 左侧诊断项，中间结果，右侧说明/风险边界。
- 只读优先；高权限操作必须明确确认与回退指引。
- 三态：运行中、失败、不可用（缺命令/权限）。

### P7-18 · 跨页验收与截图

- 扩展 `scripts/capture_p7_pages.py`：加 `--out` 与 `--pages`，默认仍输出 `p7-baseline/`，P7 生产截图输出到 `design/a-ultimate-v9/p7-production-shots/`。
- 每页 3 张：`<key>-dark-1440x900.png`、`<key>-light-1440x900.png`、`<key>-dark-1280x800.png`，至少 42 张。
- 状态截图：用测试驱动的离屏渲染，输出到 `p7-production-shots/states/`，manifest 标 `component-state`，不得冒充整窗生产截图。
- manifest 字段：`page / key / theme / size / state / evidence / captured_at / notes`。
- 逐张检查：双标题、横向溢出、空白色块、截断的按钮。

验证：

```powershell
.\.venv\Scripts\python.exe scripts\capture_p7_pages.py --out design/a-ultimate-v9/p7-production-shots
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
```

### P7-19 · 交付文档

- 更新 `P7-EXECUTION_PROGRESS.md`（19/19 或真实状态）、`README.md`、`worklog.md`、`P7-14PAGES-PLAN.md`。
- 写清：每页改了什么文件、怎么回滚、测试命令、模拟项。
- 输出 `git status --short` 与 `git diff --stat`，不 commit。
- 明确写：设计截图是 Chrome 渲染；生产截图是 Qt 离屏；哪些是模拟。

---

## 9. 截图命令（每页迁移后用）

```powershell
Set-Location C:\Users\Administrator\Desktop\ProtoLink
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv\Scripts\python.exe scripts\capture_p7_pages.py --pages tcp_client --out design\a-ultimate-v9\p7-production-shots
```

要求：

- 必须用真实 `ProtoLinkMainWindow` + `_select_module_by_key`，不许截 HTML 设计稿冒充。
- 截图前 `processEvents` 并等待 300ms，避免半渲染。
- 1280 存档前检查：`table.horizontalScrollBar().maximum() == 0` 或允许表内滚动但页面无横向滚动条。

---

## 10. 无硬件 / 无网络时的模拟规则

允许：

- `loop://`、fake transport、QTest 合成事件。
- 离屏渲染截图。

必须：

- 在 `simulation-ledger.md` 追加一条：模拟对象、方式、影响、残余风险。
- 进度板状态写 `模拟完成`，不写 `已完成`。
- 最终报告单列"模拟项"，不得混入真机验收。

禁止：

- 用静态假数据截图后声称"功能已验证"。
- 把 mock 服务写进生产代码路径。

---

## 11. 进度回写规范

每完成一项，三处同步，缺一不算完成：

1. `design/a-ultimate-v9/p7-tasks.yaml` 的 `execution_state`：

```yaml
execution_state:
  updated_at: "YYYY-MM-DD"
  progress: "N/19"
  completed: [P7-01, P7-02, P7-03, ...]
  active: P7-XX
```

2. `design/a-ultimate-v9/P7-EXECUTION_PROGRESS.md`：总进度表、阶段表、明细行、证据小节。
3. `design/a-ultimate-v9/worklog.md`：追加一段，写清改的文件、关键决策、测试结果、截图路径。

口径只写实际：

- 完成度按任务数等权，不按工时。
- `463 passed` 是当前基线；新增测试后写新数字，并说明增量。
- 不允许写"预计""下周""大约完成"。

---

## 12. 停止条件与失败处理

允许停止并报告的情况，只有三种：

1. 需要改 service/transport 语义才能完成页面 → 记阻塞，列出需要用户决策的点。
2. 全量测试出现与本次改动相关的回退，且 30 分钟内无法定位 → 回滚该页，记失败原因。
3. 设计要求与"一个页头/应用级右栏"冲突且无法两全 → 记冲突，给两个方案，不擅自扩大 scope。

不允许的停止理由：

- "页面太多"、"工作量大"、"需要更多时间"。
- "截图工具不方便"。
- "建议先做规划"。

---

## 13. 最终交付清单

1. 16 项任务全部 `已完成` 或 `模拟完成`，P7 19/19。
2. 14 页都有独立页面；`packet_inspector` 不再回落 dashboard。
3. `p7-production-shots/` ≥ 42 张 + `manifest.json`。
4. 全量 pytest 通过，`compileall -q src` 通过。
5. README / 进度板 / worklog / 计划四处口径一致。
6. 报告包含：每页改的文件、测试数、截图数、模拟项、残余风险、diff stat。
7. 不 commit。

---

## 14. 现在开始

第一条命令：

```powershell
Set-Location C:\Users\Administrator\Desktop\ProtoLink
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
git status --short
```

确认基线为 463 passed、compileall 无输出后，按第 7 节改壳层，然后执行 P7-04。

不要回复"我理解了"。直接开始读文件、改代码、跑测试。
