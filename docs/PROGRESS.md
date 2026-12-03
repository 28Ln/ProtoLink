# ProtoLink 进度与模块百分比

> 只列可复算的数字。**不把功能通过率、结构覆盖、像素 1:1 合成一个分数**——那正是上一轮口径冲突的根源。
> 最后更新：2026-12-03（P2b–P4：令牌单源、素材健康、自动化/UI/发布登记、恢复演练）
> 真值入口：`docs/STATUS.md`、`dist/verify/set-a-gates.json`、`dist/verify/pixel/summary.json`

## 1. 方向百分比（分子/分母可直接复核）

| 方向 | 百分比 | 分子/分母 | 证据 |
|---|---:|---|---|
| 原型结构交付 | **100%** | 16/16 页 | `design/p8/set-a/index.html` |
| 原型 20 项严格覆盖 | **20%** | 60/300（15 个产品页） | `dist/governance/prototype-coverage.json` |
| `event_waveform` 严格覆盖（独立分母） | **35%** | 7/20 | 同上 |
| 原型截图 | **100%** | 145/145 张 | `design/p8/set-a/shots/manifest.json` |
| 原型布局断言 | **100%** | 236/236 | `shots/layout-audit.json` |
| 原型交互断言 | **100%** | 119/119 | `shots/interaction-audit.json` |
| 页级状态覆盖 | **100%** | 96/96 | `dist/verify/states/summary.json` |
| 壳层几何门 | **100%** | 96/96 | `dist/verify/geometry/summary.json` |
| 生产页面注册 | **100%** | 16/16 | `src/protolink/catalog.py` |
| 页内 Tab | **100%** | 48/48 | `design/p8/contracts/*.yaml` |
| Set A token | **100%** | 36 字段 × 2 主题 = 72/72，0 mismatch | `design/p8/verify/set-a-tokens.json` |
| 四视口布局门 | **100%** | 72/72 clean | `dist/gui-audit/set-a-final-hygiene3/` |
| 全量测试 | **100%** | 558 passed / 93 files，0 failed | `dist/pytest-root-audit.log` |
| 全链路本机回环 | **100%** | 14/14 PASS（非真机） | `docs/STATUS.md` §2.1（历史加权口径） |
| 根完整性审计 | **100%** | 22/22 PASS | `dist/governance/root-audit.json` |
| 治理完整性检查 | **100%** | 43/43 PASS，0 WARN/FAIL | `dist/governance/governance-report.json` |
| 素材健康 | **100%** | 172/172 唯一哈希；0 重复、0 未引用、0 字体/图标缺口；截图 145 一致 | `dist/governance/asset-health.json` |
| 自动化注册 | **100%** | 13/13 项（业务 6、治理 7） | `registry/automation-registry.json` |
| UI 进度矩阵 | **100%** | 16 页 × 9 阶段，0 缺列 | `registry/ui-progress-registry.json` |
| 归档恢复演练 | **100%** | 30/30 文件，0 哈希不符 | `dist/governance/restore-drill.json` |
| 历史审计口径全链路功能 | **91%** | 官方加权 9.1/10 | `docs/STATUS.md` §2.1 |
| 正常态像素页通过 | **0%** | 0/16 页 | `dist/verify/pixel/summary.json` |
| 正常态像素对通过 | **0%** | 0/96 对 | 同上 |
| 同状态像素对通过 | **0%** | 0/96 对 | `dist/verify/pixel/state_summary.json` |
| **1:1 生产还原门禁** | **25%** | W0 5 + W1 10 + W3 10 / 100 | `dist/verify/set-a-gates.json` |

> 像素门阈值 SSIM ≥ 0.90、MAE ≤ 8.0。当前正常态 mean SSIM **0.21158**、MAE **11.933**；同状态 mean SSIM **0.23853**、MAE **10.884**。结构 100% 不等于像素 1:1。
> 原型 20 项严格覆盖是 **60/300**；每页目前只有 normal 4 项。结构 100% 和页级状态 96/96 不是 20/20；`event_waveform` 7/20 单独报。

## 2. 16 个模块（结构/状态 vs 像素，分开列）

| 模块 | 结构/状态 | 像素通过 | 正常态 SSIM | 正常态 MAE | 主要功能缺口 |
|---|---|---:|---:|---:|---|
| dashboard 工作台总览 | 100% | 0/6 | 0.16749 | 13.963 | 生产空数据 vs 原型演示数据；像素 fixture 不一致 |
| serial_studio 串口工作台 | 100% | 0/6 | 0.18760 | 14.219 | 真机/弱网未验；页头仍靠全局 Hero |
| modbus_rtu_lab | 100% | 0/6 | 0.22576 | 11.603 | UI 只开 0x03/0x04；真实从站未验 |
| modbus_tcp_lab | 100% | 0/6 | 0.22284 | 11.770 | UI 只开 0x03/0x04；真实 PLC 未验 |
| mqtt_client | 100% | 0/6 | 0.21615 | 11.492 | 缺 TLS、认证、Will、Retain、Clean Session、MQTT5 |
| mqtt_server | 100% | 0/6 | 0.20902 | 11.718 | 同上；broker 规模/长稳未验 |
| tcp_client | 100% | 0/6 | 0.20252 | 11.769 | HTTP/HTTPS + WebSocket Client 未实现 |
| tcp_server | 100% | 0/6 | 0.21460 | 11.563 | 真机/弱网/50k 未验 |
| udp_lab | 100% | 0/6 | 0.20439 | 11.668 | 弱网/超大报文未验 |
| packet_inspector | 100% | 0/6 | 0.23243 | 10.627 | capture 生命周期/证据索引未闭环 |
| register_monitor | 100% | 0/6 | 0.23294 | 10.989 | 真实设备寄存器映射未验 |
| automation_rules | 100% | 0/6 | 0.21698 | 11.446 | 动作未进入统一证据链 |
| script_console | 100% | 0/6 | 0.24789 | 10.909 | 确定性回放/审计未闭环 |
| event_waveform | 100% | 0/6 | 0.20973 | 11.819 | 阈值线 per-point 字段、capture 索引、100k 未做 |
| data_tools | 100% | 0/6 | 0.20029 | 12.350 | 编码/CRC 已通；与发送台联动仍靠手工回填 |
| network_tools | 100% | 0/6 | 0.19468 | 13.019 | 拒绝/超时为构造目标，非真实网络故障 |

> “结构/状态 100%”指：每页有独立页面、3 个 Tab、6 状态端点、96/96 状态矩阵与 96/96 几何门。它**不是** 20 项覆盖，**不是**像素还原，也**不是**功能完整度；严格覆盖每页只有 normal 4/20。
> 16 页像素全部 0/6，因此没有“某页已 1:1”这种说法。

## 3. 功能方向的真实边界

| 方向 | 状态 | 已验 | 未验/缺口 |
|---|---|---|---|
| 串口 | 主路径通 | loop:// 打开/发送/接收/关闭；文件分块/校验/取消（模拟） | 真机、弱网、长稳 |
| Modbus RTU/TCP | 主路径通 | 组帧、解析、CRC、寄存器解码、轮询启停；构造帧验收 | 真实从站/PLC；功能码仅 0x03/0x04 |
| TCP 客户端/服务端 | 主路径通 | 本机回环、会话表、发送历史、服务端监听 | HTTP/HTTPS、WebSocket Client；真机/弱网 |
| UDP | 主路径通 | 绑定/远端、空载荷、超长帧、本机回环 | 弱网、超大报文、真机 |
| MQTT 客户端/服务端 | 主路径通 | 本地 broker、连接/订阅/发布/收发 | TLS、认证、Will、Retain、Clean Session、MQTT5；规模 |
| 报文/波形/证据 | 部分 | 报文表、帧详情、波形 6 状态、36 组布局/状态（构造 fixture）、导出回读 | 统一 session/evidence 模型；capture 生命周期；100k |
| 自动化/脚本 | 部分 | 规则命中、脚本执行、错误注入、输出可见 | 动作证据链、确定性回放、重跑审计 |
| 数据工具/网络诊断 | 主路径通 | UTF-8/HEX/CRC、回填发送；探测/拒绝/超时/导出 | 与发送台自动联动；真实网络故障 |
| 交付/设置 | 部分 | 打包入口、smoke、MSI scaffold、签名校验 CLI | 正式签名/时间戳；设置界面产品化 |

## 4. 本轮实际改动

| 改动 | 结果 |
|---|---|
| 仓库卫生 | 旧设计 9 版 + ui-variants + archive 移出工作树；旧审计/阶段快照/2.0 文档归档到 `dist/archive/convergence-2026-12-02/`；活动文档只认 `docs/INDEX.md` |
| canonical | 只保留 `design/p8/set-a`、`contracts`、`SET-A-SPEC.md`、`ALIGNMENT-PROTOCOL.md`、145 张截图 |
| 生产主题 | `theme_dark.qss` / `theme_light.qss` 由 `theme_qt.py` 从 Set A token 重生成；旧色板 `#090C0F/#E7EDF3/#D7A05C` 退出 |
| 生产资产 | 标题栏接入 `logo-pl.svg`；导航接入 `icons.json` 16 个图标；16 页页头文案由 `pages.json` 覆盖 |
| 验证 | 全量自检见 `docs/STATUS.md` §1；96/96 页、96/96 状态、96/96 几何、36/36 波形；四视口 72/72 clean |
| 治理 P2a | 严格覆盖 60/300；`event_waveform` 7/20；172 项素材许可 Proprietary |
| 治理 P2b | `tokens.json` 成为 36 字段运行时色板唯一源；`theme_qt.py` 只做映射；QSS 与生成结果一致 |
| 治理 P2c | 素材健康 172 项、0 重复、0 未引用、0 字体/图标缺口；资产包截图 145 与 canonical 一致 |
| 治理 P3 | 自动化注册 13 项；UI 16×9 矩阵；视觉修复队列 16 页全 OPEN，附差异图 |
| 治理 P4 | 发布登记 `NOT_READY`；密钥扫描 0 高置信；归档恢复 30/30 哈希一致 |
| 最终收敛 | 历史审计、阶段快照、2.0 过渡文档归档；`INDEX` 只留活动文档；`main` 与 `origin/main` 同步 |
| 未完成 | 像素 0/16；W2/W4/W5/W6/W7 未闭环；W8 blocked |
