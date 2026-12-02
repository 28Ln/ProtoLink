# P4 虚拟表与长数据 QA（2026-11-28）

> 口径：只记录实测值。当前环境 `client:1044603:1070239665632601`，PySide6 6.8.3，offscreen。
> **注**：本文的性能与测试数字（388 passed）为 **2026-11-28 快照**；当前测试基线以 `docs/STATUS.md` 为准。P4-03「加载更早 5,000 条」仍为阻塞项（见 STATUS 未完成清单）。

## 结论

- P4-02 模型/代理层达到门槛：50k 行追加 p95 **1.8 ms**；过滤级别 **5.72 ms**、文本 **9.04 ms**（≤16 ms）。
- 整窗首帧过滤仍有一次约 **18–20 ms** 的 QTableView 范围重建，是剩余项；代理本身已达标，下一次筛选通常降到 **9–10 ms**。
- P4-03 的“暂停视图 / 后台累计 / 回到最新”已实现；**加载更早 5,000 条尚未接入**，依赖原始证据落盘，当前为阻塞项。

## 追加基准

命令：

```powershell
cd C:\Users\Administrator\Desktop\ProtoLink
.\.venv\Scripts\python.exe scripts\benchmark_packet_table.py
```

50,000 行保留窗口，连续追加 300 帧（`PacketConsoleWidget` 可见）：

| 行数 | 中位 | p95 | 最大 |
|---|---|---|---|
| 5,000 | 0.03 ms | 0.09 ms | 11.14 ms |
| 20,000 | 0.05 ms | 0.10 ms | 16.61 ms |
| 50,000 | 0.06 ms | 1.80 ms | 24.93 ms |

说明：中位/p95 是追加与事件循环成本；最大值包含 16 ms 合帧定时器触发的重绘帧，不是单帧追加的同步成本。视图以 16 ms 合帧，避免每帧重绘。

## 过滤基准

`PacketFilterProxy` 在 50k 行、50k 模型的实测：

| 过滤 | 行数 | 耗时 |
|---|---|---|
| level=ERROR | 5,000 | 5.72 ms |
| text="frame 49" | 1,111 | 9.04 ms |
| 清空筛选 | 50,000 | 13.63 ms |

实现要点：

- `PacketFilterProxy` 改为 `QAbstractProxyModel` + Python 一次性映射；原 `QSortFilterProxyModel.filterAcceptsRow` 在 50k 行约 200 ms。
- 过滤采用“整段 remove + 整段 insert”，不调用 `beginResetModel`，避免 QTableView 遍历旧 50k 行。
- 表头不再使用 `ResizeToContents`（会向模型索要全部 50k 行），改为固定工具列 + message 拉伸。
- 关闭自动排序；时间顺序由 inspector 追加保证，排序不在热路径。
- `PacketInspectorState` 默认保留窗口从 5,000 提升到 **50,000**；计数、会话、entry id 改为增量缓存，追加时选最新走 O(1)。
- `PacketTableModel` 新增 `reload()`，用于暂停恢复时重建全量。

## 暂停/跟随

- 截图：`dist/archive/pre-hygiene-2026-12-02/design__a-ultimate/screenshots/qt-p4-pause.png`（1440×900，Modbus TCP 模块，5,000 行，暂停后后台 +50）。
- `PacketConsoleWidget.pause_button`：暂停视图，后台继续采集，banner 显示 `后台累计 +N 条`。
- `resume_button`：`entry_model.reload()` 后回到最新并滚动到底部。
- 用户手动选中旧行时 `_follow_latest=False`，后续追加不再抢选择；选中最新行或恢复暂停后重新跟随。
- 暂停时修改筛选会先恢复视图，避免筛选状态与冻结表不一致。

## 测试

- 全量：**388 passed**（2026-11-28，`python -m pytest -q`）。
- 新增/覆盖：
  - `tests/test_packet_table_model.py`：过滤后增量追加、暂停后 reload。
  - `tests/test_packet_inspector.py`：默认 50k 窗口、跟随最新/用户选旧行不被抢。
  - `tests/test_ui_packet_console.py`：暂停不暂停采集、恢复合并。
- P4 核心缓冲：`tests/test_frame_buffer.py` 184,320 注入保留 50,000、dropped 134,320。

## 尚未完成

- 整窗首帧过滤 18–20 ms（QTableView 重建），需要后续做增量行映射或冻结视图更新。
- “加载更早 5,000 条”需要原始证据落盘与读取接口；当前 `FrameBuffer` 只保留内存窗口。
- 降采样、流式导出、8h soak、184k 真实 UI 注入、125% DPI 与安装包回归。
