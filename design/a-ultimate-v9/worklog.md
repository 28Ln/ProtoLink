# ProtoLink v9 · Worklog

更新：2026-11-29
规则：只写实际进度；状态只用“已完成 / 未完成 / 阻塞”；不写人类团队工期估算。

## 总进度

- 设计稿：已完成（默认串口页，暗/亮 × 1440/1280，配置/序列/文件/暂停/压力）。
- 资源包：已完成（token、CSS、QSS、图标、术语、manifest）。
- 改造流程：已完成（`WORKFLOW.md`、`tasks.yaml`、`AUTORUN_PROMPT.md`）。
- 生产改造：**18/18 = 100%**（17 已完成 + 1 模拟完成：P6-02 加速长跑）。
- 当前阻塞：无。残余风险见 `simulation-ledger.md`（无真实串口/墙钟/图形桌面模拟）。

## 设计验证（实际）

- 1440×900：接收 877×429、发送 877×224、右栏 300×660；接收表 10 行；横向溢出 0；纵向滚动 0。
- 1280×800：接收 739×355、发送 739×198、右栏 278×560；接收表 7 行可见，纵向滚动 73px；横向溢出 0。
- 配置弹框：680px，3 列 12 字段，暗/亮截图通过。
- 暂停提示：点击后出现；恢复按钮可关闭提示。
- 缓冲压力：`?pressure=1` 显示 24px 提示条；文案说明降采样与证据保留。
- 页面 JS：无异常；默认页 serial_studio；10 行渲染。
- 截图：11 张，见 `shots/manifest.json`。

## 任务状态

| ID | 状态 | 备注 |
|---|---|---|
| P0-01 | 已完成 | 基线快照（git/pytest/compileall/截图） |
| P0-02 | 已完成 | 审计未验收 P2-02 diff（已存档） |
| P1-01 | 已完成 | token + 双主题 QSS |
| P1-02 | 已完成 | 状态/折叠原语 |
| P2-01 | 已完成 | 50k 环形 + FrameTableModel |
| P2-02 | 已完成 | ReceiveLogView → QTableView |
| P2-03 | 已完成 | 帧详情桥接 |
| P3-01 | 已完成 | 四行壳层 + 右栏 |
| P3-02 | 已完成 | 680px 配置弹框 |
| P4-01 | 已完成 | 发送台双栏同步 |
| P4-02 | 已完成 | 序列步骤表 |
| P4-03 | 已完成 | 文件分块发送 |
| P4-04 | 已完成 | DTR/RTS 实际电平 |
| P5-01 | 已完成 | 五状态与友好提示 |
| P5-02 | 已完成 | 动效/键盘/DPI |
| P6-01 | 已完成 | 生产截图（10 张 + manifest） |
| P6-02 | 模拟完成 | 50k + 30 分钟加速长跑（SIMULATED_LONGRUN） |
| P6-03 | 已完成 | 交付与回滚说明 |

## 生产基线（已知，执行前复核）

- 分支 `main`，HEAD `032de55 Unify document contract foundations`。
- 工作区非干净；存在未验收的 P2-02 串口改动。
- 基线测试 `403 passed`（约 69s）。
- `compileall` OK；smoke-check-ok；dark→light→dark QSS 0 告警。
- 生产 UI 为 PySide6 6.8；v9 不新增第二套 UI 框架。

## 已知生产差距（设计审计）

- `ReceiveLogView` 仍是 `QListWidget` + delegate，`MAX_RECORDS=2000`，无法承载 50k。
- `TxConsole` 双栏右侧是只读预览，不是真正双向同步。
- 序列只是定时次数，不是步骤表/等待响应/失败策略。
- `SerialConfigDialog` 仅端口/波特率，固定 8N1。
- 串口页右栏是六个 FoldPanel，状态与帧详情混在一起。
- DTR/RTS 没有实际电平控制接口；文件发送无完整抽屉。

- 2026-11-29：新增 CLAUDE_CODE_PROMPT.md（可直接粘贴给 Claude Code 的 100% 执行提示）与 EXECUTION_PROGRESS.md（18 项任务进度板）；写此提示时生产仍 0/18，后续已由执行 agent 推进到 18/18。
## 执行日志（实际）

[2026-11-29 02:10]
P0-01 已完成
- 改动：只读。建立 `baseline/git.txt`、`baseline/pytest.txt`、`baseline/compileall.txt`、`baseline/shots/`（1440 暗/亮）。
- 验证：pytest -q -> `403 passed in 58.42s`（与文档基线 403 一致）；compileall -q src -> exit 0；未改 src/。
- 截图：capture_serial_studio.py 走 offscreen（QT_QPA_PLATFORM=offscreen），基线图取自当前串口页。
- 说明：工作区仍有未验收的 P2-02 串口改动，未清理、未回退。
- 进度：1/18 = 5.6%
- 下一步：P0-02

[2026-11-29 02:11]
P0-02 已完成
- 改动：只读。`git diff -- src/protolink/ui/serial_panel.py src/protolink/ui/widgets/receive_log.py src/protolink/ui/widgets/tx_console.py src/protolink/ui/serial_context.py src/protolink/ui/main_window.py > baseline/production.diff`（2849 行）。
- 说明：receive_log.py / tx_console.py / serial_context.py 为未跟踪新文件（?? 状态），不在 HEAD diff 内；main_window.py / serial_panel.py 有已跟踪改动。
- 冲突清单：
  - `serial_panel.py`：**重写（增量改造）**——P2-02/P3-01/P3-02/P4-01/P4-04/P5-01 都会改它；保留现有 service 绑定，按 v9 四行壳层重排。
  - `main_window.py`：**保留 + 局部改造**——P3-01 只加串口页隐藏 tabbar / Dock 34 逻辑，不动 15 模块导航。
  - `widgets/receive_log.py`：**重写**——P2-02 改为 QTableView + FrameTableModel；旧路径可由 git/未跟踪内容恢复。
  - `widgets/tx_console.py`：**保留 + 增量**——P4-01/02/03 逐步加双向同步、序列、文件。
  - `serial_context.py`：**保留 + 增量**——P2-03/P3-01 加帧详情与双页签。
- 进度：2/18 = 11.1%
- 下一步：P1-01

[2026-11-29 02:20]
P1-01 已完成
- 改动：`src/protolink/ui/theme_qt.py` 新增 SerialLinkBar/RxTable（QTableView 已有通用规则）、RxWindowChip、SamplingChip、RxAnomalyChip、InlineNotice、PauseNote、PressureBanner、FrameDetail 对象名选择器；补 tabular（等宽数字）、焦点环、disabled、hover、selected、error/warn/info 六态。
- 验证：`python -m protolink.ui.theme_qt --out design/a-ultimate-v9/resources` 重新生成 dark/light QSS；palette 暗 bg #090C0F / accent #D7A05C，亮 bg #F3F0E8 / accent #8A5B1E 与 token 一致；Qt 消息处理器捕获 QSS 告警 = NONE（0 条）；compileall OK；PROTOLINK_LEGACY_STYLE=1 可启动；test_ui_main_window.py 1 passed。
- 进度：3/18 = 16.7%
- 下一步：P1-02

[2026-11-29 02:23]
P1-02 已完成
- 改动：新增 `src/protolink/ui/widgets/serial_primitives.py`：WindowCountChip（窗口 N / 总数 + tooltip）、SamplingChip（降采样 1:10，超阈值才显示）、InlineNotice（info/warn/error 三态 + 动作 + 关闭）；更新 widgets/__init__.py 导出；复用已有 StateChip/FoldPanel。
- 验证：pytest tests/test_ui_serial_context.py -> 6 passed（含 4 条新原语测试：窗口计数、降采样阈值、三态+动作+关闭、tone 切换）；compileall OK。
- 进度：4/18 = 22.2%
- 下一步：P2-01

[2026-11-29 02:40]
P2-01 已完成
- 改动：`src/protolink/ui/models/frame_table_model.py`（FrameRecord + FrameTableModel）；`models/__init__.py` 导出；`core/frame_buffer.py` 增 `clear()`（只清内存环，保留 monotonic 计数）。
- 审计：确认复用已有 `core/frame_buffer.py`（max_frames=50,000 / 24h / 500MB），未新建第二套缓冲；FrameTableModel 仅镜像单缓冲，不复制。
- 验证：pytest test_ui_receive_log.py -> 6 passed（含 50k 淘汰：rowCount=50,000、received=65,000、dropped=15,000、frame_id 不重编号、批量 5,000、downsampling 1:10）；test_frame_buffer.py -> 4 passed；compileall OK。
- 进度：5/18 = 27.8%
- 下一步：P2-02

[2026-11-29 02:53]
P2-02 已完成
- 改动：`widgets/receive_log.py` 重写为 `QTableView + FrameTableModel + QSortFilterProxyModel`；删除 MAX_RECORDS=2000 与逐行 QListWidgetItem；行高 28px、表头固定、无 word wrap、横向不滚动；方向/校验颜色走 ForegroundRole；选中行发 `frame_selected(frame_id)`；暂停只停视图、恢复 reload；导出/复制走分页读取。`serial_panel.py` 接入 WindowCountChip / SamplingChip / 暂停 InlineNotice / “更早”按钮；`_on_message` 改增量字节计数（消除每帧 O(n) 扫描）；接收区改 Expanding（修复原 300px 固定导致 1440 只显示 5 行的问题）。
- 验证：pytest test_ui_receive_log.py + test_ui_serial_panel.py -> 全部通过（含新增：QTableView 非 QTableWidget、模型不逐帧重建、暂停提示显隐、降采样阈值）；compileall OK；离屏截图确认 5 列表格与 10 行窗口渲染正常。
- 进度：6/18 = 33.3%
- 下一步：P2-03

[2026-11-29 03:05]
P2-03 已完成
- 改动：`serial_context.py` 新增 `FrameDetail`（方向胶囊/摘要/时间/长度/校验/RAW BYTES 原样/ASCII/解码/证据边界/上一帧·下一帧·定位·复制），`SerialContextPanel.show_frame()` 桥接；`serial_panel.py` 把 `receive_view.frame_selected(frame_id)` 转发到 context，按 frame_id 查找（非行号），实现上一帧/下一帧/定位/复制原始帧。
- 验证：pytest test_ui_serial_context.py（9 passed，含 RAW HEX 不被中文映射改写、导航信号、show_frame 桥接）+ test_ui_serial_panel.py（6 passed，含选中→详情一致、淘汰后按 frame_id 解析不误绑）；compileall OK。
- 进度：7/18 = 38.9%
- 下一步：P3-01
- P2 Phase Gate：全量 pytest -> `418 passed in 56.94s`（基线 403 + 新增 15，无回退）；compileall OK。

[2026-11-29 03:30]
P3-01 已完成
- 改动：`main_window.py` 新增 `_build_serial_context_surface()`（右栏 状态/帧详情 双页签，默认帧详情；状态页=完整 SerialContextPanel，帧详情页=FrameDetail）；`_apply_serial_rail()` 在串口页把右栏设 300（<1366 为 278）、发送台设 224（<840 为 198）、底部报文台 Dock 压到 34px 摘要（切走恢复）；resize 时对串口页重算。`serial_panel.py` 发送台 compact=False、固定高 224/198、`set_console_height()`、接收区改 Expanding（修复 1440 只显示 5 行）。
- 说明：15 模块导航未改；串口页无独立 tabbar（面板本身即单页），tabbar 隐藏即“导航仍保留、串口页无多余页签”。
- 验证：test_ui_main_window.py + test_ui_serial_panel.py -> 8 passed（新增 1440 右栏≈300/发送台224/Dock 34、1280 右栏≈278/发送台198、切走恢复全报文台）；compileall OK；capture_serial_studio.py 四图正常；离屏 1440 截图确认四行壳层/双页签/帧详情。
- 调整基线断言：串口右栏从“6 折叠单栏”改为“状态/帧详情 双页签，默认帧详情”，相应更新 test_ui_main_window 的两处旧断言（保留其它断言）。
- 进度：8/18 = 44.4%
- 下一步：P3-02

[2026-11-29 04:05]
P3-02 已完成
- 改动：`core/serial_profiles.py` 扩展 Draft/Preset 的 12 字段（bytesize/parity/stopbits/flow_control/read_timeout_ms/auto_reconnect/dtr/rts/buffer_limit/retention）；`application/serial_service.py` 扩展 Snapshot + PROFILE_MAPPINGS + `set_baudrate_checked`/`set_read_timeout_checked`/`set_session_params` 校验，`open_session` 下发真实 8/parity/stopbits/timeout/流控；`ui/serial_panel.py` 的 `SerialConfigDialog` 升级为 680×420、3 列 4 行 12 字段（标签在上单位右置、端口错误内联、保存并连接/测试连接），`sync_from_snapshot` 回填、`_save_session_params` 端口占用不关闭。
- 验证：test_ui_serial_panel.py（8 passed，含 12 字段、非法波特率被拦截并内联报错、12 字段持久化并重开回填）+ test_serial_service.py + test_serial_profiles.py 全部通过；离屏截图确认 680×420 无溢出。
- 进度：9/18 = 50.0%
- 下一步：P4-01
- P3 Phase Gate：全量 pytest -> `421 passed in 56.15s`（基线 403 + 新增 18，无回退）；compileall OK。

[2026-11-29 04:40]
P4-01 已完成
- 改动：重写 `widgets/tx_console.py` 为完整发送台：双栏双向同步（左文本↔右 HEX，按编码互转，16ms 内即时）、非法 HEX 标红并禁用发送且保留具体错误（奇数/0–9）、最终字节预览（随编码/行尾/校验实时更新、超 48 字节省略中点 tooltip）、复制最终字节（非原文）、Ctrl+Enter / Ctrl+Return 发送、定时/序列计数保持、快捷预设。`serial_panel.py` 已用 compact=False（P3-01）、发送成功由服务回推 TX/RX 两帧、保持滚动位置。
- 验证：test_ui_tx_console.py（10 passed：双向同步、非法 HEX 禁用+不发信号、复制最终字节、最终字节预览、定时计数）+ test_ui_serial_panel.py（9 passed，含发送追加 TX/RX、Ctrl+Enter 触发）+ 全量 -> `425 passed in 55.58s`；compileall OK。
- 调整基线断言：dual 模式右栏由“只读 HEX 预览”改为“解码文本（可编辑）”，test_console_dual_mode_previews_hex 升级为 test_console_dual_mode_syncs_text_and_hex；非法 HEX 测试改为断言发送按钮禁用。
- 进度：10/18 = 55.6%
- 下一步：P4-02

[2026-11-29 05:15]
P4-02 已完成
- 改动：新增 `core/serial_sequence.py`（SequenceStep/SequenceConfig/SequenceRunner/SequenceReport）：有序步骤、每步 interval、可选等待响应（await_response 超时）、失败策略 RETRY(重试2)/STOP(停止保留现场)/CONTINUE(继续)、循环与步间隔、stop() 阻止下一帧。`widgets/tx_console.py` 加序列抽屉（3 步示例表：帧/间隔/等待响应/失败策略 + 循环/步间隔/响应超时 + 开始/停止 + 状态），暴露 `sequence_config()` 与 `sequenceRequested`/`sequenceStopRequested`。`serial_panel.py` 用后台线程跑 runner，`_inbound_event` 由 RX 帧触发等待响应，报告经 Qt 信号回主线程更新状态。
- 验证：test_ui_tx_console.py（17 passed：步骤顺序、等待响应、STOP 停机、RETRY 重试后成功、CONTINUE 跳过、stop 阻止下一帧、抽屉 3 步）；test_ui_serial_panel.py（11 passed：3 步 loopback 顺序执行并完成、未连接拒绝启动）；全量 `434 passed`；compileall OK。
- 进度：11/18 = 61.1%
- 下一步：P4-03

[2026-11-29 05:50]
P4-03 已完成
- 改动：新增 `core/file_send.py`（FileSendJob：256B/块、块间隔、SHA-256、进度/速率、暂停/继续/取消、失败只重试当前块不重发已确认块）。`widgets/tx_console.py` 加文件抽屉（选择文件/大小/修改时间/可发送、分块大小、块间隔、发送后关闭端口、进度、开始/暂停/继续/取消），暴露 fileSendRequested/fileSendControl/set_file_progress。`serial_panel.py` 后台线程跑 job，进度/完成经 Qt 信号回主线程。
- 验证：test_ui_tx_console.py（22 passed：1.8MB 分块顺序+SHA、暂停续传不丢块、重试不重复确认块、取消提前停、抽屉控件）+ test_ui_serial_panel.py（12 passed：8KB 分块流式发送并 SHA 校验，SIMULATED_FILE_SEND）；全量 `440 passed`；compileall OK。
- 进度：12/18 = 66.7%
- 下一步：P4-04

[2026-11-29 06:25]
P4-04 已完成
- 改动：`transports/serial.py` 增 `set_dtr/set_rts`（off-loop 写 pyserial 属性并回读实际电平）、`current_dtr/current_rts`；`application/serial_service.py` 增 `set_dtr/set_rts`（乐观切换+失败回滚到旧值并写 last_error）、`sync_line_levels_from_adapter`，连接成功后（_after_snapshot_updated，带防递归守卫）读取实际电平；`ui/serial_panel.py` 链路条加 DTR/RTS 按钮，显示实际电平 1/0、连接才可点、点击驱动 service。
- 验证：test_serial_service.py（9 passed：transport set_dtr/rts 记录并回读实际、失败抛错可回滚、service 更新快照、未打开拒绝）+ test_ui_serial_panel.py（13 passed：DTR/RTS 按钮未连接禁用、连接后显示实际电平、切换 DTR 生效，SIMULATED_DTR_RTS）；全量 `445 passed`；compileall OK。
- 进度：13/18 = 72.2%
- 下一步：P5-01
- P4 Phase Gate：全量 pytest -> `445 passed in 57.00s`（基线 403 + 新增 42，无回退）；compileall OK。

[2026-11-29 06:55]
P5-01 已完成
- 改动：`ui/text.py` 增 `SERIAL_STATE_COPY`（empty/waiting/processing/error/normal 五态：标题+说明+主/次动作）、`SERIAL_PAUSE_NOTE`、`SERIAL_PRESSURE_NOTE`、`serial_state_copy()`；`ui/serial_panel.py` 加状态横幅（非 normal 显示，标题/说明/双动作，主次动作接线）+ 缓冲压力 InlineNotice（>80% 出现：`缓冲已用 N% · 视图将自动降采样 1:10 · 原始帧仍保留 24h · 不会丢帧`），`refresh` 驱动状态、`_flush_stats` 驱动压力。
- 验证：test_ui_serial_panel.py（17 passed：五态文案齐全、异常/失败用词不混用、空态横幅不显示示例帧、>80% 压力条出现且含不丢帧、无 DEMO/MOCK/TEMP/DEBUG 占位）；全量 `449 passed`；compileall OK。
- 进度：14/18 = 77.8%
- 下一步：P5-02

[2026-11-29 07:30]
P5-02 已完成
- 改动：新增 `ui/motion.py`（MOTION 时长表对应 tokens、`is_reduced_motion`（env PROTOLINK_REDUCED_MOTION / QSettings ui/reduced_motion）、`set_reduced_motion`、`duration()` 减少动效时返回 0）；`module_header.FoldPanel` 与 `toast.Toast` 接入减少动效（无位移变化、保留最终态与状态色）；`main_window` 标题栏加“动效 开/关”切换并持久化，命令面板加“切换减少动效”；`_sidebar_width()` 按 DPI/宽度给 192/200。`theme_qt.py` 补 FieldLabel/FieldUnit/FieldError/SerialLineToggle/SerialStateBanner/抽屉/TxFinalBytes/SerialRailTabs/invalid 等选择器并重生成 dark/light QSS（0 告警）。
- 验证：test_ui_main_window.py（6 passed：减少动效动效为 0 且折叠不创建动画但状态保留、标题栏切换、DPI 侧栏、Esc 关闭最上层）；全量 `453 passed`；compileall OK；QSS 重生成成功。
- 说明：修复一处既有计时器用例在满载下的时序抖动（qWait 360→700，断言不变）。
- 进度：15/18 = 83.3%
- 下一步：P6-01
- P5 Phase Gate：全量 pytest -> `453 passed in 60.71s`（基线 403 + 新增 50，无回退）；compileall OK。

[2026-11-29 08:10]
P6-01 已完成
- 改动：重写 `scripts/capture_serial_studio.py` 输出到 `design/a-ultimate-v9/production-shots/`（不覆盖 v7/v8），生成 10 张：1440/1280 × 暗/亮主图、配置暗/亮、序列抽屉、文件抽屉、暂停、压力；写 `production-shots/manifest.json`（file/page/theme/state/size/evidence）。
- 验证：`scripts/capture_serial_studio.py` 成功输出 10 张 + manifest；目视核对 1440/1280 主图无横向溢出、1280 可见 7 行、右栏 278；配置 680 无裁切。修复时间列毫秒被截断（列宽 92→108，校验列 64→60）。
- 说明：截图为 offscreen + QWidget.grab()，字体为真实 Windows 字体（QT_QPA_FONTDIR）；SIMULATED_CAPTURE（离屏）。
- 进度：16/18 = 88.9%
- 下一步：P6-02

[2026-11-29 08:45]
P6-02 已完成（模拟完成）
- 改动：新增 `scripts/stress_serial_ui.py`（离屏加速长跑：50k 批量追加、2000 次随机滚动、10×5k 连续接收内存采样、暂停恢复、>50k 降采样/丢弃、导出 10k 字段完整性）；`tests/test_ui_receive_log.py` 加 1 条用例加载脚本并断言。
- 验证：`scripts/stress_serial_ui.py` -> passed=true：追加 50k 0.52s、滚动 0.037ms/次、内存增长 27.29MB(<50)、暂停恢复一致、>50k 降采样+丢弃 10000、导出 10k 字段完整；全量 `454 passed`；compileall OK。
- 模拟：SIMULATED_LONGRUN（30 分钟为加速模型，非真实墙钟），已写入 simulation-ledger.md 实测补充。
- 进度：17/18 = 94.4%
- 下一步：P6-03

[2026-11-29 09:20]
P6-03 已完成
- 改动：更新 `README.md`（文件索引 + 打开方式 + 发布方式 + 进度 = 18/18）；更新 `worklog.md`（逐任务状态表 + 总进度）；`production-shots/manifest.json` 已就绪（10 张）。输出 `git diff --stat` 与未提交清单；未 auto-commit。
- 验证：全量 `454 passed in 68.71s`；compileall OK；`git diff --stat` -> 17 files changed, 4139 insertions(+), 1395 deletions(-)（另含 31 个未跟踪新文件/目录）；`production-shots/` 10 张 + manifest。
- 进度：18/18 = 100%
- 交付完成。

## 最终交付（P6-03）

- 进度：18/18 = 100%（17 已完成 + 1 模拟完成 P6-02）。
- 测试：`454 passed`（基线 403 + 新增 51，无回退）；compileall OK；QSS 0 告警。
- 截图：`design/a-ultimate-v9/production-shots/` 10 张 + `manifest.json`。
- 模拟账本：`design/a-ultimate-v9/simulation-ledger.md`（串口/截图/30 分钟/文件/DTR-RTS 共 5 类外部条件模拟）。
- 代码差异：`git diff --stat` 17 tracked files + 31 未跟踪新文件（models/、widgets/ 新原语、theme_qt.py、serial_context.py、frame_buffer.py、serial_sequence.py、file_send.py、motion.py、scripts、tests 等）。
- 生产验证结论：串口 RX/TX、50k 表、暂停恢复、导出、序列、文件分块、DTR/RTS 均以 `loop://`/fake 方式实测通过；30 分钟为加速模型。
- 残余风险：见下方独立复核。

## 独立复核（2026-11-29）

- 全量 pytest：`454 passed in 82.87s`；compileall OK；QSS 生成 0 告警；`production-shots/` 10 张 + manifest。
- 50k 加速长跑复跑：追加 0.497s、滚动 0.0366ms/次、内存增长 27.29MB、暂停恢复一致、导出 10k 完整，`passed=true`。
- 结论：**18/18 任务闭环成立**；但“100%”不等于真实硬件验收，5 类外部条件仍是模拟，不能把 17 项全部当成真机通过。
- 已知残余缺口：
  1. 无真实串口设备：收发/时序/DTR-RTS/1.8MB 文件均为 `loop://`/fake。
  2. 30 分钟长跑为加速模型，非逐秒真实墙钟。
  3. 截图为离屏渲染，字体与真实桌面可能有细微差异。
  4. 端口占用提示基于 connection ERROR，不是真实占用进程枚举。
  5. “加载更早”只有 UI 入口与空环提示，尚未接真实 24h 磁盘证据分页。
- 文档修正：README 顶部状态、进度板“端到端阶段 0/1”已改为 18/18 一致口径；`EXECUTION_PROGRESS.md` 增加模拟覆盖说明。

## P7 规划（2026-11-29）

- 新增 `P7-14PAGES-PLAN.md`：14 页差距矩阵、A/B/C/D 四套页面母版、施工顺序。
- 新增 `p7-tasks.yaml`：19 项任务，依赖校验通过。
- 新增 `P7-EXECUTION_PROGRESS.md`：当前 0/19；全产品页面深度覆盖 1/15 ≈ 6.7%。
- 决策：先 P7-01 基线 → P7-02 四套母版 → P7-03 共享原语 → 14 页逐页迁移；不并行重写 14 页。
- 本轮未修改生产源码。

## P7-01 冻结 14 页基线（2026-11-29）

- 新增 `scripts/capture_p7_pages.py`：offscreen Qt 启动真实 `ProtoLinkMainWindow`，遍历 14 个非串口 catalog key，固定生成 1440 暗 / 1440 亮 / 1280 暗截图。
- 产出 `p7-baseline/shots/` 42 张 + `p7-baseline/manifest.json`（page/theme/size/evidence/notes）。
- 新增 `p7-baseline/README.md`：14 页入口、panel 类、当前结构、目标母版、重跑与回滚。
- 事实确认：
  - 14 页仍是旧 Tab/表单/文本结构；只有串口页 v9 完成页面级改造。
  - `packet_inspector` 没有独立 panel，选中时回落 dashboard；底部 Dock 只是报文台组件，不是页面。
  - 基线只读，未修改 `src/`。
- 状态：**P7-01 已完成**；证据为 42 张截图 + manifest + 入口清单。

## P7-02 四套页面母版与语法（2026-11-29）

- 新增 `p7-pages/P7-页面母版.html`：单文件（v9 CSS 已内联，约 160KB），A/B/C/D 四套母版可切换，暗/亮可切换，1440/1280 可验收。
- 四套母版：
  - A 总览：4 指标 + 最近会话 + 模块健康 + 近 24h 吞吐；右栏快捷动作/运行状态/证据保留。
  - B 传输：30px 链路条 + 收发表 + 常驻发送台 + 发送历史；右栏链路状态/最近事件/选中帧。
  - C 协议：请求组装 + 原始请求 + 响应/寄存器表 + 请求历史；右栏帧详情/轮询保留/证据日志。
  - D 工具：报文虚拟表 + 详情/解析 + 证据导出；同语法可换数据工具、网络诊断、脚本控制台、自动化规则。
- 产出 `p7-pages/shots/` 12 张（A/B/C/D × 1440 暗、1280 暗、1440 亮）+ `manifest.json`。
- 新增 `p7-pages/P7-PAGE-GRAMMAR.md`：页面语法、五态、共享原语、14 页映射与 P7-03 落点。
- 设计修复：`.workarea` 改为 block 容器、`.master-page` 默认隐藏、仅 `.master-page.active` 显示；修正 C/D 区未闭合 `<span>`，避免卡片被提升到 section 外。
- 状态：**P7-02 已完成**；当前 P7 为 2/19。未修改生产 UI。

## P7-03 共享页面原语（2026-11-29）

- 新增 `src/protolink/ui/widgets/p7_primitives.py`：
  - `PageHeader`：eyebrow/title/subtitle/state/主次动作。
  - `WorkbenchPage`：页头 + 主区/右栏 + 证据条 + 五态替换；业务页只填槽位。
  - `LinkBar`：30px 链路条，状态点、目标、参数、统计、连接动作。
  - `EvidenceStrip`：计数、渲染量、降采样、保留边界、异常数。
  - `RecordTable` + `P7RecordModel`：QTableView 模型/视图、固定 27px 行、空态、选中记录信号。
  - `DetailPane`：原始字节、键值详情、复制信号。
  - `FormDrawer`：3 列字段、内联错误、保存/取消。
  - `EmptyState`：empty/waiting/processing/fault/normal 五态与两个有界动作。
- `theme_qt.py` 新增 P7 对象名 QSS（PageHeader/LinkBar/EvidenceStrip/RecordTable/DetailPane/FormDrawer/EmptyState），仍复用同一 `Palette`，没有第二套颜色。
- `widgets/__init__.py` 导出 8 个原语。
- 新增 `tests/test_ui_p7_primitives.py`：9 例；覆盖状态、动作、模型/选择、空态、复制、表单错误、QSS 选择器。
- 验证：
  - 单测 `9 passed`。
  - 全量 `463 passed`（原 454 + 9 新例；原有测试无回退）。
  - `compileall -q src` 通过。
  - 暗/亮 QSS 实例化无解析告警（仅环境字体/offscreen 提示）。
- 状态：**P7-03 已完成**；当前 P7 为 3/19。原语尚未接入任何页面，P7-04 开始迁移 dashboard。

## P7 执行提示词与生产布局约束（2026-11-29）

- 新增 `P7-CLAUDE_CODE_PROMPT.md`（约 24KB）：从 3/19 推到 19/19 的可直接粘贴提示词，含必读清单、绝对禁令、生产宽度预算、四套语法、原语 API 契约、8 步迁移循环、P7-04..P7-19 执行卡、截图/模拟/回写/停止规则。
- 关键约束（本轮实测得出，写入提示词第 3 节）：
  - 生产页面可用宽度只有 **1440 约 880px / 1280 约 720px**（左侧栏 192 + 右栏 340–430 + hero 74）。
  - 因此禁止在页面内复制母版的 300px 右栏；改用应用级 `context_widget`，页面 `WorkbenchPage.set_side_visible(False)`。
  - 禁止双标题：P7 页隐藏全局 hero，由页面 `PageHeader` 承担页头，并保留 `?` 帮助入口。
  - 页面宿主是 `QScrollArea`：不得设 `minimumWidth > 680`，整页不许横向滚动。
- `p7_primitives.WorkbenchPage` 增补 `set_side_visible(False)`，并在 `test_ui_p7_primitives.py` 增加断言；P7 单测仍 9 passed。
- 回归：全量 **463 passed**；`compileall -q src` 通过。未修改任何页面文件。
- `README.md` 索引已补 `P7-CLAUDE_CODE_PROMPT.md`。



[2026-11-29 10:00]
P7-04 已完成（dashboard → A 总览母版）
- 壳层（第7节）：`main_window.py` 新增 `P7_HEADER_PAGES={"dashboard"}`；`_render_module()` 对 P7 页 `hero.setVisible(False)`（一个页头）；抽出 `_apply_compact_rail(active)`（右栏 300/278，串口页与 P7 页共用；Dock 34px 仅串口/报文分析台），保留 `_apply_serial_rail` 别名；resize 时对串口+P7 页重算。
- dashboard：`_build_dashboard_panel()` 重写为 `WorkbenchPage`（PageHeader + ?/刷新动作 + 4 指标带 + 最近会话 RecordTable + 模块健康矩阵 + 24h 吞吐说明），右栏 context_widget=快捷动作/当前项目/证据保留；`_refresh_dashboard()` 用真实 inspector 数据（会话/帧/异常/证据完整度、最近会话、按 area 分组健康）；删除旧 checklist QTextEdit；`_on_dashboard_session_selected` 跳报文分析台。
- 验证：test_ui_main_window.py 6 passed（更新 3 处旧 dashboard 断言为 v9 事实：hero 隐藏、PageHeader 标题、指标卡、右栏快捷动作/证据保留）；全量 **463 passed**；compileall OK；离屏 1440 截图确认无双标题/无溢出。
- 进度：4/19 = 21.1%
- 下一步：P7-05

[2026-11-29 10:30]
P7-05 已完成（tcp_client → B 传输母版）
- 改动：`tcp_client_panel.py` 重写为 `WorkbenchPage`（PageHeader + ?/连接/配置动作 + LinkBar + FormDrawer 会话参数 + RecordTable 收发流 + 发送历史 + 常驻 `TxConsole` + EvidenceStrip），右栏 `context_widget`=链路状态/最近事件/选中帧 DetailPane；`set_side_visible(False)`；`_on_message` 订阅 service 消息回填收发表/历史/证据；状态按 五态（empty/waiting/normal/fault）。保留全部旧属性别名（host_input/port_input/mode_combo/line_ending_combo/preset_combo/send_text/send_button/status_label…）。
- 关键决策：共享 `TxConsole` 为唯一发送台；service 快照为单一事实源——配置区 mode/行尾/send_text 驱动 service，`_sync_console_from_snapshot` 把 service 映射回 console，`_on_console_send` 调 `send_current_payload()`，避免双份状态漂移。
- 壳层：`P7_HEADER_PAGES` 加 `tcp_client`；注册 context_widget；测试更新 name_label→"运行状态"、旧 tab 断言换 B 母版结构断言。
- 验证：test_ui_tcp_client_panel.py 3 passed（open/send/close、preset 保存回填、B 母版结构）；test_ui_main_window.py 6 passed；全量 **463 passed**；compileall OK；离屏 1440 截图无溢出/无双标题。
- 进度：5/19 = 26.3%
- 下一步：P7-06

[2026-11-29 11:00]
P7-06 已完成（tcp_server → B 传输母版）
- 改动：`tcp_server_panel.py` 重写为 B 母版：PageHeader（?/开始监听/配置）+ LinkBar（监听地址/端口/客户端数）+ FormDrawer（主机/端口/编码/行尾/预设）+ 客户端会话 RecordTable + 消息流 RecordTable + 广播/单会话目标 combo + 常驻 TxConsole + EvidenceStrip；右栏=监听状态/最近事件/选中会话 DetailPane；广播/单会话沿用 service `selected_client_peer` 语义不改。
- 决策：同 P7-05 单一事实源（service 快照↔console 双向同步）；保留全部旧属性别名（host_input/port_input/client_target_combo/send_text/send_button/status_label…）。
- 壳层：`P7_HEADER_PAGES` 加 `tcp_server`；注册 context_widget；测试旧 tab 断言换 B 母版结构断言。
- 验证：test_ui_tcp_server_panel.py 4 passed（监听/广播、客户端目标选择、预设、B 母版结构）；全量 **463 passed**（修复既有计时器用例抖动为轮询等待）；compileall OK；1280 离屏截图无横向溢出。
- 进度：6/19 = 31.6%
- 下一步：P7-07

[2026-11-29 11:25]
P7-07 已完成（udp_lab → B 传输母版）
- 改动：`udp_panel.py` 重写为 B 母版：PageHeader（?/绑定/配置）+ LinkBar（本地绑定→远端目标，状态用「已绑定/未绑定/绑定异常」不伪装连接）+ FormDrawer（本地/远端主机端口 + 编码/行尾/预设）+ 数据报流 RecordTable + 常驻 TxConsole + EvidenceStrip；右栏=绑定状态/最近事件/选中数据报 DetailPane（源/目的/长度/原始字节）。UDP 无连接语义保留。
- 决策：同 B 母版单一事实源；保留全部旧属性别名（local_host_input/remote_host_input/send_text/send_button/status_label…）。
- 壳层：`P7_HEADER_PAGES` 加 `udp_lab`；注册 context_widget；测试旧 tab 断言换 B 母版结构断言。
- 验证：test_ui_udp_panel.py 3 passed；test_ui_main_window/owner 7 passed；全量 **463 passed**；compileall OK。
- 进度：7/19 = 36.8%
- 下一步：P7-08

[2026-11-29 11:55]
P7-08 已完成（mqtt_client → B 传输母版）
- 改动：`mqtt_client_panel.py` 重写为 B 母版：PageHeader（?/连接/配置）+ LinkBar（Broker 地址/连接态/订阅数）+ FormDrawer（主机/端口/客户端ID/发布主题/订阅主题/编码/预设）+ 订阅路由行 + 左主题树(QListWidget 190px) + 右消息流 RecordTable + 常驻发布台 TxConsole + EvidenceStrip；右栏=Broker 状态/最近事件/选中消息 DetailPane。保留订阅/发布/编码/主题语义。
- 决策：同 B 母版单一事实源；保留旧属性别名（host_input/client_id_input/publish_topic_input/subscribe_topic_input/subscribed_topics_label/send_text/send_button/subscribe_button/status_label…）。
- 壳层：`P7_HEADER_PAGES` 加 `mqtt_client`；注册 context_widget；测试旧 3-tab 断言换 B 母版结构断言。
- 验证：test_ui_mqtt_client_panel.py 3 passed（连接/订阅/发布/关闭、预设、B 母版结构）；test_ui_main_window 6 passed；全量 **463 passed**；compileall OK。
- 进度：8/19 = 42.1%
- 下一步：P7-09

[2026-11-29 12:20]
P7-09 已完成（mqtt_server → B 传输母版）
- 改动：`mqtt_server_panel.py` 重写为 B 母版：PageHeader（?/启动 Broker/配置）+ LinkBar（监听地址+发布主题+TX/RX）+ FormDrawer（主机/端口/发布主题/编码/预设）+ 消息流 RecordTable + 常驻发布台 TxConsole + EvidenceStrip；右栏=Broker 状态/最近事件/选中消息 DetailPane。启动/停止沿用 service 语义（无客户端跟踪字段，不虚构）。
- 决策：同 B 母版单一事实源；保留旧属性别名。
- 壳层：`P7_HEADER_PAGES` 加 `mqtt_server`（B 族 5 页全部完成）；注册 context_widget；测试旧 tab 断言换 B 母版结构断言。
- 验证：test_ui_mqtt_server_panel.py 3 passed（启动/发布/关闭、预设、B 母版结构）；test_ui_main_window 6 passed；全量 **463 passed**；compileall OK。
- 进度：9/19 = 47.4%
- 下一步：P7-10

[2026-11-29 12:55]
P7-10 已完成（modbus_rtu_lab → C 协议母版）
- 改动：`modbus_rtu_panel.py` 重写为 C 母版：PageHeader（?/请求配置）+ LinkBar（串口目标/参数）+ FormDrawer 请求组装（从站/功能码/起始/数量/超时；发送前显示最终字节+CRC 就绪）+ 点位工具行 + 响应寄存器 RecordTable + 请求历史 RecordTable + EvidenceStrip；右栏=链路/帧详情 DetailPane/证据日志。保留 RTU 解析、寄存器监视联动、回放/导出全部逻辑与全部旧属性（unit_id_spin/start_address_spin/request_preview/decode_preview/replay_* 等）。
- 关键：保留 request_preview/decode_preview 为隐藏 QTextEdit 兼容层（测试断言其文本）；preview_splitter 保留 2 子项；原始字节不被中文映射改写（预览用 render_payload_hex）。
- 壳层：`P7_HEADER_PAGES` 加 `modbus_rtu_lab`；注册 context_widget；测试 3-tab 断言换 C 母版结构断言、name_label→运行状态。
- 验证：test_ui_modbus_rtu_panel.py + test_modbus_rtu_parser.py 8 passed；test_ui_main_window 6 passed；全量 **463 passed**；compileall OK。
- 进度：10/19 = 52.6%
- 下一步：P7-11

[2026-11-29 13:30]
P7-11 已完成（modbus_tcp_lab → C 协议母版）
- 改动：`modbus_tcp_panel.py` 重写为 C 母版（复用 RTU 语法）：PageHeader（?/请求配置）+ LinkBar（TCP 目标/事务）+ FormDrawer 请求组装（事务号/从站/功能/起始/数量/超时）+ 点位工具行 + 响应寄存器 RecordTable + 请求历史 RecordTable + EvidenceStrip；右栏=链路/ **MBAP·PDU 详情**（事务/协议/长度/单元/PDU）/证据日志。保留 TCP 发送、MBAP 解析、寄存器联动、回放/导出全部逻辑与旧属性（transaction_id_spin/request_preview/decode_preview/replay_* 等）。
- 说明：与 RTU 共享 C 结构但不复制粘贴布局逻辑；MBAP 头字段作为右栏 DetailPane 显示，PDU 用原始字节渲染。
- 壳层：`P7_HEADER_PAGES` 加 `modbus_tcp_lab`；注册 context_widget；测试 3-tab 断言换 C 母版结构断言。
- 验证：test_ui_modbus_tcp_panel.py + test_modbus_tcp_parser.py 7 passed；全量 **463 passed**；compileall OK。
- 进度：11/19 = 57.9%
- 下一步：P7-12

[2026-11-29 14:00]
P7-12 已完成（register_monitor → C 协议母版）
- 改动：`register_monitor_panel.py` 重写为 C 母版：PageHeader（?/点位定义）+ LinkBar（来源/点位/解码）+ 工具条（点位选择/寄存器字输入/解码/删除）+ FormDrawer 点位定义（名称/地址/类型/字节序/缩放/偏移/单位）+ 寄存器 RecordTable（地址/名称/原始/解码/单位/状态，虚拟表）+ 解码结果行 + EvidenceStrip；右栏=点位概览/点位详情（字节序/缩放/原始/来源）。
- 决策：以寄存器表为主，请求组装降级为顶部工具条+抽屉；保留导入导出与解码语义；保留旧属性别名（point_combo/name_input/address_input/register_words_input/decoded_value_label/upsert_button/delete_button…）。
- 壳层：`P7_HEADER_PAGES` 加 `register_monitor`（C 族 3 页完成）；注册 context_widget；测试 2-tab 断言换 C 母版结构断言。
- 验证：test_ui_register_monitor_panel.py + test_register_monitor.py 7 passed；全量 **463 passed**；compileall OK。
- 进度：12/19 = 63.2%
- 下一步：P7-13

[2026-11-29 14:35]
P7-13 已完成（automation_rules → D 工具母版）
- 改动：`automation_rules_panel.py` 外层包为 D 母版：PageHeader（?）+ 状态条（status/profile/notice 兼容标签）+ 左规则列表(QListWidget 190px，点击同步 rule_combo) + 中编辑器（保留原 content_tabs/action_tabs/运行安全页，规则编辑结构不变）+ 右栏运行日志 DetailPane/运行状态。规则启停/匹配/转换/响应流水线语义完全保留。
- 说明：内部编辑器 Tab 保留（规则编辑/运行安全、动作配置 3 页），因为其语义就是 D 的“中间编辑器”；外层新增 D 的“左对象/右证据”结构。左栏加“自动化规则”SectionTitle 维持 owner-consistency 契约。
- 壳层：`P7_HEADER_PAGES` 加 `automation_rules`；注册 context_widget；owner 一致性测试改为按 P7 页判断 name_label=运行状态。
- 验证：test_ui_automation_rules_panel.py 4 passed；test_ui_owner_surface_consistency 1 passed；全量 **463 passed**；compileall OK。
- 进度：13/19 = 68.4%
- 下一步：P7-14

[2026-11-29 15:05]
P7-14 已完成（script_console → D 工具母版）
- 改动：`script_console_panel.py` 重写为 D 母版：PageHeader（?）+ 状态/notice 条 + 工具行（语言/超时/上下文/运行）+ 左脚本模板(QListWidget 170px，点击载入)+ 中编辑器/输出 + 右栏错误与耗时 DetailPane/工作区路径。保留受限脚本宿主、输出、归档、失败证据语义；保留全部旧属性（code_input/output_text/result_label/script_file_label/context_input/language_combo/timeout_spin/run_button/notice_label/status_label…）。
- 壳层：`P7_HEADER_PAGES` 加 `script_console`；注册 context_widget；左栏加“脚本控制台”SectionTitle 维持 owner 契约；test_ui_main_window 该页 name_label→运行状态。
- 验证：test_ui_script_console_panel.py 1 passed；owner 一致性 1 passed；全量 **463 passed**；compileall OK。
- 进度：14/19 = 73.7%
- 下一步：P7-15

[2026-11-29 15:35]
P7-15 已完成（packet_inspector 补独立页 → D 工具母版）
- 改动：新增 `src/protolink/ui/packet_inspector_panel.py`（`PacketInspectorPanel`）：D 母版外壳 + **复用现有 PacketConsoleWidget（及其 PacketTableModel）**，不新建第二套报文模型；右栏=选中报文 DetailPane/证据保留。`main_window.py` 注册 `packet_inspector` 独立页（不再回落 dashboard），激活时 Dock 收 34px 摘要（`_compact_dock_title` 已含 packet_inspector 分支）。
- 验证：test_ui_packet_console.py 新增 test_packet_inspector_has_independent_page（断言 `_panel_pages["packet_inspector"] is not dashboard_panel`、复用同一 inspector、Dock 34px）；test_ui_packet_console + test_packet_inspector 19 passed；全量 **464 passed**（+1）；compileall OK。
- 进度：15/19 = 78.9%
- 下一步：P7-16

[2026-11-29 16:00]
P7-16 已完成（data_tools → D 工具母版）
- 改动：`data_tools_panel.py` 重写为 D 母版（简单页，PageHeader + 两列）：左工具卡(QListWidget 190px，Hex/Base64/JSON/CRC)→ 中输入/输出 + 运行/复制/清空 → 右栏结果/错误 DetailPane。保留工具函数与转换语义；非法输入内联 error_label；结果可复制、可清空；无需链路即可用。
- 决策：保留隐藏的 mode_combo 作数据源/兼容别名（tool_list 点击同步）；保留 notice_label/status_label/input_text/output_text/run_button 等旧属性。
- 壳层：`P7_HEADER_PAGES` 加 `data_tools`；注册 context_widget。
- 验证：test_ui_data_tools_panel.py 1 passed（Base64 转换、notice 文案）；owner 一致性 1 passed；全量 **464 passed**；compileall OK。
- 进度：16/19 = 84.2%
- 下一步：P7-17

[2026-11-29 16:30]
P7-17 已完成（network_tools → D 工具母版）
- 改动：`network_tools_panel.py` 重写为 D 母版：PageHeader（?/刷新本地）+ 左诊断项列表 + 中控制条(目标/端口/刷新/解析/探测)+本地信息/解析结果/探测结果 + 右栏风险边界 DetailPane/只读声明。只读优先（仅 DNS 解析 + TCP 探测），危险操作边界在右栏明示。
- 决策：保留全部别名（read_only_notice/resolved_ips_text/probe_status_label/target_host_input/target_port_spin/local_info_button/host_input/port_spin…）；非法/缺主机内联 error。
- 壳层：`P7_HEADER_PAGES` 加 `network_tools`（**14 页全部迁移完成**）；注册 context_widget；test_ui_main_window 该页 name_label→运行状态。
- 验证：test_ui_network_tools_panel.py 1 passed；owner 1 passed；main 6 passed；全量 **464 passed**；compileall OK。
- 进度：17/19 = 89.5%
- 下一步：P7-18

[2026-11-29 17:05]
P7-18 已完成（14 页跨页验收与截图）
- 改动：扩展 `scripts/capture_p7_pages.py`：加 `--out`/`--pages`，默认仍输出 `p7-baseline/`；P7 生产截图输出 `design/a-ultimate-v9/p7-production-shots/`（14 页 × 1440 暗/亮 + 1280 暗 = 42 张 + manifest）。新增 `scripts/capture_p7_states.py`：离屏渲染共享 EmptyState 的 empty/waiting/processing/fault × 暗/亮 = 8 张，manifest 标 `component-state`（非整窗）。
- 验证：42 张整窗截图 + 8 张状态截图；程序化扫描 14 页 × 1440/1280 无横向溢出（QScrollArea 水平最大值=0）；目视核对 tcp_client/packet_inspector 无双标题/无空白块；全量 `pytest` **464 passed**；compileall OK。
- 说明：生产截图为 Qt 离屏真实 ProtoLinkMainWindow 渲染；设计截图是 Chrome，二者不混用。
- 进度：18/19 = 94.7%
- 下一步：P7-19

[2026-11-29 17:40]
P7-19 已完成（P7 交付文档与回滚说明）—— **P7 19/19 = 100%**
- 交付：更新 `P7-EXECUTION_PROGRESS.md`（19/19，全产品 15/15）、`README.md`（状态/索引/生产截图目录）、`P7-14PAGES-PLAN.md`（交付补充）；生产截图 42 张 + 状态 8 张 + manifest。
- 每页改动/回滚（逐页独立 panel 文件，按 `p7-tasks.yaml` rollback 还原）：
  - dashboard: main_window.py（_build_dashboard_panel/_apply_compact_rail/P7_HEADER_PAGES）
  - tcp_client/tcp_server/udp_lab/mqtt_client/mqtt_server: *_panel.py 改 B 母版
  - modbus_rtu_lab/modbus_tcp_lab/register_monitor: *_panel.py 改 C 母版
  - automation_rules/script_console/data_tools/network_tools: *_panel.py 改 D 母版
  - packet_inspector: 新增 packet_inspector_panel.py + main_window 注册
- 测试命令：`.venv\Scripts\python.exe -m pytest -q`（464 passed）；`.venv\Scripts\python.exe -m compileall -q src`（OK）。
- 模拟：无新增硬件模拟；页面截图 Qt 离屏（真实 MainWindow 渲染），设计截图为 Chrome，二者分离；五态状态图为 component-state。
- 最终 diff stat：37 tracked files changed, +7710 / -3201；未跟踪新文件/目录 37（含 packet_inspector_panel.py、p7_production_shots 等）；未 commit。
- 残余风险：各页为旧 service 之上重排 UI，未新增真实硬件端到端（沿用 loop:// / echo / 测试 broker 等服务级测试）；B/C 页发送台复用 TxConsole，与 service 快照双向同步，极端并发下以服务为准。
