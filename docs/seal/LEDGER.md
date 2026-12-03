# ProtoLink 模块台账与证据索引 · Ledger

> **单一模块台账入口。** 16 模块清单、全链路台账、技术债摘要、证据索引都在本文件。
> 数字口径引用 `docs/STATUS.md`；历史八维评分卡与阶段二审计已归档，不再作为当前评分入口。技术债全文见 `docs/BLUEPRINT.md` §5。
> 最后更新：2026-12-03（文档收敛：模块进度并入本文件）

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

### 1.1 模块进度（结构/状态与像素分开列）

> 结构/状态指：每页有独立页面、3 个 Tab、6 状态端点、状态矩阵与几何门。它**不是** 20 项严格覆盖，**不是**像素还原，也**不是**功能完整度。

| 模块 | 结构/状态 | 像素通过 | 主要功能缺口 |
|---|---|---|---|
| dashboard 工作台总览 | 6/6 状态 | 0/6 | 生产空数据与原型演示数据不同源 |
| serial_studio 串口工作台 | 6/6 状态 | 0/6 | 真机/弱网未验；页头仍靠全局 Hero |
| modbus_rtu_lab | 6/6 状态 | 0/6 | 只开 0x03/0x04；真实从站未验 |
| modbus_tcp_lab | 6/6 状态 | 0/6 | 只开 0x03/0x04；真实 PLC 未验 |
| mqtt_client | 6/6 状态 | 0/6 | 缺 TLS、认证、Will、Retain、Clean Session、MQTT5 |
| mqtt_server | 6/6 状态 | 0/6 | 同上；broker 规模与长稳未验 |
| tcp_client | 6/6 状态 | 0/6 | HTTP/HTTPS 与 WebSocket Client 未实现 |
| tcp_server | 6/6 状态 | 0/6 | 真机/弱网/5 万条未验 |
| udp_lab | 6/6 状态 | 0/6 | 弱网与超大报文未验 |
| packet_inspector | 6/6 状态 | 0/6 | 抓包生命周期与证据索引未闭环 |
| register_monitor | 6/6 状态 | 0/6 | 真实设备寄存器映射未验 |
| automation_rules | 6/6 状态 | 0/6 | 动作未进入统一证据链 |
| script_console | 6/6 状态 | 0/6 | 确定性回放与审计未闭环 |
| event_waveform | 6/6 状态 | 0/6 | 阈值线逐点字段、抓包索引、10 万级未做 |
| data_tools | 6/6 状态 | 0/6 | 与发送台联动仍靠手工回填 |
| network_tools | 6/6 状态 | 0/6 | 拒绝/超时为构造目标，非真实网络故障 |

> 逐页像素 0/16，因此没有“某页已 1:1”这种说法；阈值、均值与差异对以 `docs/STATUS.md` §2.2 为准。

## 2. 评分与台账边界

历史八维评分卡、阶段二审计、交叉矩阵已归档到 `dist/archive/convergence-2026-12-02/docs/audit/`；本文件不再维护第二套评分总分。

| 项 | 当前入口 |
|---|---|
| 状态与分项进度 | `docs/STATUS.md` §2 |
| 模块进度（结构/状态 vs 像素） | 本文件 §1.1 |
| 模块/页面/组件/素材身份 | `registry/*.json`、`manifests/*.json` |
| 历史评分快照 | `dist/archive/convergence-2026-12-02/docs/audit/seal/SCORECARD.md`（只读） |

## 3. 技术债（摘要，全文见 BLUEPRINT §5）

- 大文件集中：`core/packaging.py`(2437) / `ui/theme_qt.py`(1860) / `app.py`(1621) / `ui/main_window.py`(1675) / `ui/serial_panel.py`(1224)。
- 结论：本轮不改（超出 UI 布局/子菜单范围或改动风险高），记下轮。
- 本轮审计重点：service 层异常吞噬、资源泄漏、线程安全（阶段二取证覆盖）。

## 4. 证据索引（Evidence Index）

### 4.1 测试证据

| 证据 | 路径 | 说明 |
|---|---|---|
| 全量回归 | `tests/` | 全绿基线以 `docs/STATUS.md` §1 为准（本文件不复述数字） |
| UI 页面单测 | `tests/test_ui_*.py` | 16 页 + 原语 + 状态 + 页内 Tab/导入导出 |
| 工作流验收 | `tests/test_modbus_*_workflow_acceptance.py` | RTU/TCP 端到端 |
| 传输回环 | `tests/test_*_transport.py`、`test_*_service.py` | serial/tcp/udp/mqtt |

### 4.2 生产截图证据（Qt 离屏真实渲染，非 Chrome 设计稿）

| 集合 | 路径 | 数量 |
|---|---|---|
| 历史串口 v9 生产截图 | `dist/archive/pre-hygiene-2026-12-02/design__a-ultimate-v9/production-shots/` | 10（已归档） |
| 历史串口 v9 五态 | `dist/archive/pre-hygiene-2026-12-02/design__a-ultimate-v9/p7-production-shots/states/` | 8（已归档） |
| 历史 P7 14 页生产截图 | `dist/archive/pre-hygiene-2026-12-02/design__a-ultimate-v9/p7-production-shots/` | 42（已归档） |
| 当前 16 页生产矩阵 | `dist/verify/pages/` | 96 组 PNG+JSON（16 页×2 主题×3 尺寸） |
| 当前 96 状态矩阵 | `dist/verify/states/` | 96 张 PNG+JSON（16 页×6 状态） |
| 当前波形矩阵 | `dist/verify/waveform/` | 36 张（6 状态×2 主题×3 尺寸） |

### 4.3 文档证据

| 入口 | 路径 |
|---|---|
| 状态 | `docs/STATUS.md` |
| 蓝图 | `docs/BLUEPRINT.md` |
| 台账 | `docs/seal/LEDGER.md`（本文件） |
| 任务与计划 | `registry/task-registry.json`、`governance/00-START-HERE.md` §3 |
| 清理与归档 | `governance/00-START-HERE.md` §6、`dist/archive/` |
| 模拟台账 | `docs/simulation-ledger.md` |

### 4.4 历史阶段证据（只读归档）

| 证据 | 位置 |
|---|---|
| 阶段二审计/评分卡/交叉矩阵 | `dist/archive/convergence-2026-12-02/docs/audit/seal/` |
| GUI 审计 | `dist/archive/convergence-2026-12-02/docs/audit/GUI-AUDIT.md` |
| 封板目标、续跑、决策、阶段报告 | `dist/archive/convergence-2026-12-02/docs/seal/` |
| 旧清理台账 | `dist/archive/convergence-2026-12-02/docs/seal/cleanup-ledger.md` |

> 这些文件只用于追溯，不作为当前状态、评分或任务入口；当前只认 `docs/STATUS.md` 与 `docs/VALIDATION.md`。

### 4.5 P8 原型证据

| 证据 | 路径 | 数量/说明 |
|---|---|---|
| Set A 主原型 | `design/p8/set-a/index.html` | 16 页（含事件波形）、6 状态、完整弹框/抽屉/侧边栏、双主题、四尺寸 |
| Set A 规范 | `design/p8/SET-A-SPEC.md` | token、布局、状态、页面/Tab、事件波形、浮层、验收清单 |
| Set A 说明 | `design/p8/set-a/README.md` | 页面清单、尺寸、审计、边界 |
| Set A 截图 | `design/p8/set-a/shots/` | 145 个 PNG：128（16 页 × 暗/亮 × 1440/1280/1920/1180）+ 16 组件/边界 + 1 总览 |
| 截图清单 | `design/p8/set-a/shots/manifest.json` | 由实际 PNG 重建，含 kind/页 key/尺寸/主题；count=145 |
| 截图复现 | `design/p8/set-a/render_shots.py`、`render_components.py` | headless Chrome，可重跑 |
| 布局审计 | `design/p8/set-a/shots/layout-audit.json` | 236/236 PASS（layout 96、states 80、tabs 48、components 12） |
| 交互自测 | `design/p8/set-a/shots/interaction-audit.json` | 119/119 PASS |
| 生产事件波形 | `src/protolink/core/event_waveform.py`、`src/protolink/ui/event_waveform_panel.py`、`src/protolink/ui/wave_canvas.py` | 数据层 + Qt 面板；6 状态、3 Tab、真实 capture/replay/example 标识 |
| 波形生产验证 | `design/p8/verify/audit_waveform.py` → `dist/verify/waveform/` | 36 组 PNG+JSON（6 状态×2 主题×3 尺寸），summary PASS；构造 fixture，验证布局/状态，不是真机波形 |
| 16 页生产契约 | `design/p8/contracts/*.yaml`、`index.json`、`build_contracts.py` | 16 份页面契约；每页 3 Tab（合计 48）；页级状态 **96/96（100%）** |
| 96 页级状态矩阵 | `design/p8/verify/audit_states.py` → `dist/verify/states/` | 16 页 × 6 状态 = 96 张 PNG+JSON，0 失败 |
| 壳层几何门 | `design/p8/verify/audit_geometry.py` → `dist/verify/geometry/` | 96/96 PASS；1440 `[200,38,300,32,(898,300)]`，1280 `[182,38,278,32,(778,278)]`，1180 `[176,38,238,32,(724,238)]` |
| 正常态像素基线 | `design/p8/verify/audit_pixel_diff.py` → `dist/verify/pixel/summary.json` | 96/96 对；0 通过；mean SSIM **0.21158**、MAE **11.933** |
| 同状态像素基线 | `design/p8/verify/audit_pixel_states.py` → `dist/verify/pixel/state_summary.json` | 96/96 对；0 通过；mean SSIM **0.23853**、MAE **10.884**；原型同状态截图 96/96 |
| 16 页生产矩阵 | `design/p8/verify/audit_pages.py` → `dist/verify/pages/` | 96 组 PNG+JSON（16 页×2 主题×3 尺寸）；0 失败、0 页面级横向溢出 |
| 生产主题生成器 | `src/protolink/ui/theme_qt.py` → `src/protolink/resources/theme_{dark,light}.qss` | 两套 QSS 由 `tokens.json` 的 36 个 Palette 字段生成；72/72 检查一致，单源已建立 |
| 覆盖对齐 | `design/p8/ALIGNMENT-PROTOCOL.md`、`design/p8/prototype-coverage.json` | 16×20 分母；产品页 60/300，`event_waveform` 7/20；L3/L4 与像素门未完成 |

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

- 原型结构交付 **100% / 10.0**：145 截图、236 布局、119 交互、16 页、6 状态、完整浮层/动画/异常，作为设计交付物成立；严格 20 项覆盖只有 **60/300（20%）**。
- 全链路功能 **91% / 9.1**：14/14 本机回环链路 PASS（非真机）；页级状态 96/96；真机/规模未验，证据闭环/设置治理仍是主缺口。
- 1:1 生产还原 **25% / 2.5**：W0/W1/W3 门禁通过；结构交付、96/96 状态、96/96 几何门成立；W2/W4/W5/W6/W7 未完成，逐页像素门 **0/16 通过**，不得写成像素 1:1。
- 治理基线：**43 PASS / 0 WARN / 0 FAIL**；P2b–P4 的结构性治理项已落地，统一演示数据、像素门、正式签名与真机证据仍未完成。
