# P3 状态与浮层 QA

> 2026-11-28。全部来自真实 Qt 离屏渲染，`QT_QPA_FONTDIR=C:\Windows\Fonts`，不是 HTML 原型截图。
> **注**：本文为 P3 阶段 QA 快照；当前测试/进度真值以 `docs/STATUS.md` 为准。

## 五状态

| 状态 | 截图 | 实际路径 |
|---|---|---|
| normal | `qt-p3-state-normal.png` | 报文分析台有 1 条真实日志；Hero 为 LOCAL |
| empty | `qt-p3-state-empty.png` | 分析台为空；显示 `EMPTY / 分析台为空` |
| waiting | `qt-p3-state-waiting.png` | Modbus TCP 未连接；显示 `WAITING / 等待连接` |
| processing | `qt-p3-state-processing.png` | 发送后 `PROCESSING / 正在发送`；SENDING 胶囊 |
| fault | `qt-p3-state-fault.png` | 注入 `MODBUS_EX_02`；FaultCard 字段齐全，恢复按钮可点 |

亮色对应：`qt-p3-state-light-waiting.png`、`qt-p3-state-light-fault.png`。

## 浮层与入口

| 对象 | 截图 | 验证 |
|---|---|---|
| 命令面板 | `qt-p3-command.png` | `Ctrl+K` 打开；输入 Modbus 过滤；模块仍可从侧栏直接进入 |
| 帮助抽屉 | `qt-p3-help.png` | `?` 打开、Esc 关闭、不阻塞主操作 |
| Toast | `qt-p3-toast.png` | 主题切换 1.9s；不抢焦点；Esc 可关 |
| 临时交接 | `qt-p3-handoff.png` | 本机生成；最近报文默认开；原始载荷默认关；24h 失效 |

## 代码路径

- `src/protolink/ui/widgets/state_chip.py`
- `src/protolink/ui/widgets/state_view.py`
- `src/protolink/ui/widgets/fault_card.py`
- `src/protolink/ui/widgets/toast.py`
- `src/protolink/ui/widgets/help_drawer.py`
- `src/protolink/ui/command_palette.py`
- `src/protolink/ui/temp_handoff_dialog.py`
- `src/protolink/core/temp_handoff.py`
- `src/protolink/ui/modbus_tcp_panel.py`（FaultCard/StateView 接入）
- `src/protolink/ui/packet_console.py`（空/筛选无结果状态接入）

## 自动化

- `tests/test_ui_state_primitives.py`
- `tests/test_temp_handoff.py`
- 全量：P3 完成时 **378 passed**；加入 P4 核心缓冲测试后 **381 passed**。
