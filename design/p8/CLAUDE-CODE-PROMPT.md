# Claude Code Prompt · ProtoLink 全量 1:1 实现（v3）

> 这是执行任务书，不是设计说明。目标是让 16 页原型、生产 Qt GUI、真实数据层和审计证据达到同一状态；不是再写一份“看起来差不多”的汇报。

## 0. 任务与完成定义

### 0.1 本轮必须交付

1. 16 页生产 GUI：15 个既有产品模块 + `event_waveform` 共享能力页。
2. 每页真实页内 Tab、6 状态、弹框/抽屉、按钮态、动画、异常路径、四尺寸响应式。
3. 事件波形完整数据层与 UI：事件轨、信号波形、游标、缩放、选中联动、空/加载/等待/异常/故障。
4. 16 份页面契约 `design/p8/contracts/<page>.yaml`，以及 Qt 几何 JSON、成对截图、diff 报告。
5. 测试与对抗审计：单测、UI 自测、布局审计、几何 diff、异常注入、证据哈希。
6. 更新 `docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md`，提交并打 tag。

### 0.2 数字门槛

| 项目 | 当前基线 | 完成门槛 |
|---|---:|---:|
| 页面 | 16 页原型；Qt 15 页 | Qt 16/16 页可进入、可截图 |
| 状态 | 6 状态 | 16 页 × 6 状态全部有实现与断言 |
| 尺寸 | 1440/1280/1920/1180 | 4 尺寸 × 暗/亮全部有截图；1440/1280 零横向溢出 |
| 布局审计 | 236/236 PASS | 不低于 236，且新增页面/浮层断言全过 |
| 交互自测 | 119/119 PASS | 不低于 119，且新增交互断言全过 |
| pytest | 468 passed | 不低于 468；新增测试必须真实通过 |
| 50k 行 | 70 行虚拟渲染 | 普通表与报文台都不得 DOM/控件爆炸 |
| 事件波形 | 12 事件 / 3 信号原型 | 100k 事件、10 lane、60fps、对抗用例全过 |

“结构像”不算完成；必须同时过几何、颜色、状态、交互、异常、证据六道门。

## 1. 真值与边界

### 1.1 三类真值

1. **视觉/结构真值**：`design/p8/set-a/index.html`（Set A，16 页）。
2. **功能真值**：`src/protolink/` 中真实 service / transport / event bus / packet inspector / register monitor 的行为，以及 `workspace/` 下真实日志与抓包。
3. **尺寸真值**：生产默认 1480×920，最小 1180×760；验收 1440×900、1280×800，补充 1920×1080。

冲突裁决按 `design/p8/ALIGNMENT-PROTOCOL.md`：

- 业务字段/状态词冲突 → 程序赢，原型改。
- 布局/层级冲突 → 原型赢，程序改。
- 原型放不进 720px 主区 → 原型改，不许把生产表压到 400px 以下。
- 功能本身不存在（例如设置界面）→ 记产品 gap，不许用原型“补”出来。

### 1.2 必须先读的文件

- `design/p8/SET-A-SPEC.md`：16 页、6 状态、四尺寸、浮层、验收清单。
- `design/p8/ALIGNMENT-PROTOCOL.md`：契约、几何、颜色、结构相似度、L0–L4 标级。
- `design/p8/set-a/index.html`：唯一视觉/交互真值；注意其中“示例采集”标识，不得当成实测数据。
- `docs/EXTENSION_CONTRACT.md`：插件发现、manifest、Class A/B/C、workspace 边界。
- `src/protolink/core/transport.py`：`TransportEvent`、`RawTransportMessage`、`TransportSession`。
- `src/protolink/core/logging.py`：`StructuredLogEntry`、`RuntimeFailureEvidence`。
- `src/protolink/core/packet_inspector.py`：`PacketInspectorRow`、`PacketInspectorState`。
- `src/protolink/core/register_monitor.py`：`RegisterPoint`、字节序、缩放、单位。
- `src/protolink/core/event_bus.py`：事件订阅/发布与 handler 错误记录。
- `src/protolink/ui/main_window.py`：壳层、导航、页面栈、Dock、右栏。
- `src/protolink/ui/widgets/p7_primitives.py`：`PageHeader`、`RecordTable`、`DetailPane`、`EmptyState`。
- `docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md`：当前真实进度与证据口径。

### 1.3 禁止事项（违反即返工）

- 不得用“4 工作面”替代 15 个产品模块。
- 不得把“结构 1:1”写成“像素 1:1”；像素门必须用 Qt 几何与截图 diff。
- 不得把 58.6% 之类的局部覆盖率当总覆盖度。
- 不得为对齐改 service / transport / 协议语义。
- 不得自造产品字段、假状态词、假设置界面、假会话、假波形。
- 不得用 `toast()` 冒充功能，不得用 `sleep` 掩盖竞态，不得删除失败用例。
- 不得把示例数据、回放数据写成实测；三者必须在 UI 上明确标注。
- 不得只做 normal 态就宣布完成；不得用组件截图代替整窗状态。

## 2. 当前基线（不要重复造）

- Set A v2 已实现 16 页：15 个既有模块 + 新增 `event_waveform`（`proposed:true`，UI 标注“提案 · 新增”）。
- 每页已有 3 个真实 Tab、6 状态按钮、侧边栏折叠、扩展抽屉、配置/导出/确认/会话/安装/快捷键/设置/命令面板/预设浮层、按钮六态、动画、四尺寸、50k 虚拟表、页内自测。
- 自动审计：`audit_layout.py` 236/236 PASS；`audit_interactions.py` 119/119 PASS。
- 生产基线：pytest 468 passed；`compileall -q src` OK。
- 截图：148 个 PNG（128 页面 + 16 组件/边界独立文件 + 3 视觉套 + 1 总览）；`render_components.py` 有 19 个场景，其中 3 个与页面截图同名覆盖。
- 已知缺口（必须处理，不得隐藏）：
  - 生产 Qt 仍是 15 页，`event_waveform` 未接入。
  - 事件波形目前是“示例采集”，未接真实 capture / event bus / register sample。
  - `core/settings.py` 只有 `active_workspace` / `recent_workspaces`，没有 `SettingsDialog`；设置弹框仍是提案。
  - B/C/D 只是视觉方向，不是生产皮肤；最终以 Set A 为准。
  - 1920/1180 已截图，但不等于生产全量验收；几何门尚未开始。

## 3. 全量页面清单

每页都必须有：页头、链路/状态条、至少 3 个真实 Tab、主区、右栏、证据条、Dock；差异只在页面语义与主区结构。

| key | 中文 | 族 | 页内 Tab | 主区重点 | 必测边界 |
|---|---|---|---|---|---|
| `dashboard` | 工作台总览 | A | 总览 / 最近会话 / 模块健康 | 4 指标、会话、健康、吞吐、波形迷你卡 | 空会话、汇总失败、证据只读 |
| `serial_studio` | 串口工作台 | S | 收发记录 / 发送历史 / 链路证据 | 收发表、发送台、历史、右栏 | 断线、CRC 错、长帧、预设缺失 |
| `tcp_client` | TCP 客户端 | B | 收发记录 / 发送历史 / 链路证据 | 连接条、收发表、发送台 | 连接拒绝、超时、重连、半包 |
| `tcp_server` | TCP 服务端 | B | 会话 / 广播记录 / 链路证据 | 监听、客户端列表、广播 | 端口占用、客户端掉线、广播失败 |
| `udp_lab` | UDP 工作台 | B | 数据报流 / 绑定记录 / 链路证据 | 绑定、远端目标、数据报 | 空载荷、绑定失败、目标不可达 |
| `mqtt_client` | MQTT 客户端 | B | 消息流 / 订阅 / 链路证据 | Broker、订阅、发布 | 认证失败、QoS 降级、断订阅 |
| `mqtt_server` | MQTT 服务端 | B | 客户端 / 消息流 / 认证 | Broker、客户端、认证 | 端口占用、认证拒绝、保留消息 |
| `modbus_rtu_lab` | Modbus RTU 调试台 | C | 响应寄存器 / 请求历史 / 帧证据 | 请求组装、响应表、帧详情 | 从站超时、EX 码、CRC 错 |
| `modbus_tcp_lab` | Modbus TCP 调试台 | C | 响应寄存器 / 事务历史 / 帧证据 | MBAP/PDU、事务配对、寄存器 | 事务错配、单元号错、超时 |
| `register_monitor` | 寄存器监视 | C | 点位表 / 字节序 / 导入导出 | 点位、原始/解码、质量 | 字节序错、缩放溢出、导入失败 |
| `automation_rules` | 自动化规则 | D | 规则 / 运行日志 / 安全边界 | 规则表、日志、运行期保护 | 循环触发、动作失败、规则冲突 |
| `script_console` | 脚本控制台 | D | 编辑器 / 输出 / 错误证据 | 编辑器、输出、受限运行时 | 超时、宿主失联、越权 API |
| `packet_inspector` | 报文分析台 | D | 报文流 / 详情 / 导出 | 全宽表、HEX、解析树 | 50k 行、索引缺失、缓冲满 |
| `event_waveform` | 事件波形 | W | 事件波形 / 信号波形 / 事件表 | 双模式时间轴、右栏详情、联动 | 缺口、溢出、时钟回拨、证据过期 |
| `data_tools` | 数据工具 | D | 编码 / 校验 / JSON | 工具卡、输入/结果、最近计算 | 非法输入、超长文本、编码失败 |
| `network_tools` | 网络诊断 | D | 诊断 / 结果 / 导出 | 诊断表、原始输出、风险边界 | DNS 失败、超时、权限拒绝 |

## 4. 全局壳层、浮层、组件、动画、异常

### 4.1 壳层

- 左侧导航：200px；折叠 56px；分组标题不占模块索引；活跃项、图标、tooltip、`aria-label`。
- 工作区菜单：当前 workspace、最近 workspace、切换后状态保持。
- 扩展区：已载入 / 停用 / 装载失败三态；管理入口；版本/页数 footer。
- 顶栏：面包屑、全局状态、暂停、主题、帮助、设置；不得所有页都显示同一模块名。
- 右栏：`context_widget`，1440 宽 300px，1280 宽 278px，1180 可折叠但主操作不能消失。
- Dock：标题跟随当前页，摘要从当前页证据截取；34/132 两档高度。

### 4.2 浮层清单

| 浮层 | 必填内容 | 失败路径 | 键盘 |
|---|---|---|---|
| 会话配置 | 按页面动态字段、必填、测试连接、保存 loading | 空字段、端口占用、权限拒绝、测试连接失败 | 焦点陷阱、Esc、Enter 提交 |
| 导出 | 格式、范围、路径、包含 HEX、SHA256 manifest | 路径为空、目录不可写、磁盘不足、导出中断 | 同上 |
| 确认 | 操作名、后果、证据保留、危险按钮 | 取消不改状态；确认后 toast 不能代替真实动作 | 同上 |
| 会话详情 | 会话 ID、目标、状态、计数、最近错误 | 会话已关闭、证据过期 | 同上 |
| 扩展详情 | manifest、capability、版本、状态、错误 | manifest 缺 entrypoint、版本不兼容 | 同上 |
| 安装扩展 | 路径、校验、安装 loading | 路径不存在、manifest 非法、重复 ID | 同上 |
| 快捷键 | 键位表、分组 | — | Esc 关闭 |
| 设置（提案） | 当前 workspace、最近 workspace、主题、证据保留、设置文件 | 未定义字段不得硬编码；必须先定义产品口径 | 同上 |
| 命令面板 | 搜索、16 页、动作、最近 | 无结果空态 | ↑↓/Enter/Esc |
| 预设下拉 | 预设列表、当前项、管理入口 | 空预设、删除当前预设 | 同上 |

浮层统一要求：scrim、焦点陷阱、打开时焦点进入第一个可操作项、关闭后焦点回到触发控件、`prefers-reduced-motion` 下无动画。

### 4.3 按钮与控件

- 变体：primary / secondary / ghost / danger / icon / split。
- 状态：hover / active / focus-visible / disabled / loading。
- 图标按钮必须有 `aria-label`；危险按钮不得只靠颜色区分。
- 输入框错误态必须有错误码、字段级提示、修复动作；不得只变红。
- 表格：超长文本省略 + `title`；行选中可键盘 Enter；50k 行走虚拟滚动。

### 4.4 动画

- 弹框入场 180ms、抽屉 220ms、Toast 入场/离场、Tab 下划线、行 flash、波形游标。
- 所有动画可被 `prefers-reduced-motion: reduce` 关闭。
- 动画不得阻塞输入；不得用动画掩盖加载失败。

### 4.5 响应式

- 1440×900、1280×800、1920×1080、1180×760。
- 1280/1180 隐藏可选列与右栏次要卡片；1180 波形事件表隐藏“会话”列，保留毫秒时间与事件动作。
- 1920 不得只放大留白；用真实数据行/更多上下文填充，但不得伪造数据。
- 1180 主操作（发送、暂停、导出、配置）必须仍在视口内或一次滚动可达。

### 4.6 异常码

至少覆盖并有 UI 文案与恢复动作：

`CAPTURE_GAP`、`BUFFER_OVERFLOW`、`TRACE_INDEX_MISSING`、`TRACE_BUFFER_FULL`、`AGGREGATE_FAILED`、`EVIDENCE_STORE_READONLY`、`SCRIPT_TIMEOUT`、`SCRIPT_HOST_LOST`、`MODBUS_EX_02`、`CONN_REFUSED`、`CONN_TIMEOUT`、`AUTH_FAILED`、`EXPORT_PATH_INVALID`、`EXPORT_DISK_FULL`、`PLUGIN_MANIFEST_INVALID`、`PLUGIN_LOAD_FAILED`。

每条异常必须有：错误码、用户文案、证据入口、下一步动作、是否可重试、是否影响其他页面。

## 5. 事件波形（重点）

### 5.1 数据模型

新增 `src/protolink/core/event_waveform.py`（或等价模块），纯函数、可单测。字段必须能追溯到真实数据，不得自造：

```python
@dataclass(frozen=True, slots=True)
class WaveEvent:
    event_id: str              # TransportEvent/LogEntry/PacketRow 的稳定 ID
    t_monotonic: float         # 采集时钟，秒；窗口内相对时间
    t_utc: datetime            # 展示时间，保留毫秒
    lane: str                  # link / error / rule / script
    kind: str                  # TX/RX/EX/RULE/RUN/LINK...
    severity: str              # info / warn / err / rule
    label: str
    session_id: str
    frame_ref: str | None      # 指向 packet row / frame buffer 的 ID
    payload_digest: str | None # SHA256 前 16 位；不复制大 payload
    source: str                # capture / replay / example
```

- `WaveLane`：`id`、`label`、`color_token`、`visible`、`kind`（digital/analog）。
- `WaveWindow`：`start`、`end`、`zoom`、`cursor`、`live`。
- `build_waveform(events, samples, window, lanes)`：排序、去重、裁剪、降采样、越界丢弃并计数。
- `select_at(t)`、`zoom_at(t, factor)`、`pan(delta)`、`fit()`：纯函数，便于属性测试。
- 适配器：
  - `from_transport_event(TransportEvent)` → link/error lane。
  - `from_log_entry(StructuredLogEntry)` → error/rule/script lane；使用 `entry_id`、`timestamp`、`session_id`、`category`、`raw_payload` 摘要。
  - `from_packet_row(PacketInspectorRow)` → link lane；`entry_id` 作为 `frame_ref`。
  - `from_register_sample(RegisterPoint, value, t)` → signal sample；单位、缩放、字节序来自 `RegisterPoint`，不得在 UI 里另算。

### 5.2 界面与交互

- 双模式：事件轨（链路/错误/规则/脚本四条数字轨）与信号波形（入口压力/温度/流量三条采样折线，阈值线 1.30 MPa）。
- 时间窗：1s / 10s / 60s / 5min；缩放、平移、Fit、Live/暂停。
- 游标：hover 显示时间、ΔT、事件、会话、帧摘要；点击选中并同步右栏详情与事件表。
- 事件表：12 条示例；表头 sticky；点击行联动波形；1180 隐藏会话列但保留 `HH:MM:SS.mmm`。
- 右栏：采集状态、游标、图例、证据保留；异常/故障不得显示 `LIVE`、4/4 可见轨、184,320 条。
- 空态：没有采集源；加载：聚合中；等待：等待首帧；异常：`CAPTURE_GAP`；故障：`BUFFER_OVERFLOW`。
- 数据来源标识：真实采集 / 回放 / 示例，三者必须在 UI 上明确标注；示例数据不得写成实测。
- 事件表卡片不得被 flex 压缩到丢失卡片头；波形卡与事件卡的关系必须是“波形固定/可压缩，事件表保头”，在 1440/1280/1180 逐档截图验证。

### 5.3 渲染与性能

- 用 Qt `QWidget` + `QPainter` 双缓冲，或 `QGraphicsView` 场景；不得引入 `QWebEngine` 作为波形渲染器。
- 100k 事件、10 lane、60fps；超出阈值降采样并显示“已降采样 1:N”，不得阻塞 UI 线程。
- 事件标记 LOD：缩放过小时聚合为密度带；放大后恢复单事件。
- 命中测试半径 ≥6px；键盘可选中前后事件；tooltip 不遮挡游标。
- 缺口不得插值；以空白/斜纹/错误标记表达，并计数。
- 选中事件后底层帧被清理：详情显示“证据已过期”，不得崩溃；提供“去报文台/导出证据”入口。

### 5.4 必测对抗用例

| 类别 | 用例 | 期望 |
|---|---|---|
| 时序 | 乱序、重复、负时间、时钟回拨、跨窗口 | 排序稳定、去重、越界计数、不崩溃 |
| 数据 | 缺字段、超大 payload、空 lane、全 lane 隐藏 | 明确降级/空态，不伪造 |
| 窗口 | zoom 到 0、pan 越界、1s/5min 边界 | clamp 到合法范围，游标不跳变 |
| 性能 | 100k burst、10 lane、连续 Live 10 分钟 | 帧率达标、内存有界、UI 可操作 |
| 故障 | CAPTURE_GAP、BUFFER_OVERFLOW、证据过期、导出中断 | 错误码、证据、恢复动作齐全 |
| 一致性 | 波形/事件表/报文台/寄存器表同一事件 | 时间误差 ≤1 个采样周期，ID 可追溯 |

## 6. 每页契约模板

每页开工前写 `design/p8/contracts/<page>.yaml`，至少包含：

```yaml
page: event_waveform
name: 事件波形
family: W
contract_version: 1
source_commit: <git sha>
regions:
  - {id: header, required: true}
  - {id: linkbar, required: true}
  - {id: tabs, required: true}
  - {id: main, required: true}
  - {id: rail, required: true}
  - {id: evidence, required: true}
  - {id: dock, required: true}
states: [normal, empty, loading, waiting, error, fault]
overlays: [export, confirm, session_detail, install_extension, shortcuts, settings]
controls: [tab, button, table, wave_canvas, cursor, legend]
copy_source: src/protolink/catalog.py
sizes: [1440x900, 1280x800, 1920x1080, 1180x760]
acceptance: {geometry_px: 2, delta_e: 2, structure: 0.90}
```

没有契约的页面不允许开工；契约变更必须记录版本与原因。

## 7. 1:1 颗粒度方法

### 7.1 几何采集

1. 用 Qt offscreen 启动真实主窗口，逐页 dump 控件树到 `audit/geometry/<page>.json`：
   `class`、`objectName`、`geometry`、`font`、`palette`、`text`、`visible`。
2. 关键控件必须有稳定 `objectName`；不得用坐标硬编码找控件。
3. 同一页、同一主题、同一尺寸、同一数据量下，Qt 截图与 Set A 截图成对保存。
4. 关键容器/控件几何偏差 ≤2px；间距/圆角/边框 ≤1px；颜色抽样 ΔE≤2；结构相似度 ≥0.90。
5. 不达标时二选一：改 Qt，或改原型并记录原因；不得用 CSS 缩放冒充。

### 7.2 逐页循环

`契约 → 改 Qt → 采 geometry → 截图 → diff → 修 → 冻结 → 下一页`。一页不过，不进下一页。

### 7.3 状态矩阵

16 页 × 6 状态 × 暗/亮 × 1440/1280 全部有截图与断言；1920/1180 至少覆盖每页 normal + 一个异常态。空态与满态必须分别对齐，不能拿满态截图冒充空态。

## 8. 实施顺序（按 PR 切片）

### PR-0 基线冻结

- 提交当前 Set A v2、更新后的审计脚本、文档数字；打 `p8-set-a-v2`。
- 复跑 pytest / compileall / 两个审计脚本，记录真实输出。
- 清理临时文件：`_app_v2.js`、`_app_tail.js`、`_check.js`、`_check-*.png`、`_syntax.js`、`shots/_crop-*.png`。

### PR-1 事件波形数据层

- `core/event_waveform.py` + 单测/属性测试。
- 适配 `TransportEvent`、`StructuredLogEntry`、`PacketInspectorRow`、`RegisterPoint`。
- 先测 100k/乱序/时钟回拨/缺口，再接 UI。

### PR-2 事件波形 UI

- Qt 波形页、双模式、窗口、游标、选中、图例、右栏、事件表。
- 6 状态与错误码；示例/回放/真实来源标识。
- 1440/1280/1180 截图；事件表卡片头不得丢失。

### PR-3 壳层与全局组件

- 导航折叠 56px、工作区、扩展区、版本 footer。
- 弹框/抽屉/命令面板/Toast/焦点陷阱/按钮六态/动画/reduced motion。
- 设置界面：先定义产品口径；未定义就保持“提案”，不得硬编码假字段。

### PR-4 页面族 A/B

- dashboard、serial、tcp_client、tcp_server、udp、mqtt_client、mqtt_server。
- 复用 P7 原语与 TxConsole；每页 3 Tab + 6 状态 + 浮层。

### PR-5 页面族 C/D/W

- Modbus RTU/TCP、register_monitor、automation、script、packet_inspector、data_tools、network_tools、event_waveform。
- 50k 虚拟表覆盖普通表与报文台。

### PR-6 1:1 几何与视觉门

- 16 页 geometry JSON、成对截图、diff 报告。
- 逐页修到 ≤2px / ΔE≤2 / 结构 ≥0.90；未达标列 gap，不得写“基本一致”。

### PR-7 对抗审计与封板

- 异常注入、断线重连、并发写、证据丢失、UI 线程阻塞、越权/注入/超长输入。
- 全量 pytest、compileall、布局/交互审计、截图 manifest、SHA256。
- 更新 STATUS/BLUEPRINT/LEDGER；提交、推送、打 tag。

## 9. 测试与审计对抗

### 9.1 必须真实执行

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
.\.venv\Scripts\python.exe design\p8\set-a\audit_layout.py
.\.venv\Scripts\python.exe design\p8\set-a\audit_interactions.py
```

- 新增测试不得减少既有 468 条基线；失败就是失败，不能 skip 或改断言迁就实现。
- 事件波形新增测试至少覆盖：排序/去重/裁剪/降采样、窗口边界、游标选中、缺口、溢出、时钟回拨、证据过期、100k burst。
- 每页至少 1 条 Qt UI 测试；每个浮层至少 1 条打开/关闭/焦点/失败路径测试。
- 视觉门：每页至少 1 组暗/亮成对截图；关键页 4 尺寸。

### 9.2 对抗审计清单

| 攻击/异常 | 检查点 |
|---|---|
| 越权 | 插件不能改主窗口、service 私有字段、EventBus 内部结构 |
| 注入 | 路径、manifest、脚本输入、导出文件名不得命令注入/路径穿越 |
| 超长输入 | 主题、路径、错误消息、payload 不得撑爆布局或截断主操作 |
| 异常时序 | 断线重连、乱序事件、时钟回拨、证据清理 |
| 并发 | 采集线程/UI 线程/导出线程不得竞态；停止/重启可重入 |
| 资源 | 100k 事件、50k 行、连续 Live 10 分钟内存有界 |
| 证据 | 每条失败有错误码、日志、failure evidence、可追溯哈希 |
| 可访问性 | 焦点顺序、Esc、Tab 陷阱、aria-label、对比度 |

### 9.3 证据格式

每条“已实现”必须有：

- 代码路径与 commit；
- 测试名与命令输出；
- 截图/日志路径；
- 时间戳；
- 文件 SHA256；
- 若为模拟/回放，明确标记“模拟/回放”，不得写“实测”。

## 10. 最终验收清单

- [ ] Qt 16/16 页可进入、可截图；`event_waveform` 不是孤立 Demo。
- [ ] 每页 3 个真实 Tab；切 Tab 内容变化，不只是高亮。
- [ ] 每页 6 状态；空/加载/等待/异常/故障有专属文案、错误码、恢复动作。
- [ ] 弹框/抽屉/命令面板/预设全部可开可关；焦点陷阱、Esc、校验、失败路径可用。
- [ ] 侧边栏折叠 56px；工作区、扩展区、版本信息可用。
- [ ] 按钮六变体 × 六态；图标按钮有 `aria-label`。
- [ ] 动画尊重 `prefers-reduced-motion`。
- [ ] 1440/1280 零横向溢出；1920/1180 有截图且主操作可达。
- [ ] 50k 行普通表与报文台都只渲染视口行。
- [ ] 事件波形：事件轨/信号波形/游标/缩放/选中/联动/6 状态/100k 对抗全过。
- [ ] 16 份契约、geometry JSON、成对截图、diff 报告齐全。
- [ ] pytest ≥468 全绿；compileall OK；布局 ≥236、交互 ≥119 全 PASS。
- [ ] STATUS/BLUEPRINT/LEDGER 数字与证据一致；工作区干净；tag 可追溯。
- [ ] 没有把示例/回放写成实测；没有自造字段；没有用 toast 冒充功能。

## 11. 自主边界

可以直接：改 UI、加测试、加纯函数模块、跑命令、截图、提交、推送、重启应用、打 tag。

不可以：改 service 语义迁就 UI；伪造证据；自造产品字段；绕过签名/权限审批；把未验证的 1920/1180 说成已验收；把 B/C/D 当生产皮肤。

遇到证书、真实硬件、外部账号：记录阻塞，继续做不依赖它的部分，并在 `STATUS.md` 标阻塞。

## 12. 交付报告格式

完成后按以下顺序汇报，不要写“基本完成”：

1. **已完成**：页面/模块/测试/证据，逐项列路径与数字。
2. **未完成**：明确缺口、原因、是否阻塞。
3. **阻塞**：证书/硬件/账号/产品定义，给出下一步。
4. **总进度**：16 页、6 状态、4 尺寸、测试数、几何门通过率。
5. **目标蓝图**：距离“生产可交付”还差哪几项。
