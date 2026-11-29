# ProtoLink P7 · 14 页面统一改造方案

日期：2026-11-29
状态：**P7 已全部完成 19/19 = 100%**。下文 §1 为开工前(3/19)的历史差距矩阵，保留作方案依据；当前完成态以 `P7-EXECUTION_PROGRESS.md` 与 `docs/STATUS.md` 为准。

## 1. 当前页面覆盖真相（历史快照 · 开工时 3/19）

> 注：以下为 2026-11-29 开工时的差距快照。**现已全部收敛**：14 页全部迁移、`packet_inspector` 已有独立页面。当前 19/19 完成。

- 15 个 catalog 模块全部可进入；串口页已完成 v9 生产改造。
- 其余 **14 个模块仍是旧页面级 UI**，只共享了新的主题、导航壳层、部分全局组件。
- 按页面深度覆盖算：**1/15 ≈ 6.7%**。
- 按 P7 任务算：**3/19 ≈ 15.8%**；P7-01、P7-02、P7-03 已完成，P7-04 工作台总览待开始。
- `packet_inspector` 目前没有独立页面；选它时主区回落到 dashboard，底部报文分析台 Dock 显示内容。P7-15 要补独立页面。

## 2. 设计决策

P7 不直接复制串口页的“接收流 + 发送台”到所有模块。按页面族定义四套母版，避免生搬硬套：

| 页面族 | 适用页面 | 母版结构 |
|---|---|---|
| A 总览 | dashboard | 状态总览 + 最近会话 + 快捷入口 + 模块健康 |
| B 传输链路 | tcp_client / tcp_server / udp_lab / mqtt_client / mqtt_server | 30px 链路条 + 接收/消息流 + 常驻发送台 + 右侧状态/详情 |
| C 协议调试 | modbus_rtu_lab / modbus_tcp_lab / register_monitor | 请求组装区 + 响应/寄存器表 + 右侧帧详情 + 底部报文台 |
| D 工具/自动化 | packet_inspector / data_tools / network_tools / script_console / automation_rules | 工具导航/规则列表 + 主编辑/结果区 + 右侧证据/运行日志 |

共享约束：

- 保留 15 个 catalog page id，不删除、不改名。
- 只用 v9 token / `theme_qt.py` 一套颜色；不新增第二套 QSS。
- 每个页面必须有：模块头、主操作区、空/等待/处理/异常/正常五态提示、状态与证据。
- 传输类页面统一“链路条 + 接收流 + 常驻发送台”；协议类统一“请求 + 响应 + 证据”；工具类统一“输入 + 结果 + 证据”。
- 页面级布局不写死整页高度；1280 无横向溢出。
- 业务逻辑复用现有 service / transport / catalog，不重写协议层。
- 数据表统一 `QTableView + QAbstractTableModel`，不新增 `QTableWidget` 承载大数据。

## 3. 14 页差距矩阵

| 页面 | Key | 当前实现 | v9 差距 | 目标母版 | 任务 |
|---|---|---|---|---|---|
| 工作台总览 | dashboard | 模块说明卡 + 目录 + 验收清单 | 信息层级偏文档；缺最近会话、健康度、快捷动作 | A | P7-04 |
| TCP 客户端 | tcp_client | 连接表单 + Tab（连接/发送/接收）+ 文本日志 | 无统一链路条；发送与接收割裂；缺少状态/证据右栏 | B | P7-05 |
| TCP 服务端 | tcp_server | 监听表单 + Tab + 会话文本 | 多会话不可视化；广播/单会话边界不清 | B | P7-06 |
| UDP 工作台 | udp_lab | 绑定/发送/接收 Tab + 文本 | 无连接态与目标地址常驻；收发日志弱 | B | P7-07 |
| MQTT 客户端 | mqtt_client | 连接/订阅/发布 Tab + 文本 | 主题树、消息流、发布台未形成工作面 | B | P7-08 |
| MQTT 服务端 | mqtt_server | 服务/认证/消息 Tab + 文本 | 缺客户端列表、主题/消息、运行状态总览 | B | P7-09 |
| Modbus RTU 调试台 | modbus_rtu_lab | 请求表单 + Tab + 文本预览 | 请求/响应/寄存器不在一屏；证据链弱 | C | P7-10 |
| Modbus TCP 调试台 | modbus_tcp_lab | 请求表单 + Tab + 文本预览 | 与 RTU 重复但未共享协议工作面；右栏详情弱 | C | P7-11 |
| 寄存器监视 | register_monitor | Tab + 旧表格/文本 | 表格未虚拟化；字节序/缩放/证据不突出 | C | P7-12 |
| 自动化规则 | automation_rules | Tab + 规则表单 + 动作区 | 规则列表/编辑器/运行日志三者割裂 | D | P7-13 |
| 脚本控制台 | script_console | 代码输入 + 输出文本 | 缺运行历史、错误证据、命令面板式操作 | D | P7-14 |
| 报文分析台 | packet_inspector | 底部 Dock + `PacketConsoleWidget`，无独立页面 | 需要独立页面：筛选 + 虚拟表 + 详情 + 回放 | D | P7-15 |
| 数据工具 | data_tools | 输入/输出两个文本框 | 工具卡片化不足；无结果校验/复制/历史 | D | P7-16 |
| 网络诊断 | network_tools | 本地/解析结果文本框 | 诊断项、风险边界、结果证据未形成工作面 | D | P7-17 |

## 4. 推荐施工顺序

不按导航顺序，按“先定语法、再复用”的顺序：

1. **P7-01** 冻结 14 页现状：截图、尺寸、页面入口、当前结构。
2. **P7-02** 出四套页面母版（HTML 设计稿）：总览、传输、协议、工具。
3. **P7-03** 把母版落成共享 Qt 原语与 QSS：
   `PageHeader / LinkBar / WorkbenchPage / RecordTable / DetailPane / FormDrawer / EmptyState / EvidenceStrip`。
4. **P7-04** 工作台总览：先做 A 母版，风险最低。
5. **P7-05** TCP 客户端：作为 B 传输母版的参考页。
6. P7-06 TCP 服务端、P7-07 UDP、P7-08 MQTT 客户端、P7-09 MQTT 服务端：复制 B 母版，逐页差异化。
7. **P7-10** Modbus RTU：作为 C 协议母版参考页。
8. P7-11 Modbus TCP、P7-12 寄存器监视：复制 C 母版。
9. **P7-15** 报文分析台：先补独立页面，再做 D 工具母版。
10. P7-13 自动化规则、P7-14 脚本控制台、P7-16 数据工具、P7-17 网络诊断：按 D 母版收口。
11. **P7-18** 跨页验收：1440/1280 暗/亮、五态、键盘、DPI、长表。
12. **P7-19** 交付文档与回滚说明。

并行规则：P7-04 之后可以按页面文件并行，但 `main_window.py` 只能串行；同一共享原语不得两个任务同时改。

## 5. 页面验收的统一标准

每页至少满足：

- 1440×900 暗/亮：无横向溢出；主区不被右栏压扁。
- 1280×800 暗/亮：无横向溢出；关键操作仍可见。
- 空/等待/处理/异常/正常五态都有标题、说明、主/次动作。
- 所有操作有反馈：成功、失败、超时、取消，不允许静默。
- 表格使用模型/视图；没有每行 widget；长表滚动不冻结。
- 证据区保留原始字节/原始文本，不用中文映射改写原始数据。
- 不出现 `DEMO / MOCK / TEMP / DEBUG / 原型示意`。
- 页面可键盘操作：Tab 顺序、Esc 关闭最上层、主操作有快捷键。

## 6. 风险

1. **14 页不是 14 次复制**：TCP/UDP/MQTT/Modbus 的业务语义不同，B/C 母版必须允许差异化。
2. **`packet_inspector` 是结构性缺口**：它不是换皮，需要新增独立页面和页面注册。
3. **共享文件冲突**：`main_window.py`、`theme_qt.py`、共享 widgets 是热点，必须串行。
4. **旧页面功能多**：不能为了统一视觉删功能；先保留 service 绑定，再换壳。
5. **不要一次全改**：每页独立 verify + 截图，否则回滚困难。

## 7. 结论

P7 的正确起点不是“把 14 个页面一起重写”，而是：

**P7-01 基线 → P7-02 四套母版 → P7-03 共享原语 → 14 页逐页迁移 → P7-18 跨页验收。**

任务清单见 `p7-tasks.yaml`；进度板见 `P7-EXECUTION_PROGRESS.md`。

---

## 交付补充（2026-11-29，P7 完成）

- 14 页全部迁移完成，均使用 P7 共享原语与 v9 token，无第二套颜色/QSS。
- 页面→母版映射：A=dashboard；B=tcp_client/tcp_server/udp_lab/mqtt_client/mqtt_server；C=modbus_rtu_lab/modbus_tcp_lab/register_monitor；D=packet_inspector/automation_rules/script_console/data_tools/network_tools。
- `packet_inspector` 已有独立页面（`PacketInspectorPanel`，复用 `PacketConsoleWidget` 模型），不再回落 dashboard。
- 每页都通过 WorkbenchPage/PageHeader 提供页头（全局 hero 在 P7 页隐藏，`P7_HEADER_PAGES`）与应用级右栏（300/278）。
- 生产截图：`p7-production-shots/`（42 张整窗 + 8 张 component-state + manifest）。
- 回滚：每个页面文件独立，按 `p7-tasks.yaml` 的 rollback 逐个还原对应 `*_panel.py` 即可；`main_window.py` 的 `P7_HEADER_PAGES`/`_register_panel_page` 可整体回退。
