# UI Workflow 实际进度

> 生产改造对应 `design/a-ultimate-v2/resources/workflow.yaml`（31 任务，P0–P5）；设计基线保留在 `design/a-ultimate/`。  
> 当前日期：2026-11-28。只记录真实状态，不按工期估算。

> **【历史快照 · 2026-11-28】** 本文是 v2/P0–P5 阶段的过程记录，其中的测试数字（373/388）是**当时**基线。
> **当前真值**（测试数、进度、阻塞）以 `docs/STATUS.md` 为准；后续 v9 / P7 改造完成后，全产品 15 页均已迁移到 A/B/C/D 母版（见 `design/a-ultimate-v9/`、`docs/STATUS.md`）。

## 已完成

### A v2 全页面设计包（设计侧，2026-11-28）

- 15 页 × 暗/亮 30 张正常态截图；9 张状态、8 张浮层、4 张响应式、15 张实机对照。
- `design/a-ultimate-v2/A-全页面-终极版.html`：15 页可交互原型；`A-设计系统-v2.html`：现状 + 设计系统 + 页面矩阵 + 实机对照 + 资源 + 31 任务。
- `resources/theme_qt.py`（35,732 B）可生成双主题 QSS；`theme_dark.qss` / `theme_light.qss`（各约 27.5 KB）已生成。
- `page-specs.md`、`copy-deck.md`、`qa-matrix.md`、`objectname-map.md`、`motion.md`、`workflow.yaml`、5 张 SVG、README、asset manifest、zip 已齐。
- 设计包是 **设计资产完成**，不是生产 Qt 已改造：`src/protolink/ui/theme_qt.py` 仍是旧 22,044 B；15 页 Qt 改造 0/15。

### P0 基线冻结

- 使用 `.venv`（Python 3.13.18）+ PySide6 6.8.3 + pytest 8.4.2。
- 早期基线 373 passed；P4 表改造后当前 **388 passed**。
- UI 离屏冒烟：`python -m protolink --smoke-check` → `smoke-check-ok`。
- 现有 `theme.py` 的 objectName 清单已对照 `design/a-ultimate/resources/objectname-map.md`。

### P1 Token / ThemeManager

- 新增 `src/protolink/ui/theme_qt.py`。
- `src/protolink/app.py` 的两个 UI 启动入口改为 `apply_ui_theme(app)`。
- 保留 `PROTOLINK_LEGACY_STYLE=1` 回滚到旧 `APP_STYLESHEET`。
- `PROTOLINK_THEME=dark|light` 选择启动主题；默认暗色。
- 真实 Qt 加载 `dark` / `light` / `dark` 无 QSS warning。
- `ThemeManager.toggle()` 验证 dark → light → dark。
- 回归：373 passed。

### P2 壳层骨架（进行中）

- `WindowTitleBar` 改为 50px 单行：品牌、面包屑、LINK/MEM、亮暗切换、窗口按钮。
- 侧栏固定 226px，模块列表保留。
- Hero 改为 64px 模块头：当前模块名、状态胶囊、帮助入口、三枚统计 badge。
- 新增 25px `QStatusBar`：workspace / 本地优先 / MEM 版本。
- 报文分析台 Dock 目标高度 216px（实际窗口约束下约 212px）。
- 真实 Qt 截图：1440×900 暗/亮、1180×760、1680×1050、选中 Modbus TCP。
- 回归：373 passed。

### P3 状态原语 / 异常 / 命令与交接

- `StateChip` 覆盖 normal / empty / waiting / processing / fault，已用于 Hero 与 Modbus TCP 连接状态。
- `StateView` 已用在报文分析台空状态、筛选无结果、Modbus TCP 等待连接/发送处理中。
- `FaultCard` 已接入 Modbus TCP 真实 `last_error` 路径，字段包含 fault code / owner / boundary / evidence / last success / recovery；恢复按钮可重试当前请求。
- `Toast` 1.9s，不抢焦点；Esc 可关闭。
- `HelpDrawer` 独立文件，`?` 打开、Esc 关闭。
- `CommandPalette` 已接入 `Ctrl+K`：模块跳转、亮暗切换、帮助、临时交接；模块列表仍是主入口。
- `TempHandoffDialog` 已接入：本机生成、默认脱敏、24h 失效、原始载荷默认关闭；核心 `temp_handoff.py` 有凭据脱敏测试。
- 新增测试：`test_temp_handoff.py`、`test_ui_state_primitives.py`；P3 完成时全量 **378 passed**。
- 已产出 5 状态（暗/亮）与命令面板、帮助、Toast、交接共 11 张 Qt 截图。
- 截图与代码路径清单：`docs/P3-STATE-QA.md`。

## 已开始

### P4 长数据（P4-01 核心完成、P4-02 门槛达成、P4-03 进行中）

- 新增 `src/protolink/core/frame_buffer.py`：50,000 帧 / 24h / 500MB 三重上限，覆盖最旧，批量通知。
- `tests/test_frame_buffer.py`：184,320 次注入后保留 50,000、dropped 134,320；年龄/字节淘汰与 64 帧批量通知通过。
- 生产 `PacketInspectorState` 默认保留窗口提升到 **50,000**，计数/会话/entry id 改为增量缓存；追加时仍保持“跟随最新”，用户选旧行后不被抢。**注意：生产 inspector 仍用自身 deque，只接入了 50k 计数上限，尚未把 `FrameBuffer` 的 24h/500MB 淘汰接入。**
- 新增 `PacketTableModel`（`QAbstractTableModel`）与 `PacketFilterProxy`；代理改为 `QAbstractProxyModel` 一次性映射，替代 50k 行下约 200 ms 的 `QSortFilterProxyModel.filterAcceptsRow`。
- `PacketConsoleWidget` 使用 `QTableView` 虚拟表：固定工具列、message 拉伸、16 ms 合帧；实测 50k 追加 p95 **1.8 ms**，代理过滤级别 **5.72 ms** / 文本 **9.04 ms**。
- 暂停视图/后台累计/回到最新已实现：暂停不停止采集，恢复时 `reload()` 合并增量；用户选旧行后停止自动跟随。
- 全量 **388 passed**；性能与残余项见 `docs/P4-TABLE-QA.md`。
- 尚未完成：整窗首帧过滤 18–20 ms、加载更早 5,000 条、降采样、流式导出、8h soak、184k 真实 UI 注入。

## 未开始

- P4-03 剩余：加载更早 5,000 条；P4-04 降采样/内存状态；P4-05 流式导出；P4-06 8h soak / 184k UI 基准。
- P5：125% DPI 实机验收、安装包回归、默认主题决策、完整截图矩阵。

## 阻塞

- 无外部阻塞。
- P4 完整验收需要真实长时间数据源；当前核心缓冲只用合成 184k 注入验证。

## 总进度

- 设计包：A v2 设计资产 100%（原型 / 截图 / tokens / QSS / 规范 / 工作流）；旧 A 包保留为基线。
- 生产 Qt：0/15 页按 v2 改造；theme_qt 仍为旧版；packet_inspector 仍无独立生产页。
- 工程：P0/P1/P3 完成；P2 壳层骨架约 70%；P4-01 核心完成但未接生产淘汰、P4-02 门槛达成、P4-03 进行中；P5 0%。
- 当前测试：388 passed；smoke-check-ok；代码未提交，当前为工作区改动。

> **【后记 · 2026-11-30 封板轮】** 上述 v2 阶段的“生产 Qt 0/15”已被后续 v9 + P7 改造取代：全产品 15 页均已迁移到 A/B/C/D 母版，测试基线升到 `docs/STATUS.md` 记录的值。P4 剩余项（加载更早 5,000 条等）仍挂在 `docs/STATUS.md` 阻塞/未完成清单。
