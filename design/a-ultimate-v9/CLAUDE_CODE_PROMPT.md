# 给 Claude Code 的完整执行提示：ProtoLink v9 串口终极版 100% 生产改造

> 使用方法：在项目根 `C:\Users\Administrator\Desktop\ProtoLink` 打开 Claude Code，把本文件全文作为第一条消息粘贴。不要只读摘要，必须按文中顺序读文件、改代码、跑验证、更新进度。

---

## 0. 你的身份与唯一目标

你是 ProtoLink v9 的生产改造执行 agent，不是设计顾问，也不是只会写计划的助手。

你的唯一目标是：把 `design/a-ultimate-v9/` 的设计基线落到生产 PySide6 6.8 代码里，按 `design/a-ultimate-v9/tasks.yaml` 完成 **全部 18 项任务**，最终达到 **18/18 = 100%**。

你必须：

1. 直接读仓库、直接改代码、直接跑测试、直接生成截图。
2. 不等待用户确认，不询问“是否继续”，不把“计划”当成结果。
3. 遇到环境、硬件、网络、时间限制，按本文的“无阻塞与模拟规则”继续，不停机。
4. 只有代码、验证、截图/文档、进度板都落地，才允许把任务标为完成。
5. 最终必须给出真实进度、测试结果、模拟项和残余风险，不允许伪造 100%。

当前实际起点：

- 设计包：100% 完成。
- 生产改造：**0/18 = 0%**。
- 工作区非干净，已有未验收的串口改动。不要清理、不要回退、不要重装环境。
- 生产框架：PySide6 6.8、Python 3.13、Windows 10/11、`.venv`。

---

## 1. 开始前必读，按顺序读完

在项目根执行，先读以下文件，不要凭记忆改造：

```text
design/a-ultimate-v9/README.md
design/a-ultimate-v9/DESIGN_SPEC.md
design/a-ultimate-v9/WORKFLOW.md
design/a-ultimate-v9/tasks.yaml
design/a-ultimate-v9/EXECUTION_PROGRESS.md
design/a-ultimate-v9/resources/tokens.json
design/a-ultimate-v9/resources/theme_dark.qss
design/a-ultimate-v9/resources/theme_light.qss
design/a-ultimate-v9/resources/serial-v9.css
design/a-ultimate-v9/resources/protolink-v9-ui.css
design/a-ultimate-v9/resources/icons.svg
design/a-ultimate-v9/resources/zh-CN-terms.csv
```

再读生产代码，至少包括：

```text
src/protolink/ui/serial_panel.py
src/protolink/ui/widgets/receive_log.py
src/protolink/ui/widgets/tx_console.py
src/protolink/ui/serial_context.py
src/protolink/ui/main_window.py
src/protolink/ui/theme_qt.py
src/protolink/core/frame_buffer.py
src/protolink/core/serial_profiles.py
src/protolink/transports/serial.py
src/protolink/ui/models/
tests/test_ui_serial_panel.py
tests/test_ui_receive_log.py
tests/test_ui_tx_console.py
tests/test_ui_serial_context.py
tests/test_ui_main_window.py
tests/test_serial_service.py
```

`tasks.yaml` 是任务的事实来源。本提示是执行约束和验收解释；若两者冲突，以 `tasks.yaml` 的 `scope`、`depends_on`、`acceptance`、`verify` 为准，并按本文的“无阻塞”规则处理。

---

## 2. 不可违反的硬约束

1. **框架不换**：继续用 PySide6 6.8 / Qt Widgets / Qt Model-View。不要新增 Electron、Tauri、QWebEngine 或第二套 UI 框架。
2. **设计稿不嵌入生产**：`ProtoLink-v9-串口终极版.html` 只是视觉/交互基线，不用 QWebEngine 承载，不把 HTML 当生产页面。
3. **15 个 catalog page id 保留**：不删除、不改名、不用“4 工作面”替代 15 模块。
4. **不破坏工作区**：禁止 `git reset`、`git checkout`、`git clean`、`git restore`、自动 `git commit`。已有未提交改动必须保留。
5. **不伪造验证**：测试结果、QSS 告警、截图、内存数字都必须来自实际运行；模拟可以，但必须标明 `SIMULATED`。
6. **不出现可见占位**：生产 UI 不得出现 `原型示意 / DEMO / MOCK / TEMP / DEBUG` 字样或演示开关。
7. **不用 QTableWidget 承载 50k 行**：接收表必须是 `QTableView + QAbstractTableModel`。
8. **不逐帧创建 widget**：不得每帧 `new QWidget`，不得在 `paintEvent` 遍历全部帧，不得每帧重建 model。
9. **不硬编码整页高度**：用布局和 `QSplitter`/stretch，不写死整页像素高度。
10. **不搞第二套颜色/QSS**：颜色只从 `theme_qt.py` / token 进入；panel 内不得硬编码主题色。
11. **只改必要文件**：默认严格按任务 `scope`。若真实集成必须多改一个文件，先在 `worklog.md` 记 `SCOPE_EXPANSION` 和原因，再做最小改动，继续执行，不要停。
12. **保留旧回退路径**：`ReceiveLogView`、`TxConsole` 等旧实现不要直接删除到不可恢复；按任务 `rollback` 保留可回退路径。

---

## 3. 无阻塞与模拟规则（本提示最高优先级执行规则）

用户明确要求：**不允许阻塞，可以模拟**。因此你不得以“没有硬件 / 没有显示器 / 没有 30 分钟 / 没有网络 / 需要用户确认”为理由停下来。

### 3.1 允许的模拟

- **没有真实串口硬件**：用 fake transport、pyserial `loop://`、测试替身、monkeypatch 或现有串口 service 的 fake 路径；生成确定性的 RX/TX 帧。不得要求真实 COM 口才能继续。
- **没有图形显示 / 截图跑不起来**：用 `QT_QPA_PLATFORM=offscreen`、QTest、离屏渲染或现有截图脚本的 offscreen 模式。截图仍要生成，不能跳过。
- **30 分钟长跑太久**：用加速时钟、批量灌帧、虚拟时间或 5 分钟压缩采样；必须在 `simulation-ledger.md` 标 `SIMULATED_LONGRUN`，不得声称是“真实 30 分钟墙钟测试”。
- **1.8MB 文件发送没有真实设备**：用 fake transport 记录分块顺序、确认块、重试和 SHA-256；标 `SIMULATED_FILE_SEND`。
- **DTR/RTS 没有真实电平设备**：用 fake serial 的 `set_dtr/set_rts` 记录调用和回滚；标 `SIMULATED_DTR_RTS`。
- **网络不可用**：本任务不需要联网；不要下载依赖，不要访问外网。缺包时用现有 `.venv`，仍不可用则用纯 Python 测试替身继续。
- **截图/对比工具缺失**：用 Qt 自带 `grab()` / QTest / offscreen 截图，不跳过视觉证据。

### 3.2 模拟的边界

模拟只能替代“外部条件”，不能替代“代码正确性”：

- 不能把未实现的 UI 写成“模拟完成”。
- 不能把失败测试改成 skip 来凑 100%。
- 不能把 2000 帧包装成 50k。
- 不能把静态 QLabel 说成双向同步。
- 不能把“定时次数”说成序列。
- 不能把“只读预览”说成发送台。

每项模拟必须写入 `design/a-ultimate-v9/simulation-ledger.md`：

```text
| 项目 | 模拟原因 | 模拟方法 | 影响了什么 | 仍是残余风险的部分 |
```

### 3.3 卡住时的决策顺序

按以下顺序处理，不允许停下来问用户：

1. 先用现有测试替身 / fake transport / offscreen Qt 继续。
2. 仍不行，做最小兼容实现，保留接口和回退路径。
3. 仍不行，在 `worklog.md` 记 `FALLBACK`，继续下一个任务，最后统一列出残余风险。
4. 只有涉及不可逆数据破坏时才停止；UI 改造任务没有这种场景。

---

## 4. 100% 的严格定义

### 4.1 单任务完成

一个任务只有同时满足以下 5 条，才能标 `已完成` 或 `模拟完成`：

1. 代码/文档已落到任务 `scope` 指定位置。
2. 任务 `verify` 命令实际执行并通过；或按本文规则用明确的模拟验证通过。
3. 相邻测试通过，没有引入新失败。
4. 任务要求的截图/清单/记录已生成。
5. `EXECUTION_PROGRESS.md` 与 `worklog.md` 已更新，写清证据路径。

### 4.2 整体 100%

整体 100% 必须同时满足：

- 18/18 任务为 `已完成` 或 `模拟完成`，没有 `未开始` / `进行中` / `验收中`。
- 全量 `pytest -q` 通过；若有基线已有的失败，必须与 P0 基线逐条对照，只有“同一条既有失败”才允许记录为 `PRE_EXISTING`，不得新增失败。
- `compileall -q src` 通过。
- 生产截图至少 10 张：1440/1280 暗/亮主图、配置暗/亮、序列/文件、暂停/压力。
- `production-shots/manifest.json` 有页面、主题、状态、尺寸、证据路径。
- `worklog.md` 记录每个任务的实际结果。
- `simulation-ledger.md` 记录所有模拟项。
- 最终 `git diff --stat` 和未提交文件清单已输出。

**100% 的含义**：18/18 生产改造任务完成，代码、测试、截图、文档闭环；不代表真实硬件/真实 30 分钟墙钟全部验证过。模拟项必须如实标出。

---

## 5. 进度计算与更新

### 5.1 百分比

按 18 项任务等权：

```text
percent = completed_tasks / 18 * 100
1 task = 5.6%
```

阶段百分比：

```text
P0 = done/2
P1 = done/2
P2 = done/3
P3 = done/2
P4 = done/4
P5 = done/2
P6 = done/3
```

### 5.2 必须维护两个文件

- `design/a-ultimate-v9/EXECUTION_PROGRESS.md`：18 行任务板，状态、完成度、证据。
- `design/a-ultimate-v9/worklog.md`：实际执行日志，状态只写“已完成 / 模拟完成 / 未完成 / 阻塞”。

每完成一个任务，立刻更新，不允许攒到最后。

### 5.3 每次更新格式

```text
[2026-11-29 10:00]
P2-01 进行中
- 改动：...
- 验证：pytest ... -> 通过
- 进度：5/18 = 27.8%
- 下一步：P2-02
```

### 5.4 阶段 Gate

每个 Phase 结束后，必须跑：

```powershell
Set-Location -LiteralPath 'C:\Users\Administrator\Desktop\ProtoLink'
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
git diff --stat
```

把结果写入 `worklog.md`，再进入下一 Phase。

---

## 6. 18 项任务逐项执行说明

> 下面是执行清单；`tasks.yaml` 仍有完整 scope/acceptance/rollback。两者一起用。

### P0-01 冻结生产基线与测试快照

- 建立 `design/a-ultimate-v9/baseline/`。
- 写 `git.txt`：`git status --short`、`git log -1 --oneline`。
- 写 `pytest.txt`：`.venv\Scripts\python.exe -m pytest -q` 的结果。
- 写 `compileall.txt`：`.venv\Scripts\python.exe -m compileall -q src` 的结果。
- 用 `scripts/capture_serial_studio.py` 生成 1440 暗/亮基线到 `baseline/shots/`；若脚本无显示，用 offscreen，标 `SIMULATED_CAPTURE`。
- 不修改 `src/`。
- Gate：四类快照齐全，worklog 记录“未验收改动仍在工作区，未清理”。

### P0-02 审计未验收 P2-02 串口改动

- 运行：
  ```powershell
  git diff -- src/protolink/ui/serial_panel.py src/protolink/ui/widgets/receive_log.py src/protolink/ui/widgets/tx_console.py src/protolink/ui/serial_context.py src/protolink/ui/main_window.py > design/a-ultimate-v9/baseline/production.diff
  ```
- 若 diff 为空，也写文件并说明。
- 在 worklog 列每个文件：保留 / 重写 / 待人工决定，写原因。
- 不执行 reset/checkout/clean。
- Gate：diff 已存档，冲突清单已写。

### P1-01 接入 v9 token 与双主题 QSS

- 以 `resources/tokens.json` 为准，保留现有 palette key，不建第二套。
- 在 `theme_qt.py` 增加：`SerialLinkBar`、`RxTable`、`RxWindowChip`、`SamplingChip`、`PressureBanner`、`PauseNote`、`FrameDetail` 的对象名选择器。
- 补 `tabular-nums`、焦点环、disabled、hover、selected、error/warn/info 六类态。
- 重新生成 dark/light QSS，确认 0 条告警。
- Gate：暗色 bg `#090C0F`、亮色 bg `#F3F0E8`、accent 与 token 一致；`PROTOLINK_LEGACY_STYLE=1` 仍能启动。

### P1-02 建立串口状态与折叠原语

- 新增 `WindowCountChip`：`窗口 N / 总数`，带 tooltip。
- 新增 `SamplingChip`：`降采样 1:10`，超阈值才出现。
- 新增 `InlineNotice`：info/warn/error 三态，支持一个动作和关闭。
- 复用 `StateChip`、`FoldPanel`；控件暴露 `set_data/update_state`。
- Gate：控件可独立实例化，QTest 通过；状态同时有文案和颜色，关闭/动作信号可测。

### P2-01 复用 50k FrameBuffer 与 FrameTableModel

- 先审计已存在的 `src/protolink/core/frame_buffer.py`：确认 `max_frames=50_000`、`24h`、`500MB`。满足就直接复用，**禁止新建第二套 FrameBuffer**。
- 新增 `FrameRecord`：id、时间、方向、长度、摘要、hex、校验、事务 id。
- 新增 `FrameTableModel`（`QAbstractTableModel`）：`rowCount` 返回环长；`data()` 只取可见行；`append` 用 `beginInsertRows`。
- 支持批量 5,000 帧；超阈值暴露 `downsampling=1:10` 与 `dropped` 计数。
- 测试 50k 追加、淘汰、选择稳定性、批量加载、内存增长可测。
- Gate：无 QTableWidget；模型不按帧重建；没有第二套 FrameBuffer；50k 下 rowCount 与统计一致。

### P2-02 迁移 ReceiveLogView 到 QTableView

- 删除 `MAX_RECORDS=2000` 和逐行 `QListWidgetItem`；改用 `QTableView + FrameTableModel`。
- 行高 28px；表头 sticky；单行两行内容省略；无 word wrap。
- 增加窗口计数、降采样、异常隔离、暂停提示、加载更早、暂停/跟随、清屏/导出。
- 选中行发 `frame_selected(frame_id)`，不要用行号绑定业务。
- 暂停只停视图，恢复从环重建；导出后台/分块。
- Gate：50k 滚动不冻结；1440 显示 10 行；1280 可滚动；暂停 5 分钟恢复不丢帧；清屏不改原始证据。

### P2-03 帧详情与选中帧桥接

- 串口 panel 把 `frame_selected` 传给 `SerialContextPanel`。
- 详情渲染：方向、摘要、时间、长度、校验、RAW BYTES、ASCII、解码、关联事务。
- 加上一帧/下一帧/定位；用 `frame_id` 查找，不用行号。
- 加证据边界：未修改、保留 24h/500MB、事务 id。
- Gate：选中行与详情一致；淘汰后仍能定位同一 frame id；原始 HEX 不被中文映射改写。

### P3-01 串口四行壳层与右栏布局

- 串口页显式四行：模块头 / 0 / `1fr` / 34；不要用 auto 让 workarea 塌陷。
- 主列接收区 `flex:1`，发送台 224/210/198；中间 8px。
- 右栏 300px，1280 下 278px；状态/帧详情双页签，默认帧详情。
- 串口页隐藏 tabbar，但 15 模块导航保持不变。
- 底部报文台压到 34px，显示条数/分析摘要。
- Gate：1440 接收 10 行、发送 224、右栏 300；1280 接收 7 行、发送 198、右栏 278；无横向滚动。

### P3-02 会话配置弹框扩展

- 460×260 两字段升级为 680px、3 列 4 行 12 字段：端口、波特率、数据位、校验、停止位、流控、读取超时、自动重连、DTR、RTS、缓冲上限、保留策略。
- 标签在上、单位右置；错误内联在字段下。
- 保存写入 `workspace/profiles/serial_studio.json`；不覆盖其他页面配置。
- 端口占用时弹框不关闭，显示占用者与恢复建议。
- DTR/RTS 先驱动 UI 状态；实际电平在 P4-04 接入。
- Gate：12 字段可保存/重开；非法波特率/超时被拦截；暗/亮不溢出。

### P4-01 TxConsole 完整发送台与双向同步

- 文本与 HEX 都可编辑；16ms 内互转；非法 HEX 标红并禁用发送。
- 编码/行尾/校验变化时实时更新最终字节。
- 加最终字节预览、复制、停止、Ctrl+Enter、定时/队列、快捷预设。
- 串口页 `compact=False`；编辑器最小 58px，低高度 56px。
- 发送成功追加 TX/RX 两帧；不抢用户滚动位置。
- Gate：双向同步可测；非法 HEX 不发信号；定时/停止后不再发信号；最终字节与编辑器一致。

### P4-02 序列步骤表与等待响应

- 新增步骤表：帧/内容、间隔、等待响应、失败策略。
- 新增 runner：成功/超时/异常/停止；循环与步骤间隔。
- 失败策略：重试 2 / 停止并保留现场 / 继续下一步。
- 抽屉显示 3 步示例、全局超时、运行状态；运行中可停止。
- Gate：3 步按顺序执行；每步可等待响应；超时/异常按策略处理；停止后不再发下一帧；不是“定时次数”伪装。

### P4-03 文件分块发送

- 选择文件，显示大小、修改时间、可发送状态。
- 256B/块、20ms 块间隔可配置；进度与速率实时。
- 开始/暂停/继续/取消；失败自动重试，但不重复整文件。
- 发送前校验 SHA-256；发送后关闭端口可选。
- Gate：1.8MB 文件可分块发送（真实或模拟）；暂停不断连接；重试不重复已确认块；取消可恢复。

### P4-04 DTR/RTS 实际电平控制

- 在 `SerialTransportAdapter` 增加 `set_dtr/set_rts`，调用 pyserial 属性。
- 打开串口后读取实际 DTR/RTS；保存配置时应用。
- 链路条按钮显示实际电平；失败恢复旧值并 toast。
- 断开/重开保持配置，不把流控与 DTR/RTS 混用。
- Gate：切换生效；失败回滚；配置重开显示实际值；无硬件时用 fake serial 记录调用并标模拟。

### P5-01 五状态文案与友好提示

- 空态：还没有打开串口；扫描端口/从模板开始；不显示示例帧。
- 等待：请求已写入 COM3，但没收到从站字节；取消/重试；说明不阻塞采集。
- 处理：只处理已保留帧；取消只丢派生索引。
- 异常：串口被占用；显示占用者、证据、修复路径。
- 压力 >80%：`缓冲已用 82% · 降采样 1:10 · 原始证据保留 · 不会丢帧。`
- 暂停：`已暂停渲染 · 后台仍采集 · 恢复不丢帧。`
- Gate：五态都有标题、说明、主/次动作；提示不混用异常/失败/错误；无 DEMO/MOCK。

### P5-02 动效、减少动效、键盘与 DPI

- 动效：页面 220ms 淡入+3px；折叠 160ms；提示 180ms；行到达 480ms 单次；状态点 2.8s。
- 增加“减少动效”设置；等价 `prefers-reduced-motion`。
- 焦点环 1px accent；Tab 顺序固定；Esc 关闭最上层；表格上下移动。
- 125% 下侧栏 200、右栏 340；1280 仍无横向滚动。
- Gate：减少动效后无位移但保留状态色；200% DPI 标题/表头/按钮不重叠。

### P6-01 生产截图与视觉回归

- 修改 `scripts/capture_serial_studio.py` 输出到 `design/a-ultimate-v9/production-shots/`，不覆盖 v7/v8 历史截图。
- 至少 10 张：1440/1280 暗/亮主图；配置暗/亮；序列/文件各一张；暂停/压力各一张。
- 记录 page/theme/state/尺寸；建立 `production-shots/manifest.json` 和差异清单。
- 裁切/溢出必须修复；不能用“设计稿就是这样”解释。
- Gate：至少 10 张、无横向溢出、manifest 完整。

### P6-02 50k 与 30 分钟长跑回归

- 灌 50k 帧；连续滚动 60 秒；记录帧率/响应。
- 30 分钟持续接收；每 5 分钟记录内存；增长 `<50MB`。可用加速模拟，但标 `SIMULATED_LONGRUN`。
- 暂停 5 分钟恢复；对比窗口/计数/原始证据。
- 超过 50k 检查降采样/丢弃提示；导出 10k 检查完整性。
- 失败项回到 P2-01/P2-02 修复，不在验收层掩盖。
- Gate：50k 不冻结；内存阈值达标（真实或模拟）；暂停恢复不丢帧；导出字段完整；降采样与原始计数一致。

### P6-03 交付包与回滚说明

- 更新 `README.md` 文件索引、打开方式、发布方式。
- 更新 `worklog.md`：逐任务已完成/模拟完成/未完成/阻塞/总进度。
- 更新 `production-shots/manifest.json`。
- 输出 `git diff --stat` 和未提交文件清单；不自动 commit。
- Gate：新成员 10 分钟内能打开设计稿与截图；每个失败/放弃项有原因和替代方案；交付包不含临时脚本或旧版本截图。

---

## 7. 推荐执行顺序与并行规则

严格按 Phase 顺序：

```text
P0-01 → P0-02
→ P1-01 → P1-02
→ P2-01 → P2-02 → P2-03
→ P3-01 → P3-02
→ P4-01 → P4-02 → P4-03 → P4-04
→ P5-01 → P5-02
→ P6-01 → P6-02 → P6-03
```

允许只读研究并行，但**不允许两个任务同时改同一个文件**。尤其是 `serial_panel.py`、`tx_console.py`、`theme_qt.py`，必须串行。

每个任务的循环：

```text
读 task → 读 scope 文件 → 最小改动 → 跑 verify
→ 失败最多修 3 次 → 仍失败走 fallback
→ 跑相邻测试 → 写进度 → 下一个
```

---

## 8. 常用命令

Windows PowerShell，项目根：

```powershell
Set-Location -LiteralPath 'C:\Users\Administrator\Desktop\ProtoLink'

# 全量测试
.\.venv\Scripts\python.exe -m pytest -q

# 编译
.\.venv\Scripts\python.exe -m compileall -q src

# 串口相关测试
.\.venv\Scripts\python.exe -m pytest -q tests\test_ui_serial_panel.py tests\test_ui_receive_log.py tests\test_ui_tx_console.py tests\test_ui_serial_context.py tests\test_ui_main_window.py

# QSS 生成
.\.venv\Scripts\python.exe -m protolink.ui.theme_qt --out design\a-ultimate-v9\resources

# 生产截图
.\.venv\Scripts\python.exe scripts\capture_serial_studio.py

# 差异
git status --short
git diff --stat
```

- 这是 Windows 环境，不要用 Bash 语法。
- `.venv` 是唯一解释器；不要用 `uv`，不要新建虚拟环境。
- 不自动 commit；不执行破坏性 git 命令。

---

## 9. 最终交付格式

执行结束时，必须输出并在 `worklog.md` 留下：

1. **进度表**：18/18 = 100%，每项 `已完成` 或 `模拟完成`。
2. **测试**：全量 pytest 实测通过数；compileall 结果。
3. **截图**：`production-shots/` 数量与 manifest 路径。
4. **模拟账本**：`simulation-ledger.md` 中所有模拟项，逐条说明残余风险。
5. **代码差异**：`git diff --stat`，未提交文件清单。
6. **生产验证结论**：哪些是真实硬件/真实墙钟，哪些是模拟。
7. **残余风险**：最多 5 条，按影响排序；不要写“无风险”。

最终回复必须像交付报告，不是过程流水账：

```text
进度：18/18 = 100%
测试：... passed；compileall ...
截图：... 张，manifest ...
模拟：... 项（列路径）
差异：... files changed
残余风险：...
```

---

## 10. 现在开始

不要先输出一份计划就停。现在按以下动作开始：

1. 读第 1 节列出的文件和 `tasks.yaml`。
2. 确认 `EXECUTION_PROGRESS.md` 当前是 0/18。
3. 执行 `P0-01`，创建基线。
4. 更新 `EXECUTION_PROGRESS.md` 和 `worklog.md`。
5. 连续执行到 18/18；中途不要询问、不要等待、不要以“需要确认”为由停止。

如果某个环节确实无法用真实环境完成，按第 3 节做模拟，写入 `simulation-ledger.md`，继续推进。你的交付标准是 **18/18 的完整生产改造包**，不是“设计说明 + 待办清单”。
