# ProtoLink A v2 · 15 页面规范

> 设计包状态：15/15 页已有布局与状态文案；生产 Qt 尚未按本规范改造。  
> 本文件是改造工作流 `resources/workflow.yaml` 的唯一页面口径。  
> 共同壳层：226px 侧栏、50px 顶栏、38px 页签、28px 状态样张条、216/34px Dock、25px 状态栏；参考窗口 1440×900，最小 1180×760。

## 0. 五个页面原型（不是 15 套互不相干的页面）

| 原型 | 页面 | 统一结构 | 不能做什么 |
|---|---|---|---|
| `overview` | dashboard | 指标带 / 活跃会话 / 最近事件 / 模块地图 | 无来源的假图表 |
| `request` | modbus_rtu_lab、modbus_tcp_lab | 请求表单 / 寄存器表 / 帧预览 / 事务时序 | 无二次确认的批量写 |
| `terminal` | serial_studio、mqtt_client、mqtt_server、tcp_client、tcp_server、udp_lab、script_console | 连接或监听 / 流或编辑器 / 发送或输出 / 上下文指标 | 无限 DOM 行、虚构在线对端 |
| `matrix` | register_monitor、automation_rules、data_tools、network_tools | 目标 / 点位·规则·工具矩阵 / 选中详情 / 证据或阈值 | 刷新时重建全表 |
| `inspector` | packet_inspector | 全页虚拟流 / 选中帧详情 / 缓冲健康；Dock 摘要共享同一数据源 | 两份独立数据、静默丢原始证据 |

**结论：** 不再以 Modbus TCP 单页为母版复制。只复用壳层、hero、状态契约、右侧上下文与 Dock；每页按原型组织内容。  
**报文分析台：** 采用“独立页 + 底部 Dock 摘要”双入口；导航进入独立页，Dock 始终显示同一保留区的摘要，不再回落到 dashboard。

---

## 1. `dashboard` · 工作台总览

- **原型**：overview。**主操作**：新建会话。**次操作**：工作区设置。
- **页签**：总览 / 最近会话 / 运行健康。
- **数据区**：4 个指标（活跃会话、缓冲帧、未闭合事件、运行时长）；活跃会话表（最多 3 行 + 查看全部）；最近事件（4 条）；模块地图（15 个入口，必须包含 MQTT 服务端）。
- **右侧上下文**：工作区（路径、配置、会话、账号、写入）；数据保留（buffer/retained/mem + 说明）；快捷开始（4 个真实入口）。
- **状态**：
  - empty：工作区还没有会话；只提供新建/模板入口，不显示示例会话。
  - waiting：索引读取阻塞；显示最后读取、已等待、超时；取消不丢会话。
  - processing：重建索引；显示进度、阶段、部分结果；可后台继续。
  - fault：`WORKSPACE_LOCK`；owner=local-workspace，boundary=本地文件锁，evidence=PID，recovery=关闭占用进程/只读打开。
- **长数据**：只显示计数与健康百分比；不把 184k 帧铺成 DOM。
- **Qt 入口**：现有 `main_window.py::_build_dashboard_panel`；新增 page objectName 见 `objectname-map.md`。
- **验收**：15 个模块入口全部可点；空态无假会话；内存提示能说明“显示降采样，非数据丢失”。

## 2. `serial_studio` · 串口工作台

- **原型**：terminal。**主操作**：打开串口。**次操作**：扫描串口。
- **页签**：连接 / 收发终端 / 帧与统计。
- **数据区**：串口参数（端口/波特率/8N1/流控/超时/回显）；收发终端（TX/RX/SYS 行 + HEX composer）；必要时追加“线路参数/帧模板”卡，避免首屏空洞。
- **右侧上下文**：端口状态（独占、驱动、打开时长）；帧统计（RX/TX/CRC/奇偶）；事件流 4 条。
- **状态**：
  - empty：还没有打开串口；不显示虚构 COM 在线设备。
  - waiting：`COM3 · 9600 8N1 · UNIT 1` 等串口响应；显示 elapsed/timeout、缓冲、取消/重试。
  - processing：解析串口帧；原始字节先保留，可继续浏览。
  - fault：`SERIAL_PORT_BUSY`；owner=local-os，boundary=系统串口资源，evidence=PID，recovery=释放或换端口。
- **长数据**：终端只显示最后 N 行 + 可检索窗口；RX/TX 计数单调增长；暂停视图不暂停串口读取。
- **Qt**：`SerialStudioPanel` 现有类；保持 `QPlainTextEdit` 流 + `QLineEdit` composer；不做整表刷新。
- **验收**：终端时间不重叠方向列；composer 四列布局；失败态不自动重连。

## 3. `modbus_rtu_lab` · Modbus RTU 调试台

- **原型**：request。**主操作**：发送请求。**次操作**：读取配置。
- **页签**：请求 / 帧 / CRC / 事务时序。
- **数据区**：从站 ID、功能码、起始地址、数量、轮询、字节序；请求帧 CRC 分色；事务时序；寄存器快照（4 行可见）。
- **右侧上下文**：串口会话；响应 RTT 迷你趋势；快速动作；事件流。
- **状态**：
  - empty：还没有 RTU 从站；打开串口或模板，不显示虚构寄存器。
  - waiting：等待 COM3/UNIT1；显示最后发送、elapsed、timeout、重试 0/2。
  - processing：校验 RTU 帧；地址/功能码/CRC 分阶段。
  - fault：`RTU_CRC_MISMATCH`；owner=serial-link，boundary=帧完整性，evidence=实际/期望 CRC，recovery=检查波特率/校验位/从站 ID。
- **长数据**：寄存器表只更新可见行；请求 JSON 保留原始字节；CRC 错误不能靠重连掩盖。
- **Qt**：`ModbusRtuLabPanel`；帧预览建议 `QFrame#FrameHexView`，寄存器 `QTableView`。
- **验收**：CRC 失败显示原始帧与 owner；写操作需确认；empty 不出现 40001 假值。

## 4. `modbus_tcp_lab` · Modbus TCP 调试台

- **原型**：request。**主操作**：发送请求。**次操作**：断开。
- **页签**：请求配置 / 预览与解析 / 回放与导出。
- **数据区**：起始地址、数量、功能码、轮询、超时、字节序；实时寄存器表（地址/名称/DEC/HEX/更新时间）；请求帧预览（MBAP/PDU 分色）。
- **右侧上下文**：链路上下文（本地/远端/UNIT/RTT/收发帧/异常/内存/重连）；RTT 趋势；快速动作；事件流。
- **状态**：
  - empty：没有活动会话；不显示示例寄存器。
  - waiting：请求已发出，设备未回；显示事务与缓冲；取消不丢帧。
  - processing：解析 1,284 帧；显示原始字节、长度/事务校验、寄存器解码、索引。
  - fault：`MODBUS_EX_02`；owner=remote-device，boundary=远端拒绝，evidence=原始帧 #E-0412，recovery=调整地址后重试。
- **长数据**：寄存器表虚拟化；Dock 与页面共用 FrameBuffer；导出 JSONL/CSV 必须带 rawBytes。
- **Qt**：`ModbusTcpLabPanel`；保留现有 `PacketConsoleWidget`，页面内表格与 Dock 不双写。
- **验收**：Modbus EX 02 卡片能说明链路仍在线；寄存器表不出现整表重排；从页签切换返回不丢滚动位置。

## 5. `mqtt_client` · MQTT 客户端

- **原型**：terminal。**主操作**：连接 Broker。**次操作**：断开。
- **页签**：连接/订阅 / 消息流 / 发布。
- **数据区**：Broker URL、Client ID、QoS、Keepalive、Clean session、TLS；订阅表；消息流；发布 composer。
- **右侧上下文**：连接指标（TLS、keepalive、订阅、QoS 积压、重连、缓冲）；发布卡；事件流。
- **状态**：
  - empty：还没有 Broker 连接；不显示虚构消息。
  - waiting：TCP 已建但 CONNACK 未回；显示 endpoint/elapsed/timeout；仅重试一次。
  - processing：离线消息重放；显示离线队列/主题校验/投递/索引。
  - fault：`MQTT_TLS_CERT_EXPIRED`；owner=broker/tls，boundary=证书验证，evidence=notAfter，recovery=更新 CA/Broker 证书。
- **长数据**：消息流只渲染视口；QoS 积压可解释；凭据不进临时交接包。
- **Qt**：`MqttClientPanel`；TLS 错误不能自动关闭验证。
- **验收**：订阅表列对齐；TLS 失败不重连风暴；发布失败保留在离线队列并提示。

## 6. `mqtt_server` · MQTT 服务端

- **原型**：terminal。**主操作**：启动监听。**次操作**：停止监听。
- **页签**：监听器 / 客户端 / 主题树。
- **数据区**：绑定地址、端口、最大客户端、认证、TLS、心跳超时；客户端表（Client ID/地址/订阅/QoS/最近活动）；主题树。
- **右侧上下文**：服务端指标（clients/refused/retained/queue）；保留消息；事件流。
- **状态**：
  - empty：监听器未启动；不显示虚构客户端。
  - waiting：已绑定但无新 CONNECT；等待是正常状态。
  - processing：慢客户端积压合并；不静默丢消息。
  - fault：`MQTT_BIND_EADDRINUSE`；owner=local-os，boundary=端口资源，evidence=PID，recovery=终止占用/改端口。
- **长数据**：客户端队列按连接限流；主题树只显示前 N 个热门主题，可搜索；保留消息有计数。
- **Qt**：`MqttServerPanel`；`QTreeView` 主题树 + 虚拟模型。
- **验收**：3 个客户端行对齐；慢队列提示明确；停止监听不断已导出的证据。

## 7. `tcp_client` · TCP 客户端

- **原型**：terminal。**主操作**：连接。**次操作**：断开。
- **页签**：连接 / 收发 / 预设。
- **数据区**：远端地址、端口、连接超时、Keepalive、Nagle、本地绑定；接收流；HEX composer。
- **右侧上下文**：会话统计；快速动作；事件流。
- **状态**：
  - empty：还没有 TCP 会话；不自动重连。
  - waiting：SYN 已发，远端未接受；显示 endpoint/elapsed/timeout；取消/重试一次。
  - processing：接收批量按 16 ms 合帧写视图；原始字节先落保留区。
  - fault：`TCP_CONN_REFUSED`；owner=remote-host，boundary=远端拒绝，evidence=SYN→RST，recovery=确认服务/端口。
- **长数据**：接收流保留窗口；暂停只冻结视图；不把 92k 帧放入 DOM。
- **Qt**：`TcpClientPanel`；`QPlainTextEdit#StreamConsole` + 虚拟缓冲。
- **验收**：接收流时间/方向/正文分列；失败不自动重连；空态无假连接。

## 8. `tcp_server` · TCP 服务端

- **原型**：terminal。**主操作**：启动监听。**次操作**：停止监听。
- **页签**：监听器 / 客户端 / 广播。
- **数据区**：绑定地址、端口、最大连接、接受策略、空闲超时、Keepalive；客户端表；广播 composer。
- **右侧上下文**：监听指标（accepted/refused/RX/TX）；快速动作；事件流。
- **状态**：
  - empty：监听器未启动；不显示虚构客户端。
  - waiting：已绑定无新连接；等待正常。
  - processing：合并广播队列；逐客户端记录成功/失败。
  - fault：`TCP_BIND_EADDRINUSE`；owner=local-os，boundary=端口资源，recovery=终止占用/改端口。
- **长数据**：客户端表最多视口行；广播不阻塞慢客户端；拒绝计数可见。
- **Qt**：`TcpServerPanel`；连接表 `QTableView`。
- **验收**：4 个客户端行对齐；广播结果不静默；停止监听保留归档。

## 9. `udp_lab` · UDP 工作台

- **原型**：terminal。**主操作**：绑定端口。**次操作**：解除绑定。
- **页签**：绑定 / 数据报 / 发送。
- **数据区**：绑定地址、端口、接收缓冲、广播、多播、空闲超时；数据报流；HEX composer。
- **右侧上下文**：绑定状态；最近端点；事件流。
- **状态**：
  - empty：还没有 UDP 绑定；不显示虚构远端。
  - waiting：端口已绑定，等待数据报；UDP 无连接确认，等待正常。
  - processing：按来源排序解析；datagram 原始保留。
  - fault：`UDP_BIND_EADDRINUSE`；owner=local-os，boundary=端口资源，recovery=终止占用/改端口。
- **长数据**：数据报按来源聚合；丢包/乱序是语义，不得隐藏；只渲染视口。
- **Qt**：`UdpPanel`；数据报流与 UDP socket 解耦。
- **验收**：等待态不被误判为故障；端点列表可追溯；空态无假数据。

## 10. `packet_inspector` · 报文分析台（独立页）

- **原型**：inspector。**主操作**：暂停视图。**次操作**：导出 JSONL。
- **页签**：分析 / 构建视图 / 重放。
- **数据区**：全页虚拟报文表（时间/方向/会话/协议/摘要/长度/原始字节）；过滤 chip + 搜索；暂停工具条；加载更早 5,000；选中帧高亮。
- **右侧上下文**：选中帧详情（hex dump + MBAP/PDU parse tree + copy）；缓冲与保留（total/retained/mem）；视图事件。
- **Dock**：同一保留区的摘要；暂停/继续、回到最新、清空、导出；不得成为第二套数据源。
- **状态**：
  - empty：分析台还没有帧；可从活动会话或归档打开；空视图不显示示例报文。
  - waiting：向更早加载证据被本地磁盘阻塞；显示 segment/elapsed；取消不删除分块。
  - processing：构建检索索引；原始帧先保留；部分结果可检索。
  - fault：`BUFFER_READ_FAILED`；owner=local-buffer，boundary=证据落盘，evidence=checksum mismatch，recovery=重试或只读快照。
- **长数据**：50k 只降采样显示；暂停视图不暂停采集；加载更早不跳滚动位置；原始证据永不丢弃；8h soak 是验收项。
- **Qt**：现有 `PacketInspectorDock` 保留；新增独立 `PacketInspectorPage`，共用 `PacketConsoleWidget` 或同一 `QAbstractTableModel`。
- **验收**：导航“报文分析台”不再回 dashboard；页面与 Dock 计数一致；50k/暂停/加载更早/导出均有反馈；无逐行动画。

## 11. `register_monitor` · 寄存器监视

- **原型**：matrix。**主操作**：开始轮询。**次操作**：导入点位。
- **页签**：寄存器 / 趋势 / 阈值。
- **数据区**：会话、起始地址、点位数量、字节序、轮询、异常策略；实时点位表（地址/名称/值/HEX/趋势/状态）。
- **右侧上下文**：选中点位（当前值、趋势、阈值、mini 趋势）；阈值（预警/严重/冷却）；事件流。
- **状态**：
  - empty：还没有监控会话；不显示假点位。
  - waiting：轮询请求已发，设备未回；显示 elapsed/timeout；取消保留上次快照。
  - processing：刷新 10 个点位；只更新可见行与趋势缓存。
  - fault：`MODBUS_EX_02`；owner=remote-device，boundary=地址映射，recovery=调整起始地址/数量。
- **长数据**：点位表不整表刷新；趋势数据降采样；高频模式只更新数字不重建控件。
- **Qt**：`RegisterMonitorPanel`；表格用 `QAbstractTableModel` + delegate。
- **验收**：5 行点位离开/返回保持滚动位置；异常保留上次值并标记；阈值单位正确。

## 12. `automation_rules` · 自动化规则

- **原型**：matrix。**主操作**：启用规则。**次操作**：新建规则。
- **页签**：规则 / 运行记录 / 安全。
- **数据区**：规则列表（状态灯/名称/触发→动作/运行标记）；规则详情（触发/冷却/执行方式/动作 1–3）。
- **右侧上下文**：运行记录（触发、循环保护、重连、归档）；安全边界；事件流。
- **状态**：
  - empty：还没有规则；不自动执行任何动作。
  - waiting：规则已启用，等待条件；等待不是卡住；显示 cooldown。
  - processing：执行规则动作；串行、失败即停；显示阶段。
  - fault：`RULE_LOOP_GUARD`；owner=rule-engine，boundary=防抖/冷却，evidence=12 triggers/10s，recovery=增加冷却或修条件。
- **长数据**：规则执行记录只显示最近 N 条；自动写操作需确认与冷却；禁用规则保留历史。
- **Qt**：`AutomationRulesPanel`；规则列表 `QListWidget`，详情表单。
- **验收**：循环保护可解释；自动写失败不继续后续动作；规则状态灯不只靠颜色。

## 13. `script_console` · 脚本控制台

- **原型**：terminal。**主操作**：运行脚本。**次操作**：打开脚本。
- **页签**：脚本 / 环境 / 输出。
- **数据区**：代码工具栏（路径/编码/保存/运行）；代码编辑器（行号/语法色）；运行参数（超时/外联/失败策略）。
- **右侧上下文**：输出 console（RUN/OUT/WARN）；运行时（PID/CPU/内存/外联/输出行）；事件流。
- **状态**：
  - empty：还没有脚本；空编辑器不执行。
  - waiting：脚本等待外部 I/O；可取消，保留输出。
  - processing：编译/执行/刷新输出/写证据；UI 不阻塞。
  - fault：`SCRIPT_TIMEOUT`；owner=local-script，boundary=超时 8s，evidence=stdout 行数，recovery=减少循环或提高超时。
- **长数据**：输出只保留最后 N 行 + 可导出；超时终止进程，不静默；默认无网络外联。
- **Qt**：`ScriptConsolePanel`；`QPlainTextEdit` + 高亮器；运行在子进程/IPC。
- **验收**：代码区可选中/复制；超时证据可导出；空态不自动运行示例。

## 14. `data_tools` · 数据工具

- **原型**：matrix。**主操作**：转换。**次操作**：选择文件。
- **页签**：工具 / 转换 / 历史。
- **数据区**：6 个工具（HEX↔文本、字节序、CRC、JSON、寄存器解码、导出预览）；输入/输出双栏；来源/长度/校验/写盘说明。
- **右侧上下文**：输入来源；历史 3 条；事件流。
- **状态**：
  - empty：还没有输入数据；不显示虚构结果。
  - waiting：等待文件读取；取消不改源文件。
  - processing：转换字节序/编码；输出保留来源。
  - fault：`DATA_INVALID_HEX`；owner=local-parser，boundary=输入格式，evidence=offset/字符，recovery=修正字节串/切文本模式。
- **长数据**：转换只在内存；导出落盘；大文件分块读取，输出预览限量。
- **Qt**：`DataToolsPanel`；输入/输出 `QPlainTextEdit`，工具列表 `QListWidget`。
- **验收**：转换可逆；输入不被修改；错误定位到 offset。

## 15. `network_tools` · 网络诊断

- **原型**：matrix。**主操作**：开始诊断。**次操作**：刷新接口。
- **页签**：接口 / 诊断 / 结果。
- **数据区**：本机接口（4 个，活动/本地/手动）；诊断结果（接口/DNS/TCP/UDP，成功/失败/RTT）；目标与探测项。
- **右侧上下文**：诊断目标；结果详情（DNS、TCP 1883 REFUSED）；事件流。
- **状态**：
  - empty：还没有诊断目标；不伪造探测结果。
  - waiting：等待 DNS；显示 elapsed/timeout，切换 DNS 或重试。
  - processing：按顺序探测 TCP/UDP；结果逐条出现。
  - fault：`DNS_TIMEOUT`；owner=remote-dns，boundary=域名解析，evidence=query id，recovery=切换 DNS/稍后重试。
- **长数据**：结果只保留最近一次 + 历史可导出；诊断不修改系统网络设置；不默认上传拓扑。
- **Qt**：`NetworkToolsPanel`；结果表 + 详情卡；异步 QProcess/线程，不阻塞 UI。
- **验收**：REFUSED 与 TIMEOUT 区分；结果只在本机；空态无假接口。

---

## 16. 共用硬约束

1. **对象先于状态**：每一页必须先显示“当前对象是谁”，再显示状态；禁止只有 toast 没有对象。
2. **一个主操作**：每页只有一个 `PrimaryAction`；破坏性写操作必须二次确认。
3. **右侧上下文不是装饰**：必须包含对象身份、关键指标、事件；窄窗 <1240px 时整列下移，不横向滚动。
4. **空态不造数据**：没有会话时不显示示例寄存器、假客户端、假报文；可用空视图说明。
5. **故障五件套**：faultCode / owner / boundary / evidence / last success + recovery，缺一不可。
6. **长数据六件套**：暂停视图 / 后台缓冲 / 回到最新 / 加载更早 / 降采样可见 / 保留策略；原始证据不丢。
7. **搜索与过滤**：Dock 与报文页共用过滤语义；过滤不改原始数据，只改视图。
8. **键盘**：Ctrl+K、Space、Esc；所有浮层可 Esc 关闭；焦点不丢。
9. **双主题**：同一结构生成 dark/light；不能只换背景；状态色在两种主题都要可读。
10. **不重命名既有 objectName**：见 `objectname-map.md`；新组件只做增量。
