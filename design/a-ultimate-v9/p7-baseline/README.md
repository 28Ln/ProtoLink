# P7-01 · 14 页现状与截图基线

更新：2026-11-29
状态：**已完成**
范围：14 个非串口 catalog 页面；串口工作台不重复采集，使用 `design/a-ultimate-v9/production-shots/` 作为 v9 基线。

## 1. 产物

- `shots/`：42 张当前生产界面的离屏截图
  - 每页 3 张：1440×900 暗、1440×900 亮、1280×800 暗
  - 文件名：`<page-key>-<theme>-<width>x<height>.png`
- `manifest.json`：42 条记录，含 page、name、theme、size、state、evidence、notes。
- `scripts/capture_p7_pages.py`：重新生成基线的脚本（只读，不修改 src/）。

## 2. 入口与当前实现

| 页面 | Key | 当前 panel / 实现 | 当前形态 | 目标母版 |
|---|---|---|---|---|
| 工作台总览 | dashboard | `ProtoLinkMainWindow._build_dashboard_panel()` | 模块说明卡 + 目录 + 验收清单 | A |
| TCP 客户端 | tcp_client | `tcp_client_panel.py · TcpClientPanel` | 连接表单 + 3 Tab + 文本日志 | B |
| TCP 服务端 | tcp_server | `tcp_server_panel.py · TcpServerPanel` | 监听表单 + 3 Tab + 会话文本 | B |
| UDP 工作台 | udp_lab | `udp_panel.py · UdpPanel` | 绑定/发送/接收 Tab + 文本 | B |
| MQTT 客户端 | mqtt_client | `mqtt_client_panel.py · MqttClientPanel` | 连接/订阅/发布 Tab + 文本 | B |
| MQTT 服务端 | mqtt_server | `mqtt_server_panel.py · MqttServerPanel` | 服务/认证/消息 Tab + 文本 | B |
| Modbus RTU 调试台 | modbus_rtu_lab | `modbus_rtu_panel.py · ModbusRtuLabPanel` | 请求表单 + Tab + 文本预览 | C |
| Modbus TCP 调试台 | modbus_tcp_lab | `modbus_tcp_panel.py · ModbusTcpLabPanel` | 请求表单 + Tab + 文本预览 | C |
| 寄存器监视 | register_monitor | `register_monitor_panel.py · RegisterMonitorPanel` | Tab + 旧表格/文本 | C |
| 自动化规则 | automation_rules | `automation_rules_panel.py · AutomationRulesPanel` | Tab + 规则表单 + 动作区 | D |
| 脚本控制台 | script_console | `script_console_panel.py · ScriptConsolePanel` | 代码输入 + 输出文本 | D |
| 报文分析台 | packet_inspector | **无独立 panel**，回落 `dashboard_panel`；`PacketConsoleWidget` 在底部 Dock | 选中时显示工作台总览，底部 Dock 显示报文台 | D（需新增独立页） |
| 数据工具 | data_tools | `data_tools_panel.py · DataToolsPanel` | 输入/输出两个文本框 | D |
| 网络诊断 | network_tools | `network_tools_panel.py · NetworkToolsPanel` | 本地/解析结果文本框 | D |

> `packet_inspector` 不是“旧页面换皮”，是结构性缺口。P7-15 必须先新增 `PacketInspectorPanel` 并注册页面，之后才能按 D 母版验收。

## 3. 基线结论

- 全产品页面深度覆盖：**1/15 ≈ 6.7%**；只有串口工作台按 v9 完成页面级改造。
- 其余 13 个有独立 panel 的页面，仍是 `QTabWidget + 表单 + QTextEdit` 的旧结构；共享了 v9 主题、导航壳层和部分全局组件，但没有共享页面工作台语法。
- `dashboard` 首屏仍偏“使用说明”，没有把最近会话、模块健康、快捷动作做成首屏工作面。
- 所有 14 页在 1440 下可见；1280 下存在局部拥挤，但基线阶段不改。
- 截图是 **当前生产界面的离屏渲染**，不是 v7/v8 设计稿；不能拿旧设计稿冒充基线。

## 4. 重新生成

```powershell
Set-Location C:\Users\Administrator\Desktop\ProtoLink
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv\Scripts\python.exe scripts\capture_p7_pages.py
```

脚本会使用临时工作区，不写入用户工作区，不打开串口，不修改生产代码。若窗口系统不可用，仍可用 `QT_QPA_PLATFORM=offscreen` 生成离屏基线；manifest 的 `notes` 会说明渲染方式。

## 5. 回滚

P7-01 是只读任务：

- 删除 `design/a-ultimate-v9/p7-baseline/` 即可回滚基线文件；
- 删除 `scripts/capture_p7_pages.py` 即可回滚采集脚本；
- `src/`、`tests/`、`pyproject.toml` 未被修改。

## 6. 下一步

- P7-02：四套页面母版与页面语法（`p7-pages/P7-页面母版.html`、`P7-PAGE-GRAMMAR.md`）。
- P7-03：把母版落成共享 Qt 原语与 QSS。
- P7-04..P7-17：按 A/B/C/D 逐页迁移，每页独立截图和测试。
