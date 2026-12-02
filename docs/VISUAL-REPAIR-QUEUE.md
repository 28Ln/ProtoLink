# 视觉修复队列

> 由 `scripts/build_visual_repair_queue.py` 从像素测量结果生成。队列项全部为 `OPEN`，不因建队列而改变门禁。
> 验收阈值：SSIM ≥ 0.90 且 MAE ≤ 8.0；没有同数据、同主题、同尺寸就不算通过。

| 顺序 | 优先级 | 页面 | 最差对 | SSIM | MAE | 差异图 | 下一步 |
|---:|---|---|---|---:|---:|---|---|
| 1 | P0 | 串口工作台（`serial_studio`） | dark/1180x760 | 0.14764 | 15.393 | `dist/verify/pixel/repair/serial_studio-dark-1180x760-diff.png` | 先对齐页头/主区/右栏几何，再补同一组会话 fixture；真机证据另列。 |
| 2 | P0 | 工作台总览（`dashboard`） | dark/1280x800 | 0.13942 | 14.163 | `dist/verify/pixel/repair/dashboard-dark-1280x800-diff.png` | 先统一生产/原型演示 fixture（同一份 dashboard 快照），再按差异图逐卡对齐；当前空态 vs 填充态是首要差异。 |
| 3 | P0 | 数据工具（`data_tools`） | dark/1180x760 | 0.14809 | 13.518 | `dist/verify/pixel/repair/data_tools-dark-1180x760-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 4 | P0 | 网络诊断（`network_tools`） | dark/1180x760 | 0.16437 | 14.102 | `dist/verify/pixel/repair/network_tools-dark-1180x760-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 5 | P1 | MQTT 服务端（`mqtt_server`） | dark/1280x800 | 0.1645 | 12.049 | `dist/verify/pixel/repair/mqtt_server-dark-1280x800-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 6 | P1 | TCP 客户端（`tcp_client`） | dark/1280x800 | 0.16423 | 12.007 | `dist/verify/pixel/repair/tcp_client-dark-1280x800-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 7 | P1 | UDP 工作台（`udp_lab`） | dark/1280x800 | 0.16424 | 12.007 | `dist/verify/pixel/repair/udp_lab-dark-1280x800-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 8 | P1 | 事件波形（`event_waveform`） | dark/1280x800 | 0.16701 | 12.112 | `dist/verify/pixel/repair/event_waveform-dark-1280x800-diff.png` | 先对齐波形画布高度、轨道/阈值线/图例，再补 capture 索引。 |
| 9 | P1 | MQTT 客户端（`mqtt_client`） | dark/1280x800 | 0.17224 | 11.832 | `dist/verify/pixel/repair/mqtt_client-dark-1280x800-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 10 | P1 | TCP 服务端（`tcp_server`） | dark/1280x800 | 0.17375 | 11.871 | `dist/verify/pixel/repair/tcp_server-dark-1280x800-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 11 | P2 | 自动化规则（`automation_rules`） | dark/1280x800 | 0.17575 | 11.62 | `dist/verify/pixel/repair/automation_rules-dark-1280x800-diff.png` | 先对齐三栏比例和运行日志区，再补规则动作证据。 |
| 12 | P2 | Modbus RTU 调试台（`modbus_rtu_lab`） | dark/1280x800 | 0.18233 | 11.97 | `dist/verify/pixel/repair/modbus_rtu_lab-dark-1280x800-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 13 | P2 | 报文分析台（`packet_inspector`） | dark/1180x760 | 0.17943 | 11.414 | `dist/verify/pixel/repair/packet_inspector-dark-1180x760-diff.png` | 先对齐报文表列宽/详情面板/证据条，再补 capture 生命周期证据。 |
| 14 | P2 | 寄存器监视（`register_monitor`） | dark/1280x800 | 0.18408 | 11.257 | `dist/verify/pixel/repair/register_monitor-dark-1280x800-diff.png` | 先对齐寄存器表与写入区，再补真实设备映射证据。 |
| 15 | P2 | Modbus TCP 调试台（`modbus_tcp_lab`） | dark/1180x760 | 0.1946 | 11.801 | `dist/verify/pixel/repair/modbus_tcp_lab-dark-1180x760-diff.png` | 先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。 |
| 16 | P2 | 脚本控制台（`script_console`） | dark/1180x760 | 0.20828 | 11.259 | `dist/verify/pixel/repair/script_console-dark-1180x760-diff.png` | 先对齐模板栏/编辑器/输出区，再补确定性回放证据。 |

汇总：16 页，全部 `OPEN`；P0 4 页、P1 6 页、P2 6 页。
