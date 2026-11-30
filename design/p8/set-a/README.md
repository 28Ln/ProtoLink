# Set A · 15 页 1:1 结构原型

打开 `index.html` 即进入可交互原型。左侧 15 个模块可切换，顶部可切主题与 1440/1280，链路条可切 5 种状态，弹框/下拉/设置均可实际操作。

## 这版做了什么

- 15 个 GUI 页面逐页成稿，不再是 A/B/C/D 四张母版样例。
- 每页包含：壳层、页头、页内 Tab、链路条、主内容、右栏、底部证据条、Dock。
- 5 种状态：正常、空态、等待、异常、故障。
- 浮层：会话配置、设置（提案）、命令面板、预设下拉、帮助抽屉。
- 双主题：暗色 / 亮色；双尺寸：1440×900 / 1280×800。
- 1280 下按页隐藏非关键列（如原始字节、CRC、证据号），保留摘要列，不横向溢出。

## 15 页清单

| 页面 | key | 族 | 主内容 |
|---|---|---|---|
| 工作台总览 | dashboard | A | 指标、最近会话、模块健康、吞吐、待处理 |
| 串口工作台 | serial_studio | S | 收发记录、发送台、发送历史 |
| TCP 客户端 | tcp_client | B | 收发记录、发送台、发送历史 |
| TCP 服务端 | tcp_server | B | 会话/广播记录、发送台、发送历史 |
| UDP 工作台 | udp_lab | B | 数据报流、发送台、发送历史 |
| MQTT 客户端 | mqtt_client | B | 消息流、发布台、发送历史 |
| MQTT 服务端 | mqtt_server | B | 客户端/消息流、发布台、发送历史 |
| Modbus RTU 调试台 | modbus_rtu_lab | C | 请求组装、响应寄存器、发送台 |
| Modbus TCP 调试台 | modbus_tcp_lab | C | 请求组装、响应寄存器、发送台 |
| 寄存器监视 | register_monitor | C | 点位表、刷新历史、右栏统计 |
| 自动化规则 | automation_rules | D | 规则表、运行日志、运行期保护 |
| 脚本控制台 | script_console | D | 编辑器、输出、受限运行时 |
| 报文分析台 | packet_inspector | D | 报文流、十六进制、解析树 |
| 数据工具 | data_tools | D | 工具卡、输入/结果、最近计算 |
| 网络诊断 | network_tools | D | 诊断表、原始输出、风险边界 |

## 尺寸与壳层

- 画布：1440×900、1280×800；生产最小窗口 1180×760 未单独出图。
- 侧栏 200px（1280 为 182px）；右栏 300px（1280 为 278px）；顶栏 38px；Dock 32px。
- 主区在 1440 约 880px、1280 约 720px；页面无横向滚动。
- 竖屏不适用：这是桌面串口/网络调试工具，最小宽度 1180。

## 目录

- `index.html`：Set A 主原型（15 页）。
- `set-b.html` / `set-c.html` / `set-d.html`：三套换肤的 15 页原型，由 `build_visual_sets.py` 从 Set A 生成。
- `shots/`：60 张 Set A 截图（15 页 × 暗/亮 × 1440/1280）+ 3 张视觉套截图 + `manifest.json`。
- `render_shots.py`：headless Chrome 批量截图，可复现。
- `build_visual_sets.py`：生成 B/C/D 三套视觉稿。
- `audit_layout.py`：60 组横向溢出断言，结果 `shots/layout-audit.json`（当前 **60/60 PASS**）。
- `contact-sheet.html`：15 页 1440 暗色总览。

## 边界（不要当成已完成）

- 这是**结构/状态 1:1**，不是像素 1:1。像素级对齐仍需从真实 Qt 控件树 dump 几何，再按 `design/p8/ALIGNMENT-PROTOCOL.md` 的四道门验收。
- 设置弹框是**产品提案**：`core/settings.py` 目前只有 `active_workspace` 与 `recent_workspaces`，没有 `SettingsDialog`。
- 50,000 行满表、1920×1080、竖屏、真实 1,000 帧/秒压力画面尚未出稿。
- B/C/D 只换视觉皮肤，页面结构与 Set A 相同；用于选方向，不是三套独立信息架构。
