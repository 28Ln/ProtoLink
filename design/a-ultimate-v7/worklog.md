# ProtoLink v7 · 改造 worklog

> 只记录实际执行结果，不按人类工期估算。

## P0-01 冻结生产基线

- 时间：2026-11-28
- git：分支 `main`，HEAD `032de55 Unify document contract foundations`
- 工作区状态：非干净，已有未提交改动（`app.py`、`packet_inspector.py`、`main_window.py`、`modbus_tcp_panel.py`、`packet_console.py`、对应测试，以及 `theme_qt.py`、`ui/widgets/`、`ui/models/`、`frame_buffer.py`、`temp_handoff.py` 等未跟踪文件）。
- 处理：**不回滚、不覆盖**已有工作；把当前工作区作为本次改造的起点。
- 环境：项目 `.venv`，Python 3.13.18；`uv` 命令不可用，改用 `.\.venv\Scripts\python.exe`。
- 测试：`388 passed in 68.25s`。
- 编译：`python -m compileall -q src` → `compileall OK`。
- 冒烟：`python -m protolink --smoke-check` → `smoke-check-ok`。
- 基线截图：`design/a-ultimate-v7/baseline-before/screenshots/1440x900/`，15 模块 window + panel + packet-console，共 31 张。
- 基线审计：`design/a-ultimate-v7/baseline-before/gui-layout-audit.json`。
- 审计结果：`highest_severity=warn`；15 个模块中 14 个 clean。
- 已知告警：
  1. `modbus_tcp_lab` 的 `StateViewTitle/StateViewDetail` 在 1440×900 下高度不足（available 9 / required 17）。
  2. 同页 `PanelScrollArea` 垂直滚动最大 261px。
- 当前生产壳层尺寸：顶栏 50px、侧栏 226px、模块头 64px、上下文列 199px、报文 Dock 216px。
- 结论：P0-01 完成。基线不是“干净 v0.2.5”，而是带 P1/P3/P4 部分改造的工作区；后续任务必须增量改，不允许重置这些已有成果。

## P1-01 接入 v7 token 与双主题 QSS

- 时间：2026-11-28
- 现状：`src/protolink/ui/theme_qt.py` 已存在，`DARK/LIGHT` 与 v7 `tokens.json` 逐项一致；`app.py` 已通过 `apply_ui_theme(app)` 接入 `ThemeManager`；`PROTOLINK_LEGACY_STYLE=1` 回退保留。
- 仍需验证：
  - `theme_qt.py --out` 生成的 QSS 与 `design/a-ultimate-v7/resources/theme_dark.qss`、`theme_light.qss` 一致。
  - dark → light → dark 切换无 QSS warning。
- 执行结果：已完成。
  - 生成 QSS 到 `design/a-ultimate-v7/baseline-before/generated-qss/`，dark/light 文件哈希与 `resources/` 完全一致。
  - `ThemeManager.apply("dark") → apply("light") → apply("dark")` 无 QSS 解析告警。
  - `app.py` 已接入 `apply_ui_theme(app)`，`PROTOLINK_LEGACY_STYLE=1` 回退保留。
- 结论：P1-01 完成，无生产代码新增改动。

## P1-02 重排应用壳层与 15 模块导航

- 时间：2026-11-28
- 修改：
  - `src/protolink/ui/main_window.py`
  - `scripts/audit_gui_layout.py`（审计改为应用生产 `ThemeManager`，不再使用旧 `APP_STYLESHEET`）
  - `src/protolink/ui/theme_qt.py`（字号/导航项密度）
- 结果：
  - 顶栏 44px、侧栏 192px、模块头 74px、上下文列 389px（1440）、349px（1280）、报文 Dock 216px。
  - 导航按 5 组绘制：工作台 / 传输链路 / 协议调试 / 自动化 / 共享能力；**不增加非模块行**，15 个 module row 仍与 `self.modules` 一一对应。
  - 15 导航项全部存在，page id 未改；工具页只做导航分组，没有删除 `data_tools` / `network_tools`。
  - 1280×800 无横向滚动，上下文列保留 349px。
  - 1440×900 审计：15 模块 clean；仅保留原有 `modbus_tcp_lab` 两条文字高度告警。
- 截图：
  - `design/a-ultimate-v7/after-p1-02/screenshots/1440x900/`
  - `design/a-ultimate-v7/after-p1-02-1280/screenshots/1280x800/`
  - `design/a-ultimate-v7/after-p1-02-light/screenshots/1440x900/`（亮色，15 模块 clean）
- 回归：`391 passed`；`smoke-check-ok`；dark→light→dark 无 QSS 告警。
- 结论：P1-02 完成。Dock 仍为展开态 216px，v7 的默认 34px 折叠留给 P2 报文页改造，避免现在切断现有分析台。

## P1-03 建立模块头、指标条、状态胶囊、折叠面板原语

- 时间：2026-11-28
- 新增：
  - `src/protolink/ui/widgets/module_header.py`：`ModuleHeader`、`MetricStrip`、`FoldPanel`
  - `tests/test_ui_page_primitives.py`
- 复用：`StateChip` 已存在，五态 `normal/empty/waiting/processing/fault`。
- 结果：
  - `ModuleHeader` 支持 Kicker/标题/副标题/状态胶囊/主次动作，动作回调由面板注入。
  - `MetricStrip` 支持 2–4 个指标，值用等宽字体，状态只影响左侧 2px 色条。
  - `FoldPanel` 支持摘要行、状态胶囊、180ms 高度动画、减少动效时可 `animate=False`。
  - QSS 增加 `ModuleHeader/MetricStrip/FoldPanel` 选择器；无阴影、无渐变、圆角 ≤3px。
- 验证：
  - `tests/test_ui_page_primitives.py` 3 passed。
  - 动画实测：展开 260ms 后内容可见；收起 260ms 后 maxHeight=0 且隐藏。
- 结论：P1-03 完成。页面尚未接入这些原语，P2 逐页迁移时使用。



## P2-01 共享发送台 TxConsole
- 时间：2026-11-28
- 新增 `src/protolink/ui/widgets/tx_console.py`：HEX / 文本 / 双栏输入；UTF-8 / ASCII / GBK；行尾 none / CR / LF / CRLF；校验 none / CRC16 / CRC32；定时发送、序列次数、预设保存 / 载入、复制 / 发送 / 停止。
- 对外信号 `sendRequested(bytes)`、`statusMessage(str, tone)`；不依赖具体链路对象。`compact=True` 供串口页压缩高度。
- 新增 `tests/test_ui_tx_console.py`（7 passed）和 `scripts/capture_tx_console.py`；`widgets/__init__.py` 导出 TxConsole。
- 回归：`398 passed`；compileall OK；`smoke-check-ok`。
- QSS：`theme_qt.py` 补 TxConsole 样式；重新生成 `resources/theme_dark.qss`、`theme_light.qss`，与独立生成目录哈希一致（dark `639826255B3A751756B511301F28E17E269B4487630D90091C77D6D46316998C`，light `1C3DC4FEDAD0F7967EBB6EC99C9C61975302A11F70A7C5EE328CF1126B62F41B`）。
- 未实现（明确记录）：顺序发送步骤表 / 延时 / 等待响应 / 失败策略 / 循环次数；当前仅有定时发送 + 序列次数。

## P2-02 串口工作台
- 时间：2026-11-28
- 重构 `src/protolink/ui/serial_panel.py`：主列改为接收优先；连接参数移入 `SerialConfigDialog`；发送台使用 `TxConsole(compact=True)`；`send_button` 继续暴露为 `panel.send_button`。
- 新增 `src/protolink/ui/widgets/receive_log.py`：`ReceiveRecord` + `ReceiveLogView`，自绘行显示时间 / 方向 / 摘要 / 原始 HEX；HEX / STR / 双栏、时间戳、自动滚动、暂停只停渲染、复制、查找、清屏、TXT / JSONL 保存；`deque(maxlen=2000)`，断开不删除缓冲。
- 新增 `src/protolink/ui/serial_context.py`：右侧 `SerialContextPanel` 六个 FoldPanel：链路、流量与缓冲、错误与重试、发送与定时、预设库、最近事件；只读渲染；预设编辑器移入“预设库”。
- `src/protolink/ui/main_window.py`：新增 `module_context_stack`、`_module_context_pages`、自定义 context 滚动包装；串口页直挂，不再套页面滚动区；Dock 目标高度改为 208（1280 宽时 216），1440×900 下串口与报文台都 clean。
- 服务层：`ConnectionSessionServiceBase.subscribe_messages()` 与 MESSAGE 事件分发；`SerialSessionService.send_payload(bytes)`；高频帧不进 snapshot，避免 profile 每帧落盘。
- 尺寸：1440×900 串口页 791×480，接收区 300、发送台 112、无页面滚动；1280×800 串口页 679×412，接收区自动降到 180、无页面滚动。
- 测试：重写 `tests/test_ui_serial_panel.py`（3 passed）；新增 `tests/test_ui_receive_log.py`（2 passed）、`tests/test_ui_serial_context.py`（2 passed）；串口服务新增订阅帧测试。
- 全量：`403 passed in 69.06s`；compileall OK；`smoke-check-ok`；dark→light→dark 0 条 QSS 告警。
- 审计：`design/a-ultimate-v7/after-p2-02/gui-layout-audit.json` 1440×900 串口 clean、报文台 clean；`after-p2-02-1280` 串口 clean，报文台仍有 2 条空态文字高度 warn；亮色 `after-p2-02-light` 结果同。
- 截图：`design/a-ultimate-v7/after-p2-02/screenshots/serial_studio-{dark,light}-{1440x900,1280x800}.png`，含 loopback 实发 4 帧、接收 4 帧和预设。
- 未实现（明确记录）：DTR/RTS、发送文件、TxConsole 双栏真正双向文本同步；帧统计当前放右栏“流量与缓冲”，未放接收区底部（为 1440×900 内同时保住接收 300 + 发送台完整）。
- P2 页面迁移进度：串口工作台 1/15；其余 14 个面板仍是旧单按钮 composer。
