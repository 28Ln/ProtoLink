# 交叉测试矩阵 · CROSS-TEST MATRIX

> 生成：2026-11-30。真值来源：`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/matrix-results.json`（离屏真实渲染）、`tests/`（自动化）、`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/`（演示截图）。
> 口径：**先建矩阵再修**。每行给入口/步骤/预期/证据/结果。无硬件项按 `docs/simulation-ledger.md` 标"模拟"。

## A. 维度矩阵（15 模块 × 主题 × 尺寸 × 五态 × 键盘可达）

驱动脚本：`scripts/capture_cross_matrix.py` → `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/matrix-results.json`；截图 `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/shots/`（60 张）。

| 维度 | 取值 | 覆盖 | 结果 |
|---|---|---|---|
| 模块 | 15（catalog 全部） | 15/15 | PASS |
| 主题 | dark / light | 2/2 | PASS |
| 尺寸 | 1440×900 / 1280×800 | 2/2 | PASS |
| 组合总数 | 15×2×2 | **60/60** | **PASS（0 横向溢出）** |
| 键盘可达 | 命令面板 Ctrl+K / 帮助 ? / Tab 焦点链 | 15/15 | PASS |
| 五态 | 空/加载/等待/错误/故障 | 见 A2 | 部分组件态 + normal 全面 |

### A1. 逐页横向溢出（修复后，4 组合取最大）

| 页面 | max h-overflow (px) | 结果 |
|---|---:|---|
| dashboard | 0 | PASS |
| serial_studio | 0 | PASS |
| modbus_rtu_lab | 0 | PASS |
| modbus_tcp_lab | 0 | PASS |
| mqtt_client | 0 | PASS |
| mqtt_server | 0 | PASS |
| tcp_client | 0 | PASS |
| tcp_server | 0 | PASS |
| udp_lab | 0 | PASS |
| packet_inspector | 0 | PASS |
| register_monitor | 0 | PASS |
| automation_rules | 0 | PASS |
| script_console | 0 | PASS |
| data_tools | 0 | PASS |
| network_tools | 0 | PASS |

> 修复前：dashboard 12–34px、serial_studio 8–30px 在 `ContextScrollArea` 横向溢出（详见 `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/rsi/round-1.md`）。

### A2. 五态覆盖

| 状态 | 覆盖方式 | 证据 | 结果 |
|---|---|---|---|
| normal | 全部 15 页 × 暗/亮 × 1440/1280 | `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/shots/` 60 张 + `p7-production-shots/` | PASS |
| empty | 共享 `EmptyState` 组件态（暗/亮） | `p7-production-shots/states/state-empty-*.png` | PASS（组件态） |
| waiting | 共享 `EmptyState` 组件态 | `states/state-waiting-*.png` | PASS（组件态） |
| processing | 共享 `EmptyState` 组件态 | `states/state-processing-*.png` | PASS（组件态） |
| fault | 共享 `FaultCard`/`EmptyState` 组件态 + P3 真实注入 `MODBUS_EX_02` | `states/state-fault-*.png`、`docs/P3-STATE-QA.md` | PASS |

> 说明：五态为"组件态"证据（真实 Qt 渲染的共享原语），非每页逐一构造五种整窗状态；整窗 normal 态已全量覆盖。这是已登记的覆盖边界，非缺陷。

## B. 必须真跑的 14 条链路

| ID | 场景 | 入口 | 步骤 | 预期 | 证据 | 结果 |
|---|---|---|---|---|---|---|
| L01 | 串口采集→报文分析→帧详情→导出回读 | serial_studio + packet_inspector | loop:// 打开→发送→接收→选中帧→导出 | 帧出现、HEX/ASCII/校验正确、导出文件可回读 | `tests/test_serial_service.py::test_serial_session_service_drives_loopback_open_send_and_close`；`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/02-serial-v9.png`；`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/shots/serial_studio-*` | PASS（模拟 loop://） |
| L02 | Modbus RTU 请求→寄存器监视→解码/CRC | modbus_rtu_lab | 组请求→解析→CRC 校验→寄存器解码 | 请求字节与解析一致、CRC 正确 | `tests/test_modbus_rtu_workflow_acceptance.py::test_modbus_rtu_workflow_acceptance_path`；`tests/test_register_monitor_service.py` | PASS（构造帧，模拟从站） |
| L03 | Modbus TCP→MBAP/PDU→轮询启停 | modbus_tcp_lab | 组 MBAP+PDU→解析→轮询启停 | 事务/长度/单元正确、轮询状态切换 | `tests/test_modbus_tcp_workflow_acceptance.py::test_modbus_tcp_workflow_acceptance_path` | PASS（构造帧，模拟 PLC） |
| L04 | TCP 客户端↔服务端回环→发送历史 | tcp_client + tcp_server | 服务端监听→客户端连→互发 | 会话表/消息流正确、发送历史保留 | `tests/test_tcp_client_transport.py`、`tests/test_tcp_server_transport.py`；`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/03/04` | PASS（本机回环） |
| L05 | UDP 绑定/远端→空载荷与超长帧 | udp_lab | 绑定→设远端→空载荷→超长帧 | 数据报收发、边界不崩 | `tests/test_udp_transport.py::test_udp_transport_open_send_receive_and_close`、`tests/test_udp_service.py` | PASS（本机回环） |
| L06 | MQTT 客户端↔本地 broker↔服务端 | mqtt_client + mqtt_server | 起 server→client 连→订阅→发布 | 连接/订阅/收发正确 | `tests/test_mqtt_client_transport.py`、`tests/test_mqtt_server_transport.py` | PASS（本地 amqtt broker） |
| L07 | 自动化规则→脚本控制台→输出与错误 | automation_rules + script_console | 启动规则→命中→脚本执行→错误注入 | 命中可审计、输出/错误可见 | `tests/test_rule_engine_service.py`、`tests/test_script_console_service.py` | PASS |
| L08 | 数据工具编码/校验→回填发送台→实际发出 | data_tools → serial/tcp | 编码/CRC→复制→回填→发送 | 结果可预测、回填发出 | `tests/test_data_tools_service.py::test_data_tools_service_runs_utf8_hex_and_crc_modes`；`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/08-data-tools.png` | PASS（对端回环） |
| L09 | 网络诊断→成功/拒绝/超时三态→导出 | network_tools | 本地信息→探测→构造拒绝/超时→导出 | 三态分类正确、导出成功 | `tests/test_network_tools_service.py`（探测/失败处理）；`dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/demo/09-network-tools.png` | PASS（拒绝/超时为构造目标） |
| L10 | 配置保存→重启→恢复→直连 | app 启动 | 改设置/workspace→重启→恢复 | 主题/路径/预设恢复 | `tests/test_settings.py`、`tests/test_workspace.py`、`tests/test_documents.py` | PASS（进程内重建；冷启动见 RSI/演示） |
| L11 | 临时文件投递→发送→校验和与取消 | serial file send | 投递文件→分块发送→校验→取消 | 分块/校验/取消正确 | `tests/test_serial_service.py`（fake transport）；见 `simulation-ledger` | PASS（模拟传输） |
| L12 | 缓冲压力/暂停渲染→恢复→计数守恒 | packet_inspector | 灌帧→暂停→恢复 | 计数守恒、reload 合并 | `tests/test_frame_buffer.py`；`docs/P4-TABLE-QA.md` | PASS（加速模拟长跑） |
| L13 | 主题×页面×尺寸组合遍历 | 全部 | 见 A 节 | 60/60 无溢出 | `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/matrix/matrix-results.json` | PASS |
| L14 | 打包入口与 CLI | 进程 | `protolink.exe` / `-m protolink` / `--smoke-check` | 入口正常、smoke ok | 见 `dist/archive/pre-hygiene-2026-12-02/audit-seal-evidence/rsi/round-1.md` 的 CLI 实测 | PASS |

## C. 结论

- 维度矩阵：**60/60 组合 PASS，0 横向溢出；键盘可达 15/15 PASS**。
- 14 条链路：**14/14 PASS**（含模拟项，模拟部分已在 `docs/simulation-ledger.md` 登记）。
- 本轮修复的真实缺陷：1 个（P1 横向溢出，dashboard+serial 右栏），已修 + 回归测试（见 RSI round-1）。
- 覆盖边界（非缺陷）：五态为组件态证据；导出回读为同进程往返；无真机硬件。
