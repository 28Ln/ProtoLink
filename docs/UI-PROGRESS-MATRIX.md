# UI 进度矩阵（16 页 × W0–W8）

> 本文件由 `scripts/build_ui_progress.py` 从 `docs/STATUS.md` 与 `registry/ui-registry.json` 生成，是状态镜像，不是第二套验收口径。
> W4 只对 Dashboard 生效，W5 只对其余 15 页生效；不适用项写 `—`。

| 页面 | W0 基线/布局 | W1 设计令牌 | W2 组件状态矩阵 | W3 壳层几何 | W4 Dashboard 像素 | W5 其余 15 页像素 | W6 状态可达性 | W7 证据 | W8 最终验收 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 工作台总览（`dashboard`） | PASS | PASS | PART | PASS | FAIL | — | PART | PART | BLOCK |
| 串口工作台（`serial_studio`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| TCP 客户端（`tcp_client`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| TCP 服务端（`tcp_server`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| UDP 工作台（`udp_lab`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| MQTT 客户端（`mqtt_client`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| MQTT 服务端（`mqtt_server`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| Modbus RTU 调试台（`modbus_rtu_lab`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| Modbus TCP 调试台（`modbus_tcp_lab`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| 寄存器监视（`register_monitor`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| 自动化规则（`automation_rules`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| 脚本控制台（`script_console`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| 报文分析台（`packet_inspector`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| 事件波形（`event_waveform`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| 数据工具（`data_tools`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |
| 网络诊断（`network_tools`） | PASS | PASS | PART | PASS | — | TODO | PART | PART | BLOCK |

## 状态口径

| 缩写 | 含义 |
|---|---|
| PASS | 阶段门禁通过 |
| PART | 部分完成，证据未闭环 |
| FAIL | 门禁失败 |
| TODO | 未开始 |
| BLOCK | 被上游阻塞 |
| — | 该阶段不适用于此页 |

本轮汇总：16 页，9 个阶段；全阶段通过的页面 **0/16**。
