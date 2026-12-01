# ProtoLink 模块台账与证据索引 · Ledger

> **单一模块台账入口。** 16 模块清单、八维评分归口、全链路台账、技术债摘要、证据索引都在本文件。
> 数字口径引用 `docs/STATUS.md`；详细评分见 `audit/SCORECARD.md`；技术债全文见 `docs/BLUEPRINT.md` §5。
> 最后更新：2026-12-01

## 1. 16 个功能模块（源自 `src/protolink/catalog.py`）

| # | key | 名称 | 领域 | 里程碑 | 页面组件 | 应用服务 |
|---|-----|------|------|--------|----------|----------|
| 1 | dashboard | 工作台总览 | 基础底座 | M0 | `main_window.py`（内组装） | `runtime.py` / `bootstrap.py` |
| 2 | serial_studio | 串口工作台 | 传输链路 | M1 | `serial_panel.py` | `serial_service.py` |
| 3 | modbus_rtu_lab | Modbus RTU 调试台 | 协议调试 | M2 | `modbus_rtu_panel.py` | `serial_service.py` + `modbus_rtu_parser.py` |
| 4 | modbus_tcp_lab | Modbus TCP 调试台 | 协议调试 | M2 | `modbus_tcp_panel.py` | `tcp_client_service.py` + `modbus_tcp_parser.py` |
| 5 | mqtt_client | MQTT 客户端 | 传输链路 | M1 | `mqtt_client_panel.py` | `mqtt_client_service.py` |
| 6 | mqtt_server | MQTT 服务端 | 传输链路 | M1 | `mqtt_server_panel.py` | `mqtt_server_service.py` |
| 7 | tcp_client | TCP 客户端 | 传输链路 | M1 | `tcp_client_panel.py` | `tcp_client_service.py` |
| 8 | tcp_server | TCP 服务端 | 传输链路 | M1 | `tcp_server_panel.py` | `tcp_server_service.py` |
| 9 | udp_lab | UDP 工作台 | 传输链路 | M1 | `udp_panel.py` | `udp_service.py` |
| 10 | packet_inspector | 报文分析台 | 共享能力 | M2 | `packet_inspector_panel.py` | `packet_inspector.py` |
| 11 | register_monitor | 寄存器监视 | 共享能力 | M2 | `register_monitor_panel.py` | `register_monitor_service.py` |
| 12 | automation_rules | 自动化规则 | 自动化 | M3 | `automation_rules_panel.py` | `rule_engine_service.py` / `auto_response_runtime_service.py` |
| 13 | script_console | 脚本控制台 | 自动化 | M3 | `script_console_panel.py` | `script_console_service.py` / `script_host_service.py` |
| 14 | event_waveform | 事件波形 | 共享能力 | M2 | `event_waveform_panel.py` / `wave_canvas.py` | `core/event_waveform.py` |
| 15 | data_tools | 数据工具 | 共享能力 | M2 | `data_tools_panel.py` | `data_tools_service.py` |
| 16 | network_tools | 网络诊断 | 运维诊断 | M4 | `network_tools_panel.py` | `network_tools_service.py` |

> 全部 16 页已注册为独立页面；`packet_inspector` 由 `PacketInspectorPanel` 承载，`event_waveform` 由 `EventWaveformPanel` 承载，均不再回落 dashboard。

## 2. 八维评分总览

八维：功能完整 · 可用性与交互 · 稳定性与异常 · 性能与规模 · 设计还原 · 测试充分性 · 文档与可维护 · 交付与安装。
评分细则、每分证据、gap 指向见 `audit/SCORECARD.md` 与 `audit/scorecard.csv`。

| 阶段 | 状态 |
|---|---|
| 阶段一（封板） | 模块结构与测试/证据索引在此登记 |
| 阶段二（审计） | 每模块八维评分回填到 `audit/SCORECARD.md` |

## 3. 技术债（摘要，全文见 BLUEPRINT §5）

- 大文件集中：`core/packaging.py`(2659) / `ui/theme_qt.py`(1828) / `app.py`(1736) / `ui/main_window.py`(1499) / `ui/serial_panel.py`(1333)。
- 结论：本轮不改（超出 UI 布局/子菜单范围或改动风险高），记下轮。
- 本轮审计重点：service 层异常吞噬、资源泄漏、线程安全（阶段二取证覆盖）。

## 4. 证据索引（Evidence Index）

### 4.1 测试证据

| 证据 | 路径 | 说明 |
|---|---|---|
| 全量回归 | `tests/`（88 个测试文件） | **542 passed, 1 skipped, 0 failed**（当前基线；以 `docs/STATUS.md` 为准） |
| UI 页面单测 | `tests/test_ui_*.py` | 16 页 + 原语 + 状态 + 页内 Tab/导入导出 |
| 工作流验收 | `tests/test_modbus_*_workflow_acceptance.py` | RTU/TCP 端到端 |
| 传输回环 | `tests/test_*_transport.py`、`test_*_service.py` | serial/tcp/udp/mqtt |

### 4.2 生产截图证据（Qt 离屏真实渲染，非 Chrome 设计稿）

| 集合 | 路径 | 数量 |
|---|---|---|
| 串口 v9 生产截图 | `design/a-ultimate-v9/production-shots/` | 10（1440/1280 暗亮、配置、序列、文件、暂停、压力） |
| 串口 v9 五态 | `design/a-ultimate-v9/p7-production-shots/states/` | 8（空/等待/处理/故障 × 暗亮） |
| P7 14 页生产截图 | `design/a-ultimate-v9/p7-production-shots/` | 42（14 页 × 1440 暗/亮 + 1280 暗） |
| 串口 v9 设计截图 | `design/a-ultimate-v9/shots/` | 11 |
| P7 基线截图 | `design/a-ultimate-v9/p7-baseline/` | 42 |
| P7 母版截图 | `design/a-ultimate-v9/p7-pages/shots/` | 12（设计稿，非生产） |

### 4.3 文档证据

| 入口 | 路径 |
|---|---|
| 状态 | `docs/STATUS.md` |
| 蓝图 | `docs/BLUEPRINT.md` |
| 台账 | `docs/seal/LEDGER.md`（本文件） |
| 目标/WBS | `docs/seal/GOAL.md` |
| 清理台账 | `docs/seal/cleanup-ledger.md` |
| 模拟台账 | `docs/simulation-ledger.md` |

### 4.4 阶段二证据（已生成）

| 证据 | 路径 |
|---|---|
| 交叉矩阵 | `audit/CROSS-TEST-MATRIX.md` |
| 取证清单 | `audit/forensic/manifest.json` + `EVIDENCE.md` |
| 取证校验脚本 | `scripts/audit_forensic.py` |
| 评分卡 | `audit/SCORECARD.md` + `audit/scorecard.csv` |
| RSI 轮次 | `audit/rsi/round-*.md` |
| 审计报告 | `audit/AUDIT-REPORT.md` |
| 演示 | `docs/DEMO-SCRIPT.md` + `audit/demo/` |

### 4.5 P8 原型证据

| 证据 | 路径 | 数量/说明 |
|---|---|---|
| Set A 主原型 | `design/p8/set-a/index.html` | 16 页（含事件波形提案）、6 状态、完整弹框/抽屉/侧边栏、双主题、四尺寸 |
| Set A 规范 | `design/p8/SET-A-SPEC.md` | token、布局、状态、页面/Tab、事件波形、浮层、验收清单 |
| Set A 说明 | `design/p8/set-a/README.md` | 页面清单、尺寸、审计、边界 |
| Set A 截图 | `design/p8/set-a/shots/` | 148 个 PNG：128（16 页 × 暗/亮 × 1440/1280/1920/1180）+ 16 组件/边界 + 3 套视觉 + 1 总览 |
| 截图清单 | `design/p8/set-a/shots/manifest.json` | 由 `build_manifest.py` 从实际 PNG 重建，含 kind/页 key/尺寸/主题 |
| 截图复现 | `design/p8/set-a/render_shots.py`、`render_components.py` | headless Chrome，可重跑 |
| 布局审计 | `design/p8/set-a/audit_layout.py` → `shots/layout-audit.json` | 236/236 PASS（layout 96、states 80、tabs 48、components 12） |
| 交互自测 | `design/p8/set-a/audit_interactions.py` → `shots/interaction-audit.json` | 119/119 PASS |
| 视觉 B/C/D | `design/p8/set-a/set-b.html`、`set-c.html`、`set-d.html` | 16 页换肤；生成脚本 `build_visual_sets.py` |
| 四套总览 | `design/p8/index.html` | Set A + B/C/D 入口与缩略图 |
| 16 页总览 | `design/p8/set-a/contact-sheet.html` | 1440 暗色逐页 |
| 生产事件波形 | `src/protolink/core/event_waveform.py`、`src/protolink/ui/event_waveform_panel.py`、`src/protolink/ui/wave_canvas.py` | 数据层 + Qt 面板；6 状态、3 Tab、真实 capture/replay/example 标识 |
| 波形生产验证 | `design/p8/verify/audit_waveform.py` → `design/p8/verify/waveform/` | 36 组 PNG+JSON（6 状态×2 主题×3 尺寸），summary PASS |
| 16 页生产契约 | `design/p8/contracts/*.yaml`、`index.json`、`build_contracts.py` | 16 份页面契约 + 模板 + 生成器；每页 3 Tab（合计 48）；页级状态 **96/96（100%）**，`PageStateOverlay` 已登记 |
| 96 页级状态矩阵 | `design/p8/verify/audit_states.py` → `design/p8/verify/states/` | 16 页 × 6 状态 = 96 张 PNG+JSON，0 失败；真实状态面可见性已断言 |
| 壳层几何门 | `design/p8/verify/audit_geometry.py` → `design/p8/verify/geometry/` | 96/96 PASS；1440 `[192,38,300,32,(906,300)]`，1280 `[192,38,278,32,(768,278)]`，1180 `[192,38,278,32,(668,278)]` |
| 正常态像素基线 | `design/p8/verify/audit_pixel_diff.py` → `design/p8/verify/pixel/summary.json` | 96/96 对；0 通过；mean SSIM 0.19502、MAE 13.065 |
| 同状态像素基线 | `design/p8/verify/audit_pixel_states.py` → `design/p8/verify/pixel/state_summary.json` | 96/96 对；0 通过；mean SSIM 0.22989、MAE 11.418；原型同状态截图 96/96 |
| 16 页生产矩阵 | `design/p8/verify/audit_pages.py` → `design/p8/verify/pages/` | 96 组 PNG+JSON（16 页×2 主题×3 尺寸）；0 失败、0 页面级横向溢出 |
| Claude Code 任务书 | `design/p8/CLAUDE-CODE-PROMPT.md` | 16 页、事件波形数据层、1:1 门槛、测试/对抗审计 |
| 覆盖对齐 | `design/p8/PROTOTYPE-COVERAGE-SPEC.md`、`ALIGNMENT-PROTOCOL.md`、`contracts/_TEMPLATE.yaml` | 16×20 分母、四道门；当前 L3/L4 与像素门未完成 |

## 5. 全链路台账（产品闭环口径）

> 不是“页面清单”，而是“一次现场通信从进入产品到交付证据”的链路。总判断：前 3 段主路径已通，第 4–7 段是产品化主缺口。

| # | 链路阶段 | 当前状态 | 已有证据 | 主要缺口 |
|---|---|---|---|---|
| 1 | 进入/工作区 | 已通 | workspace / recent / command palette；主窗口 16 页可进入 | 设置/profile 仅有 `active_workspace` / `recent_workspaces`，原型设置弹框未产品化 |
| 2 | 建立链路 | 已通 | serial、TCP client/server、UDP、MQTT client/server、Modbus RTU/TCP 真跑链路 | 真机硬件、弱网/长稳未验 |
| 3 | 收发与协议 | 已通 | TxConsole、帧构造、Modbus 解析、寄存器读写、请求/响应配对 | 个别页面的页级 loading/error 状态未统一 |
| 4 | 观测与取证 | 部分 | packet inspector、event waveform、证据条、96 组生产矩阵 | 统一 session/evidence 模型；capture 生命周期/索引；更早 5,000 条依赖落盘（P4-03 挂起） |
| 5 | 分析与定位 | 部分 | 波形/事件表、过滤、寄存器监视、报文分析 | 阈值线无 per-point 字段；capture 只消费 PacketInspectorState；100k 压测未做 |
| 6 | 自动化与复现 | 部分 | 规则、脚本控制台、定时/序列、自动响应 | 自动化动作未进入统一证据链；确定性回放未闭环 |
| 7 | 交付与治理 | 部分 | 导出、打包、MSI scaffold、签名校验 CLI、取证哈希 | 正式签名/时间戳发布 lane 需企业证书；设置界面/交付治理未完成 |

### 5.1 三条闭环判断

| 闭环 | 状态 | 判断 |
|---|---|---|
| 连接闭环 | 主路径已通 | 建立/保持/断开/重连可用；真机与弱网长稳未验 |
| 证据闭环 | 部分 | 有证据条、截图、导出；缺统一 session/evidence 模型、capture 生命周期、确定性回放 |
| 自动化闭环 | 部分 | 规则/脚本可执行；动作证据、重跑与审计未闭环 |

### 5.2 真值边界

- 原型完整度 **100% / 10.0**：148 截图、236 布局、119 交互、16 页、6 状态、完整浮层/动画/异常，作为设计交付物成立。
- 全链路功能 **91% / 9.1**：14/14 真跑链路 PASS；页级状态 96/96；真机/规模未验，证据闭环/设置治理仍是主缺口。
- 1:1 生产还原 **61% / 6.1**：结构 1:1、96/96 状态、96/96 几何门成立；逐页像素门 **0/16 通过**，不得写成像素 1:1。
