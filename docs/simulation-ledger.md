# 模拟台账 · Simulation Ledger（审计轮汇总）

> 口径（硬约束 4）：**没有实测的写"模拟"**；旧截图不能当新证据。
> 版本：`1.1`　维护责任：MainAgent（模拟项登记）　最后更新：2026-12-03
> 本文件汇总 v9 阶段的模拟项（源：`dist/archive/pre-hygiene-2026-12-02/design__a-ultimate-v9/simulation-ledger.md`），
> 并补记阶段二交叉测试中因无真实硬件而使用的模拟替代。
> 模拟只替代"外部条件"（硬件/显示器/墙钟/网络对端），**不替代代码正确性**。

## 1. v9 阶段模拟项（沿用，未改动）

| 项目 | 模拟原因 | 模拟方法 | 影响 | 残余风险 |
|---|---|---|---|---|
| 串口收发 | 无真实串口硬件 | pyserial `loop://` + fake serial factory | RX/TX 帧路径 | 真实设备时序/分帧边界未真机验证 |
| 生产截图 | 无图形桌面 | `QT_QPA_PLATFORM=offscreen` + `grab()` | 视觉证据 | 字体渲染与真实桌面可能有差异 |
| 30 分钟长跑 | 墙钟成本 | 加速时钟/批量灌帧（SIMULATED_LONGRUN） | 内存增长曲线 | 真实 30 分钟逐秒未观测 |
| 1.8MB 文件发送 | 无设备 | fake transport 记录分块/重试/SHA-256 | 文件发送 | 真实吞吐/设备应答未验证 |
| DTR/RTS 电平 | 无 DTR/RTS 设备 | fake serial 记录 set_dtr/set_rts 与回滚 | 电平控制 | 真实电平变化未验证 |

## 2. 阶段二交叉测试的模拟替代（本次新增）

| 链路 | 模拟方式 | 真实部分 | 模拟部分 / 残余风险 |
|---|---|---|---|
| 1 串口采集→报文分析→帧详情→导出回读 | `loop://` 回环 + 真实 `SerialSessionService`/`PacketInspector` | 帧解析、导出、回读代码路径真实 | 物理串口时序/断帧未真机；导出回读为同进程文件往返 |
| 2 Modbus RTU 请求→寄存器监视→解码/CRC | 真实 `modbus_rtu_parser` + 构造字节帧 | CRC/解析/解码真实 | 无真实从站应答；寄存器值与真实设备无关 |
| 3 Modbus TCP→MBAP/PDU→轮询启停 | 真实 `modbus_tcp_parser` + 构造 MBAP 帧 | 解析/轮询启停状态机真实 | 无真实 PLC；网络时延未覆盖 |
| 4 TCP 客户端↔服务端回环→发送历史 | 真实 `tcp_server` + `tcp_client` 本机回环 | 真实套接字收发 | 本机回环，无跨机网络抖动 |
| 5 UDP 绑定/远端→空载荷与超长帧 | 真实 `udp_transport` 本机回环 | 真实数据报收发 | 空载荷/超长边界为构造用例 |
| 6 MQTT 客户端↔本地 broker↔服务端 | 真实 `amqtt` 本地 broker + paho 客户端 | 真实 MQTT 协议收发 | 本地 broker；云端 broker 未测 |
| 7 自动化规则→脚本控制台→输出/错误 | 真实 `rule_engine_service` + `script_console_service` | 规则匹配、脚本执行、错误捕获真实 | 脚本宿主为受限执行，非真实设备触发 |
| 8 数据工具编码/校验→回填发送台→实际发出 | 真实 `data_tools_service` + 构造发送 | 编解码/CRC 真实；回填走真实发送台 | 实际发出的对端为回环 |
| 9 网络诊断→成功/拒绝/超时三态→导出 | 真实 `network_tools_service` 只读探测 + 构造失败 | 探测/分类/导出真实 | 拒绝/超时为构造目标地址 |
| 10 配置保存→重启→恢复→直连 | 真实 `settings`/`workspace` 原子持久化 | 保存/恢复真实 | "重启"为进程内重建+子进程冷启动抽查 |
| 11 临时文件投递→发送→校验和与取消 | fake transport 记录分块/取消 | 分块/校验/取消逻辑真实 | 大文件真实链路吞吐未验证 |
| 12 缓冲压力/暂停渲染→恢复→计数守恒 | 加速灌帧（SIMULATED_LONGRUN） | 计数守恒、reload 合并真实 | 真实 30 分钟持续接收未逐秒观测 |
| 13 主题×页面×尺寸组合遍历 | 真实离屏渲染 4 组合 × 15 页 | 渲染、溢出测量、键盘可达真实 | offscreen 字体与真机差异 |
| 14 打包入口与 CLI | 真实 `protolink.exe`/`-m protolink`/`--smoke-check` | 入口与 CLI 真实执行 | 安装器签名为模拟（无证书） |
| 15 | 波形布局/状态审计 | 构造 24 条日志与 24 个寄存器采样（deterministic fixture） | 真实 `EventWaveformPanel`、主窗口与 QSS 渲染 | 不是真机 capture；只证明布局/六状态/Tab 可达 |

## 3. 明确标注

- 本文所有"模拟"均指**外部条件**替代，不是指代码未测。每个模拟项的真实部分见中间列。
- 演示路径（`docs/VALIDATION.md` §演示路径）与截图使用离屏渲染；不得表述为"真机硬件实测"。
