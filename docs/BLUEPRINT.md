# ProtoLink Blueprint

> **唯一蓝图入口。** 产品目标、架构分层、阶段门槛、封板条件、技术债、长期方向都在本文件。
> 版本：`2.0`　维护责任：MainAgent（架构）　最后更新：2026-12-03
> 数字口径统一引用 `docs/STATUS.md`，本文件不复述易变数字。

## 1. 目标蓝图

ProtoLink = 面向 Windows 本地场景的工业通信 / 协议调试 / 自动化工作台，目标是一套可长期维护的桌面工程基线，而非多个调试工具的拼装。

**要解决的问题**：现场通信的失败往往不是“不会发一帧”，而是“发出去之后说不清发生了什么、无法复现、无法交给下一个人”。因此产品的主对象不是 16 个工具页，而是**一次现场通信的可解释、可复现、可自动化证据链**。

**执行主线**：`R1.0` 收口是唯一执行线；`PL-014` 原生安装器与签名是交付工作包，不单独计进度。

**目标用户**：设备联调工程师、工控协议开发者、自动化测试工程师、现场实施与售后支持人员。

**当前覆盖范围**：

- 传输：Serial / TCP Client / TCP Server / UDP / MQTT Client / MQTT Server
- 协议：Modbus RTU / Modbus TCP 基础调试链路
- 共享能力：报文分析、回放、寄存器监视、数据工具、网络诊断
- 自动化：自动应答、规则引擎、脚本控制台、定时任务、通道桥接
- 交付：工作区、导出、release bundle、portable/distribution/installer package、安装/卸载验证

**非目标**（当前阶段不做）：Web SaaS / 云端账号体系；Linux / macOS 优先交付；移动端控制台；非受信脚本执行环境。

**1 个运行时 + 3 条闭环 + 4 层架构**：

| 闭环 | 目标 | 当前判断 |
|---|---|---|
| 连接闭环 | 发现/建立/保持/断开/重连，状态与失败原因可见 | 主链路已通；真机与弱网长稳未验 |
| 证据闭环 | 每次收发、解析、异常落到同一条 session/evidence 时间线，可回放、可导出 | 有证据条与截图；统一 session/evidence 模型、capture 生命周期、确定性回放仍缺 |
| 自动化闭环 | 规则/脚本/定时/自动响应产生的动作也进入证据链，可审计、可重跑 | 规则与脚本可执行；动作证据闭环未完成 |

| 层 | 职责 | 代表模块 |
|---|---|---|
| Experience | 工作台、页面、Tab、状态、浮层、双主题 | 16 页生产 UI、Set A 设计系统 |
| Orchestration | 工作区、命令、会话、任务、证据编排 | workspace、command palette、inspector、automation runtime |
| Core | 传输、协议、解析、脚本、波形、导入导出 | serial/tcp/udp/mqtt、Modbus、packet inspector、event waveform |
| Platform | 配置、日志、存储、扩展、打包、安装、签名 | settings/profile、extensions、packaging、native installer |

**7 段全链路**（从进入产品到交付证据）：

1. **进入/工作区**：恢复工作区、最近会话、命令入口，明确当前上下文。
2. **建立链路**：串口/TCP/UDP/MQTT/Modbus 的连接、参数、状态与失败原因。
3. **收发与协议**：发送台、帧构造、解析、寄存器读写、请求/响应配对。
4. **观测与取证**：报文、事件、波形、日志进入统一时间线，能定位到原始字节。
5. **分析与定位**：过滤、检索、对比、异常标记、重放，形成可解释结论。
6. **自动化与复现**：规则、脚本、定时、自动响应；动作可重跑、结果可验证。
7. **交付与治理**：导出证据包、会话归档、设置/配置、安装/签名/升级。

> 逐段状态见 `docs/seal/LEDGER.md` §5；对外进度以 `docs/STATUS.md` 为准。

**交付形态分三层**：

1. **核心运行**：16 个功能模块（见 `docs/seal/LEDGER.md`），统一 workspace / settings / logs / export / packaging。
2. **UI 工作台**：canonical 设计只有 Set A（`design/p8/set-a`），历史 A/B/C/D 母版已归档，不再作为生产入口。
3. **交付与安装**：bundled-runtime 便携/分发包 → 原生安装器（MSI + 签名）演进路线（`PL-014`）。

## 2. 架构

**技术基线**：Python 3.11–3.13；PySide6；`uv` + `pyproject.toml`；pytest；平台重心 Windows 桌面。

**入口链路**：`__main__.py` → `app.py` → `core/bootstrap.py` → `ui/main_window.py`。CLI 与 GUI 共享同一套 workspace / settings / service bootstrap。

**分层职责**：

| 层 | 负责 | 不负责 |
|---|---|---|
| UI | 主窗口、模块导航、面板；消费 snapshot 与用户动作 | 阻塞 I/O、原始 traceback |
| Application | 会话生命周期、回放/规则/脚本/扫描/桥接编排、异常归一化 | 协议字节级解析 |
| Core | 传输抽象、状态模型、配置/工作区、日志、导入导出、打包、协议解析 | UI 布局 |
| Transport | 串口/TCP/UDP/MQTT 适配器，产生 `TransportEvent` | 直接操作 UI |

**关键状态模型**：`TransportKind`、`ConnectionState`、`TransportSession`、各 service `Snapshot`、`StructuredLogEntry`、`WorkspaceLayout`。

**约束**：原始字节为事实源；UI 不做阻塞 I/O；连接状态迁移必须经显式状态模型校验；工作区是配置、日志、抓包、导出的统一归属。

**主数据流**：

- 传输与日志：`TransportAdapter.emit` → `EventBus.publish` → `wire_transport_logging` → `StructuredLogEntry` → 内存日志 + JSONL 落盘 → `PacketInspectorState`
- UI 与状态：UI action → Application service → Async runtime / adapter → `TransportEvent` → Snapshot update → UI refresh
- 协议工作流：Modbus 面板 → 组包 → 已连接 transport 发送 → 日志与报文分析台保留原始报文 → 解析结果/寄存器监视复用同一链路上下文

**异常流**：底层异常先转 `TransportEventType.ERROR`；应用服务维护 `last_error`；UI 只显示归一化文案；CLI 失败走统一用户错误与退出码；关键异常同时进入结构化日志与 failure evidence（细则见 `docs/EXTENSION_CONTRACT.md` §15）。

**交付链路**：workspace migration → release preflight → release bundle → portable → distribution → installer-staging → installer → verify/install/uninstall → fresh-install validation。当前是 **bundled-runtime clean-machine runnable delivery**，未完成的是 **native signed Windows installer**。

**扩展边界**：新传输走 `core.transport` + `transports/*` + 对应 session service；新协议面板复用 packet inspector / register monitor / replay；新自动化挂 application service；新交付能力先进 `core.packaging` / `scripts` 建立验证闭环。

## 3. 阶段门槛（Gate）

### G1 · 核心工程基线（已达成）
- 全量自检全绿，编译通过。
- release-staging / fresh-install / smoke / headless 链路可执行。
- 结论：`PL-012`、`PL-013` 已闭。

### G2 · UI 生产改造（部分达成）
- 16/16 页有独立生产页面；双主题 × 三尺寸无页面级横向溢出；页级六态可见。
- 证据：`design/p8/set-a/shots/`（145 张 canonical 参考图）+ `dist/verify/pages/`（生产矩阵）。
- **结构交付已交；严格 20 项覆盖与像素级还原未达，数字见 `docs/STATUS.md` §2。**

### G3 · 原生安装器（部分达成）
- scaffold / toolchain / MSI build / signature verify CLI 就绪。
- **未达**：正式代码签名 + 时间戳 + 审批的受控发布 lane（依赖企业证书）。
- 封板不以此阻塞；记录为已知未完成项。

### G4 · 封板（未达成）
见第 4 节封板条件。

## 4. 封板条件（Definition of Sealed）

全部满足即视为封板 `v9-sealed-a`：

1. 工作树干净（仅忽略项不显示）。
2. 全量自检全绿，基线以 `docs/STATUS.md` §1 为准；不用跳过用例换绿色。
3. 新增内容 ≤ 40 MB，单文件 < 50 MB。
4. `docs/STATUS.md` / `docs/BLUEPRINT.md` / `docs/seal/LEDGER.md` 三入口一致。
5. 进度数字 / 任务状态 / 产物路径 / 测试基线 四处一致。
6. tag `v9-sealed-a` 存在；`main` 与 tag 已推送（网络失败时记录并最后重试）。

## 5. 阶段二审计门槛

1. 交叉矩阵覆盖 16 个产品模块 × 暗/亮 × 1440/1280 × 六态 × 键盘可达 + 本机回环链路。
2. 每条功能声明有证据（类型/路径/命令/时间戳/哈希）；模拟项入 `docs/simulation-ledger.md`。
3. 八维评分每分挂证据；无 P0，P1 清零或明确规避。
4. 取证脚本可一键重建并校验哈希通过。
5. 演示脚本无硬件可跑 8–10 分钟，实跑截图 + 中途重启恢复。

## 6. 技术债台账（前 10 项，改/不改结论）

> 以当前代码实测（`src/protolink/**` 行数、耦合、重复、异常处理、线程、资源）为准。
> 结论三类：**本轮修** / **下轮修（记入本节）** / **不改（说明理由）**。

| # | 位置 | 问题 | 影响面 | 结论 |
|---|------|------|--------|------|
| 1 | `core/packaging.py` | 单文件过大，构建/校验/签名混合 | 交付脚本，不在 UI 热路径 | 不改（本轮）；下轮拆分 |
| 2 | `ui/theme_qt.py` | 单一主题生成源过大 | 全 UI 样式，改动风险高 | 不改；拆 token/QSS/组件三段记下轮 |
| 3 | `app.py` | 入口 + CLI 子命令 + 启动编排集中 | CLI/启动 | 不改；CLI 已稳定 |
| 4 | `ui/main_window.py` | 主窗装配 + dashboard 组装混合 | 主界面 | 不改；只动布局 |
| 5 | `ui/serial_panel.py` | 串口页逻辑与视图混合 | 串口页 | 不改；已验收，重构超范围 |
| 6 | `ui/widgets/tx_console.py` | 发送台组件偏大 | 传输页共用 | 不改；有单测覆盖 |
| 7 | `ui/widgets/p7_primitives.py` | 8 个原语集中一文件 | 14 页共用 | 不改；内聚可接受 |
| 8 | `core/extensions.py` | 扩展装载/校验集中 | 扩展边界 | 不改；Class A 门禁已测 |
| 9 | 多处 service | 异常吞噬风险需审计 | 应用服务层 | 本轮审计（取证覆盖） |
| 10 | 多处 UI | 离屏测试对线程/定时器敏感 | 测试稳定性 | 本轮观察；全绿即记录 |

## 7. 长期方向

| 里程碑 | 主题 |
|---|---|
| M0 Foundation | workspace / settings / logging / delivery baseline |
| M1 Transport Platform | Serial / TCP / UDP / MQTT 统一传输能力 |
| M2 Protocol Workbench | Modbus RTU/TCP / packet inspector / replay / register monitor |
| M3 Automation | rules / auto response / script host / timed tasks / channel bridge |
| M4 Delivery | release gate / package slimming / native installer / signing |
| M5 Extensibility | extension contract / plugin boundary / external integration |

近期具体事项：原生安装器签名发布 lane（待证书）；扩展 Class B review workflow 与 Class C 执行边界；HIL 与长稳回归；统一演示数据与逐页 1:1。

## 8. 治理基线

- 唯一治理入口：`governance/00-START-HERE.md`；标准 21 章映射到现有文档与注册表，不复制 21 份文档。
- 唯一身份与清单：`registry/*.json`、`manifests/*.json`。
- 唯一严格覆盖分母：`design/p8/prototype-coverage.json`。
- 历史审计、阶段快照、2.0 过渡文档已归档到 `dist/archive/convergence-2026-12-02/`，不再作为活动入口。
