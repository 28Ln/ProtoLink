# Set A · 16 页 1:1 结构原型（v2）

打开 `index.html` 即进入可交互原型。左侧 16 个模块可切换；顶部可切主题与 1440/1280/1920/1180；链路条可切 6 种状态；弹框、扩展抽屉、侧边栏折叠、事件波形均可实际操作。

## 这版做了什么

- 16 个 GUI 页面逐页成稿，含新增提案页 `event_waveform`（事件波形）。
- 每页包含：壳层、页头、3 个真实 Tab、链路条、主内容、右栏、底部证据条、Dock。
- 6 种状态：正常、空态、加载、等待、异常、故障；状态同时贯穿主区、右栏、Dock。
- 浮层：会话配置、导出、确认、会话详情、扩展管理、安装扩展、快捷键/帮助、设置（提案）、命令面板、预设下拉。
- 侧边栏：分组、折叠为 56px、工作区菜单、扩展区、版本信息。
- 按钮：primary / secondary / ghost / danger / icon / sm；hover、active、focus-visible、disabled、loading。
- 动画：弹框入场、抽屉滑入、Toast 入场/离场、Tab 下划线、行 flash、波形游标；支持 `prefers-reduced-motion`。
- 双主题：暗色 / 亮色；四尺寸：1440×900 / 1280×800 / 1920×1080 / 1180×760。
- 1280 下按页隐藏非关键列；1180 波形事件表隐藏“会话”列，保留毫秒时间。
- `?rows=50000` 启用虚拟滚动：普通表格页与报文分析台都只渲染 70 行，显示“50,000 条 · 虚拟滚动”。

## 16 页清单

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
| 事件波形（提案） | event_waveform | W | 事件轨、信号波形、事件表、游标/缩放 |
| 数据工具 | data_tools | D | 工具卡、输入/结果、最近计算 |
| 网络诊断 | network_tools | D | 诊断表、原始输出、风险边界 |

## 尺寸与壳层

- 画布：1440×900、1280×800、1920×1080、1180×760；生产默认 1480×920，最小 1180×760。
- 侧栏 200px（1280 为 182px，1180 为 176px，1920 为 220px）；折叠后 56px。
- 右栏 300px（1280 为 278px，1180 为 246px，1920 为 360px）；顶栏 38px；Dock 32px。
- 页面无横向滚动；1180 右栏隐藏次要卡片，但主操作与事件波形图例保留。

## 目录

- `index.html`：Set A 主原型（16 页）。
- `set-b.html` / `set-c.html` / `set-d.html`：三套换肤的 16 页原型，由 `build_visual_sets.py` 从 Set A 生成。
- `shots/`：128 张页面截图（16 页 × 暗/亮 × 4 尺寸）+ 组件/边界截图 + 3 张视觉套截图 + `manifest.json`。
- `render_shots.py`：headless Chrome 批量页面截图，可复现。
- `render_components.py`：信号波形、空/异常/故障、50k、配置/导出弹框、扩展抽屉、折叠侧栏、命令面板、1920/1180 截图。
- `audit_layout.py`：236 项布局/状态/Tab/组件断言，结果 `shots/layout-audit.json`（当前 **236/236 PASS**）。
- `audit_interactions.py`：119 项页内交互自测，结果 `shots/interaction-audit.json`（当前 **119/119 PASS**）。
- `build_manifest.py`：从实际 PNG 重建 `manifest.json`。
- `contact-sheet.html`：16 页总览。

## 边界（不要当成已完成）

- 这是**结构/状态 1:1**，不是像素 1:1。像素级对齐仍需从真实 Qt 控件树 dump 几何，再按 `design/p8/ALIGNMENT-PROTOCOL.md` 的四道门验收。
- 设置弹框是**产品提案**：`core/settings.py` 目前只有 `active_workspace` 与 `recent_workspaces`，没有 `SettingsDialog`。
- 事件波形数据是**示例采集**，仅用于原型交互；生产必须接真实 capture / event bus，并保留“示例/回放/真实”标识。
- 50k 行是 DOM 虚拟滚动原型，不是真实后端分页；生产需接真实索引与取消机制。
- B/C/D 只换视觉皮肤，页面结构与 Set A 相同；用于选方向，不是三套独立信息架构。
- 生产 Qt 实现尚未开始；任务书见 `design/p8/CLAUDE-CODE-PROMPT.md`。
