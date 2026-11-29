# ProtoLink A v2 · 文案包

> 语气：直接、具体、不替用户下结论；先说明对象，再说明阻塞边界，最后给下一步。  
> 所有数字均为原型示例，生产实现必须用真实数据替换。

## 全局

- 空态原则：不显示虚构对象；先说“为什么空”，再给“安全开始”。
- 等待原则：说“在等什么、等了多久、超时多少、可以取消/重试”，不写“请稍候”了事。
- 处理中原则：说“已经保留了什么、在算什么、能否离开、取消会丢什么”。
- 故障原则：`faultCode + owner + boundary + evidence + last success + recovery`。
- 长数据：`暂停视图，不暂停采集`；`原始证据不丢`；`只降采样显示`。
- 临时交接：`本机生成 · 脱敏 · 24h 失效`；`凭据永不进入交接包`。
- 导出：`流式导出；原始字节 + 解析状态 + 故障码`。

## 15 页首屏标题/副标题

| 页面 | 标题 | 副标题 |
|---|---|---|
| dashboard | 工作台总览 | 把会话、链路健康、长运行状态与最近证据放在同一个入口；先看对象，再决定进入哪个工作面。 |
| serial_studio | 串口工作台 | 串口参数、收发终端与帧统计保持同一会话；长跑时只增长计数，不堆积历史 DOM。 |
| modbus_rtu_lab | Modbus RTU 调试台 | 从站、请求、CRC 与事务时序在同一上下文；串口帧和寄存器快照共用一条事实链。 |
| modbus_tcp_lab | Modbus TCP 调试台 | 请求组包、链路发送、解析与寄存器监视共用同一会话上下文；原始字节始终作为唯一事实源保留。 |
| mqtt_client | MQTT 客户端 | Broker 连接、订阅与消息流保持一致；QoS、重连和离线积压可被解释，不藏在日志里。 |
| mqtt_server | MQTT 服务端 | 监听器、客户端、主题树与保留消息同屏；长连接与慢客户端要有明确的背压提示。 |
| tcp_client | TCP 客户端 | 连接、收发与预设共用同一会话；接收流只保留可检索窗口，历史证据不丢。 |
| tcp_server | TCP 服务端 | 监听器、连接表与广播发送同一屏；连接数和拒绝数必须可解释。 |
| udp_lab | UDP 工作台 | 数据报没有连接状态，必须把绑定、远端、丢包和最近端点讲清楚。 |
| packet_inspector | 报文分析台 | 全页深检视与底部摘要共用同一保留区；视图暂停不暂停采集，原始字节永远是多事实源。 |
| register_monitor | 寄存器监视 | 点位、值、趋势与阈值同屏；高频刷新只更新数字，不重建整表。 |
| automation_rules | 自动化规则 | 规则、触发、动作与运行证据同屏；自动执行必须有冷却、边界和可撤销记录。 |
| script_console | 脚本控制台 | 脚本源码、运行参数、输出与环境边界同屏；超时、失败和取消都要有明确证据。 |
| data_tools | 数据工具 | 输入、转换、输出与历史同屏；任何转换都要可逆、可复制、可追溯到原始数据。 |
| network_tools | 网络诊断 | 接口、DNS、连通性与端口探测统一展示；结果只在本机留存，不默认上传。 |

## 四状态一句话（可直接进 `QLabel#EmptyLead` / StateCard）

### Empty

- dashboard：工作区还没有会话。先连接设备或从最近模板开始；临时会话不写云端，关闭后可选择清除。
- serial_studio：还没有打开串口。选择端口或从模板恢复；没有活动对象时不显示虚构在线设备。
- modbus_rtu_lab：还没有 RTU 从站。打开串口并指定从站 ID；没有活动从站时不显示虚构寄存器。
- modbus_tcp_lab：还没有活动会话。连接设备或从模板开始；没有会话时不显示示例寄存器。
- mqtt_client：还没有 Broker 连接。输入地址或恢复本机模板；不连接时不显示虚构消息。
- mqtt_server：监听器还没有启动。设置绑定地址与最大客户端数后启动；不显示虚构客户端。
- tcp_client：还没有 TCP 会话。输入远端地址或选择本机预设；不会自动重连。
- tcp_server：还没有 TCP 监听器。绑定端口后启动；不显示虚构客户端。
- udp_lab：还没有 UDP 绑定。先确认端口没有被占用；没有绑定时不显示虚构远端。
- packet_inspector：分析台还没有帧。连接会话或从归档打开；空视图不显示示例报文。
- register_monitor：还没有监控会话。从活动会话导入点位或从模板创建；不显示虚构值。
- automation_rules：还没有自动化规则。从模板新建或导入配置；空规则集不会自动执行任何动作。
- script_console：还没有脚本。新建本机脚本或打开工作区文件；空编辑器不会自动执行。
- data_tools：还没有输入数据。粘贴字节串或选择本机文件；不显示虚构转换结果。
- network_tools：还没有诊断目标。输入域名/地址或选择本机接口；不伪造探测结果。

### Waiting

- dashboard：正在读取工作区索引，阻塞在本地磁盘 I/O；取消不会丢会话。
- serial_studio：请求已写入 COM3，尚未收到从站字节；取消不会丢帧。
- modbus_rtu_lab：请求帧已写入 COM3，尚未收到完整响应；超时证据保留。
- modbus_tcp_lab：请求 #132 已发出，尚未收到 TCP 响应；阻塞在设备/链路。
- mqtt_client：TCP 已建立，MQTT CONNACK 尚未返回；阻塞在 TLS 或 Broker。
- mqtt_server：监听器已绑定，当前没有新的 CONNECT；等待不是故障。
- tcp_client：SYN 已发，远端尚未接受连接；可以取消或仅重试一次。
- tcp_server：监听器已就绪，当前没有新的连接；可以保持或收起面板。
- udp_lab：端口已绑定，当前没有新的数据报；UDP 没有连接确认。
- packet_inspector：正在向更早加载 5,000 条证据，阻塞在本地磁盘 I/O；取消不删除分块。
- register_monitor：轮询请求已发出，尚未收到从站返回；取消保留上次快照。
- automation_rules：规则 #R-03 已启用，正在等待温度 > 80 °C；等待不是卡住。
- script_console：脚本已启动，正在等待本机文件读取；取消只终止本次运行。
- data_tools：已选择本机文件，正在等待磁盘返回；取消不修改源文件。
- network_tools：DNS 查询已发出，正在等待上游返回；可以切换 DNS。

### Processing

- dashboard：正在重建索引，已处理 860 / 1,284；可以继续浏览。
- serial_studio：正在解析串口帧，原始字节已保留；不会阻塞串口读取。
- modbus_rtu_lab：正在校验地址、功能码、字节数与 CRC；原始帧已保留。
- modbus_tcp_lab：正在解码寄存器并生成检索索引；原始字节先落保留区。
- mqtt_client：正在重放离线消息；可以继续浏览其他主题。
- mqtt_server：正在合并慢客户端积压；新消息仍保留，不会静默丢弃。
- tcp_client：接收流正在按 16 ms 合帧写入视图；视图不阻塞链路。
- tcp_server：正在合并广播队列；逐客户端记录成功/失败。
- udp_lab：正在按来源排序解析数据报；原始 datagram 已保留。
- packet_inspector：正在构建地址/事务/时间索引；部分结果可用。
- register_monitor：正在刷新 10 个点位；表格只更新可见行。
- automation_rules：规则已命中，正在串行执行 3 个动作；失败即停。
- script_console：脚本正在本机进程内运行；输出按行追加，UI 不阻塞。
- data_tools：正在做十六进制/字节序转换；输出保留来源。
- network_tools：DNS 已返回，正在按顺序执行 TCP 端口探测；结果逐条出现。

### Fault

- dashboard：`WORKSPACE_LOCK` · 工作区索引被占用；只读可开，修复后再写。
- serial_studio：`SERIAL_PORT_BUSY` · COM3 被 PID 3141 占用；历史帧仍在。
- modbus_rtu_lab：`RTU_CRC_MISMATCH` · 响应 6 B / CRC 不一致；先核对串口参数与从站 ID。
- modbus_tcp_lab：`MODBUS_EX_02` · 非法数据地址；链路在线，问题在从站映射。
- mqtt_client：`MQTT_TLS_CERT_EXPIRED` · 证书已过期；不要关闭验证绕过。
- mqtt_server：`MQTT_BIND_EADDRINUSE` · 1883 被 PID 8820 占用；不要反复点启动。
- tcp_client：`TCP_CONN_REFUSED` · 远端拒绝，SYN→RST；确认服务/端口。
- tcp_server：`TCP_BIND_EADDRINUSE` · 9000 被 PID 6712 占用；不要重复启动。
- udp_lab：`UDP_BIND_EADDRINUSE` · 502 被 PID 4410 占用；已归档数据报仍可查看。
- packet_inspector：`BUFFER_READ_FAILED` · 证据分块校验失败；先只读快照，停止新导出。
- register_monitor：`MODBUS_EX_02` · 点位地址越界；保留上次正常快照。
- automation_rules：`RULE_LOOP_GUARD` · 10 秒内触发 12 次；已拦截，未继续写。
- script_console：`SCRIPT_TIMEOUT` · 超过 8 秒已终止；stdout 保留，未完成动作未回滚。
- data_tools：`DATA_INVALID_HEX` · 偏移 0x12 出现非 HEX；源输入未修改。
- network_tools：`DNS_TIMEOUT` · 上游 8 秒未返回；不是本机网卡故障。

## 微文案

- 删除/清空：`清空当前视图（原始证据未删）`，不要写“清空数据”。
- 暂停：`暂停视图`；提示：`采集继续，后台 +N 帧`。
- 回到最新：`回到最新`；成功：`已合并暂停期间证据，视图回到最新`。
- 降采样：`按 1:10 降采样显示；原始帧仍完整保留`。
- 内存：`MEM 84% · 显示降采样；可在设置提高上限`。
- 导出：`流式导出；包含 rawBytes / parseStatus / faultCode`。
- 临时交接：`生成 24h 临时包；脱敏；不经过云端账号`。
- 重连：`仅重试一次` / `不要用重连掩盖远端拒绝`。
- 无数据：`没有活动对象；先建立最小会话`，不写“暂无数据”。
