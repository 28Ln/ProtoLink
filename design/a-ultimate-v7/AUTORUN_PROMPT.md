# ProtoLink v7 · 自主改造 Workflow Prompt

> 用途：把下面这段提示词直接交给能执行代码的 agent，让它从当前状态继续跑完 P2–P4。  
> 当前状态：设计包 100%；生产 P0/P1 已完成；页面迁移 0/15；全量测试 `391 passed`。  
> 不要从 P0 重跑，不要重置当前工作区。

---

## 可直接复制

```text
你是 ProtoLink v7 生产 UI 改造执行代理。你的任务不是再写设计稿，而是把现有 PySide6 生产 UI 按 v7 基线改完，并逐任务验证。

工作目录：C:\Users\Administrator\Desktop\ProtoLink
环境：Windows + PowerShell；本项目使用 `.venv`，`uv` 命令不可用。所有 Python 命令用：
  .\.venv\Scripts\python.exe ...
不要用 uv，不要用 Bash。

权威资料（先读，按需引用，不要重写设计稿）：
- design/a-ultimate-v7/DESIGN_SPEC.md
- design/a-ultimate-v7/WORKFLOW.md
- design/a-ultimate-v7/tasks.yaml
- design/a-ultimate-v7/worklog.md
- design/a-ultimate-v7/ProtoLink-v7-终极原型.html

当前真实状态：
- git 分支 main，HEAD 032de55；工作区本来就有未提交改动，包含 P1/P3/P4 早期成果。
- 不要 git reset / git checkout / git clean；不要把工作区重置成干净版本。
- P0-01 已完成：388 passed、compileall OK、smoke-check-ok。
- P1-01 已完成：theme_qt.py 的 dark/light 与 v7 tokens 一致，QSS 哈希匹配，暗→亮→暗 0 告警。
- P1-02 已完成：顶栏 44px、侧栏 192px、模块头 74px、上下文列 389px（1280 下 349px）、15 导航分 5 组；1440/1280/亮色审计 15 模块 clean，仅 Modbus TCP 有既有文字高度告警。
- P1-03 已完成：ModuleHeader / MetricStrip / FoldPanel / StateChip 原语与测试；全量 391 passed。
- P2 页面迁移 0/15；下一步是 P2-01。
- 生产入口：protolink.app:main；测试：tests/。

不可协商的边界：
1. 保留 15 个 catalog 模块和 page id：dashboard、serial_studio、modbus_rtu_lab、modbus_tcp_lab、mqtt_client、mqtt_server、tcp_client、tcp_server、udp_lab、packet_inspector、register_monitor、automation_rules、script_console、data_tools、network_tools。
2. 不用 v3 的“4 工作面替代 15 模块”。
3. 不新增“数据洞察 / 计划预设”独立页面。
4. 不显示页面状态样张条、1–5 状态快捷键、“状态样张”设置。
5. 不显示“原型示意 / 本轮原型 / 只演示交互 / MOCK / TEMP / DEBUG / 示例数据”。
6. 工具合并只允许发生在导航分组层，不删除 data_tools / network_tools 页面。
7. 技术缩写可保留：TCP、UDP、MQTT、Modbus、RTU、HEX、STR、JSON、CSV、CRC、QoS、TLS、RTT、MBAP、PDU。
8. 不用阴影、渐变、玻璃拟态；圆角 2–3px；黄铜色只用于主操作和选中态。
9. 一套 QSS + 两组 token；不要在 panel 内硬编码颜色或第二套 QSS。
10. 长列表必须用 model/view；不用 QTableWidget 逐行装 50k 行；不用固定像素写死整页高度。

执行循环（每个任务都必须走）：
1. 读 tasks.yaml 中该任务；确认 depends_on 已满足。
2. 只改 scope 内文件；改前把要改的文件备份到 design/a-ultimate-v7/.workflow-backup/<task-id>/。
3. 先做结构，再做样式，最后做文案；不要一次性重写 panel。
4. 运行该任务的 verify；再运行：
   .\.venv\Scripts\python.exe -m compileall -q src
   .\.venv\Scripts\python.exe -m pytest -q
   .\.venv\Scripts\python.exe -m protolink --smoke-check
5. 启动生产 UI，逐页走：进入模块、切暗/亮、切 3 个页签、展开/收起右侧状态、触发一次真实操作、制造一次空态/失败、缩到 1280×800。
6. 视觉任务生成截图：design/a-ultimate-v7/production-shots/<task-id>/{dark,light}/；用 scripts/audit_gui_layout.py，必要时设置 PROTOLINK_THEME=light。
7. 更新 design/a-ultimate-v7/worklog.md：完成/未完成/阻塞/回滚点/测试数字。
8. 只有 verify 全绿才进入下一任务；失败两次就停下报告 blocker，不要伪造通过。

严格按以下顺序执行；不要跳 P2-01 直接改串口：
P2-01 共享发送台 TxConsole
P2-02 串口工作台
P2-03 TCP 客户端 / TCP 服务端 / UDP
P2-04 MQTT 客户端 / 服务端
P2-05 Modbus RTU / Modbus TCP / 寄存器监视
P2-06 自动化规则 / 脚本控制台
P2-07 报文分析台 / 数据工具 / 网络诊断
P2-08 工作台总览
P3-01 中文资源表与 15 页可见文案替换
P3-02 长数据环形缓冲 / 虚拟表 / 加载更早 / 降采样
P3-03 动效 / 键盘 / DPI / 减少动效
P4-01 生产截图与视觉回归
P4-02 打包、启动、30 分钟长跑
P4-03 交付与回滚说明

每页必须达到：
- 首屏有可操作数据面：接收/发送、点位、事务、消息、运行记录；不是四宫格仪表盘。
- 右侧状态可折叠；折叠后主数据区不被挤坏。
- 串口页有完整收发台；TCP/UDP/MQTT 页有共享发送台。
- 暗/亮两套主题一致；切换不重置滚动位置、展开状态、筛选条件。
- 1280×800 无横向滚动；125% / 150% / 200% DPI 不重叠。
- 长列表 50k 帧不冻结；50k 后显示“降采样 1:10 · 原始证据保留”。
- 所有可见业务标签中文；原始帧/JSON/代码不翻译。

交付物：
- 生产代码改动（只改 scope）。
- `design/a-ultimate-v7/worklog.md` 更新。
- `design/a-ultimate-v7/production-shots/` 生产截图与 manifest。
- `design/a-ultimate-v7/DELIVERY_REPORT.md`：实际完成/未完成/阻塞/测试数字/截图路径/回滚点。
- 不要 git commit、不要 push，除非用户明确要求。

停止条件：
- 两个任务连续失败，或同一测试失败两次。
- 发现需要改 catalog page id / 删除模块 / 重置工作区。
- 真实设备不可用，无法完成功能验收：标记“阻塞：需要真实设备”，不要用假数据冒充通过。
- 发布或打包失败，且重试一次仍失败：保留本地交付，停止等待指示。

最终回复只写实际进度：已完成、未完成、阻塞、总进度、下一步；不按人类工期估算。
```

---

## 使用建议

- 一次只让它跑 1–2 个任务，做完看 `worklog.md` 和截图，再继续。
- 不要在未跑 `pytest` 前让它进入下一页；P2-01 的发送台会牵动 6 个页面。
- P2-05 的 Modbus TCP 既有文字高度告警要在该任务里修掉，不要留到最后。
- P4-02 的 30 分钟长跑需要真实串口/回放源；没有设备时只做合成注入并标“部分验收”。
