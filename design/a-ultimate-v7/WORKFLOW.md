# ProtoLink v7 · UI 改造工作流

> 这份文档不是“设计说明”，而是把 `tasks.yaml` 跑完的执行手册。  
> 设计母版：`design/a-ultimate-v7/ProtoLink-v7-终极原型.html`  
> 生产代码：`src/protolink/`  
> 目标：把 15 个模块的 PySide6 UI 改成 v7 基线，同时不破坏现有 service、catalog 和测试。

---

## 1. 开工前检查

```powershell
cd C:\Users\Administrator\Desktop\ProtoLink
git status --short
uv sync --extra ui --extra dev
uv run pytest -q
uv run python -m compileall -q src
```

记录三件事：

1. 哪些文件本来就有未提交改动（不要覆盖别人的工作）。
2. 哪些测试本来就不通过（不要把它们算到 UI 改造里）。
3. Python / PySide6 版本是否与 `pyproject.toml` 一致。

如果 `uv` 不可用，用项目 `.venv`：

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
.\.venv\Scripts\python.exe -m protolink
```

---

## 2. 任务执行顺序

严格按 `tasks.yaml` 的 phase 顺序：

| Phase | 内容 | 任务 |
|---|---|---|
| P0 | 基线冻结 | `P0-01` |
| P1 | 设计系统与壳层 | `P1-01` → `P1-02` → `P1-03` |
| P2 | 页面迁移 | `P2-01` → `P2-02` → `P2-03` → `P2-04` → `P2-05` → `P2-06` → `P2-07` → `P2-08` |
| P3 | 长数据/中文/动效 | `P3-01` → `P3-02` → `P3-03` |
| P4 | 验收与交付 | `P4-01` → `P4-02` → `P4-03` |

同 phase 内只有 `depends_on` 为空或已满足的任务可以并行。  
**不要跳 P1 直接改 panel**；否则会出现 15 套颜色、15 套标题和 15 套状态胶囊。

### 每个任务的执行循环

```
读 tasks.yaml 中该任务
→ 只打开 scope 内文件
→ 先做结构，再做样式，最后做文案
→ 运行 verify 中每一条
→ 启动生产 UI，走该任务涉及的所有页面
→ 截一张暗/亮图（如果是视觉任务）
→ 在任务记录里写：完成/未完成/阻塞/回滚点
→ 进入下一任务
```

任务记录建议放 `design/a-ultimate-v7/worklog.md`，不要写进源码注释。

---

## 3. 生产代码映射

| 层 | 文件 | 改造方式 |
|---|---|---|
| 入口 | `src/protolink/app.py` | 不改；只确认 `protolink` 命令可用 |
| 主窗口 | `src/protolink/ui/main_window.py` | 壳层网格、15 导航、上下文列、Dock |
| 主题 | `src/protolink/ui/theme_qt.py` | 唯一 QSS 来源；dark/light palette |
| 主题回退 | `src/protolink/ui/theme.py` | 保留 `PROTOLINK_LEGACY_STYLE` |
| 模块目录 | `src/protolink/catalog.py` | 不改 page id；只加分组/副标题 |
| 文本 | `src/protolink/ui/text.py` | 集中中文表 |
| 组件 | `src/protolink/ui/widgets/` | 新增 ModuleHeader / MetricStrip / StateChip / FoldPanel / TxConsole |
| 页面 | `src/protolink/ui/*_panel.py` | 逐页迁移，不重写 service |
| 报文 | `src/protolink/ui/packet_console.py` | 保留模型，换壳层 + 虚拟表 |
| 测试 | `tests/` | 只加不删；UI 改动不改变服务契约 |

### 不要改的东西

- `catalog.py` 的 15 个 page id。
- `main_window.py` 里已有的 service 注入、线程/信号连接。
- `theme.py` 的 legacy 回退路径。
- 各 panel 对串口/网络/协议对象的持有方式。
- 现有 `objectName`（先加样式，再改结构；不要一次性重命名）。

---

## 4. 设计基线怎么用

### 打开原型

```powershell
start "C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v7\ProtoLink-v7-终极原型.html"
```

- 左侧 15 模块可点击。
- 顶栏可切暗/亮。
- 串口页有完整收发台；其他可写页面有通用发送台。
- 设置、会话配置是浮层，不占主页面。

### 看全页面图

```powershell
start "C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v7\UI-视觉总览.html"
```

- `shots/` 内是 1440×900 @1.5x 截图。
- `00-contact-sheet.png` 是长图，适合快速比对。
- 生产改造后，生产截图放 `production-shots/`，不要覆盖设计基线。

### 资源

- `resources/tokens.json`：颜色、字号、间距、动效、数据阈值。
- `resources/theme_dark.qss` / `theme_light.qss`：由 `theme_qt.py --out` 生成，生产以 `theme_qt.py` 为准。
- `resources/protolink-v7-ui.css`：原型完整 CSS，用于查组件细节，不直接塞进 Qt。
- `resources/icons.svg`：SVG 雪碧图，生产可转 QIcon 或 QSvgRenderer。
- `resources/zh-CN-terms.csv`：唯一术语表。

---

## 5. 逐页验收动作

每页至少走一遍：

1. 从左侧导航进入。
2. 切暗/亮，确认布局不跳、滚动位置不丢。
3. 切 3 个页签，确认主数据不重建、连接不丢。
4. 展开/收起右侧状态，确认主数据区不被挤坏。
5. 触发一次真实操作：打开串口 / 连接 TCP / 订阅 MQTT / 读寄存器 / 运行规则。
6. 制造一次空态或失败：不接设备、错端口、错 topic、错地址；确认提示中文且可恢复。
7. 缩到 1280×800，确认无横向滚动、按钮不被裁。
8. 如果页面有长列表，滚动到 50 行以上，确认不冻结。

### 页面重点

| 页面 | 重点 |
|---|---|
| 工作台 | 15 模块矩阵可点；不重复监控大盘 |
| 串口 | 接收区主位；HEX/STR/双栏；定时/序列/预设；状态折叠 |
| TCP 客户端 | 双向流；重连；发送台 |
| TCP 服务端 | 客户端列表；广播/单播；背压 |
| UDP | 数据报；端点；丢包 |
| MQTT 客户端 | 消息流；订阅；发布台 |
| MQTT 服务端 | 客户端；主题树；保留消息 |
| Modbus RTU | 寄存器；事务；CRC/异常 |
| Modbus TCP | MBAP/PDU；事务 ID；RTT |
| 寄存器监视 | 点位；趋势；阈值 |
| 自动化规则 | 启停；运行记录；证据 |
| 脚本控制台 | 代码；输出；停止 |
| 报文分析 | 虚拟表；原始字节；筛选 |
| 数据工具 | 转换；校验；错误定位 |
| 网络诊断 | 接口；DNS；探测阶段 |

---

## 6. 中文与“去调试字段”

### 必须删除的可见内容

- “页面状态 正常/空/等待/处理中/异常”样张条。
- `1–5` 状态快捷键。
- 设置里的“状态样张”行。
- “原型示意 / 本轮原型 / 只演示交互 / 示例数据 / DEMO / MOCK / TEMP / DEBUG”。
- 导航里的“数据洞察 / 计划预设”入口。

### 保留的技术词

`TCP`、`UDP`、`MQTT`、`Modbus`、`RTU`、`HEX`、`STR`、`JSON`、`CSV`、`CRC`、`QoS`、`TLS`、`RTT`、`MBAP`、`PDU`、`DTR`、`RTS`、`Unit`、`EX 02`（原始帧内）。

### 译法纪律

- 先改 `text.py`，再改 panel；禁止 15 个 panel 各写一套。
- `Broker` 界面写“服务端”，技术说明可保留 Broker。
- `Fault` = 异常；`Failure` = 失败；`Warning` = 预警。
- 原始帧、JSON、代码编辑器不翻译。

---

## 7. 长数据与长跑

### 必须达到

- 50,000 帧环形缓冲。
- 视图只渲染 8–12 行。
- 批量加载 5,000 条。
- 超过 50k 显示 `降采样 1:10 · 原始证据保留`。
- 24h / 500MB 上限提示，不静默丢。
- 30 分钟连续接收内存增长 < 50MB。

### 实现红线

- 不用 `QTableWidget` 逐行 `setItem`。
- 不在 `paintEvent` 里遍历全部帧。
- 不在每次收帧时重建整个模型。
- 不在表格每行加循环动画。

### 压测方法

```powershell
# 用现有回放/注入能力，或串口模拟器持续发 30 分钟
uv run protolink
# 观察：任务管理器内存、UI 滚动、暂停 5 分钟后恢复、错误计数
```

没有真实设备时，用 `data_tools` 或脚本控制台注入固定帧；不要用假数据写死 UI。

---

## 8. 主题与动效

### 主题

```powershell
uv run python -m protolink.ui.theme_qt --out design/a-ultimate-v7/resources
```

- 生成后对比 `theme_dark.qss` / `theme_light.qss` 是否漂移。
- 生产只改 `theme_qt.py`，不直接手改 QSS。
- 切换主题不重置：滚动位置、展开状态、筛选条件、当前会话。

### 动效

允许：页面 200ms、折叠 180ms、Toast 200ms、主题 180ms、单行高亮 450ms、在线点 1.8s。  
禁止：每行循环、数字滚动、blur、视差、正常数据 shimmer。

### 减少动效

设置项“减少动效”必须真的关闭位移动画；不能只改文案。

---

## 9. 截图与视觉回归

### 设计基线截图

```powershell
node design/a-ultimate-v7/capture-v7.js
node design/a-ultimate-v7/shot-contact.js
```

`capture-v7.js` 必须每次带唯一 query + reload，不能只改 hash；否则会所有页面都截成工作台。

### 生产截图

1. 启动 `uv run protolink`。
2. 用 QTest 或系统截图，按 page id 逐页截。
3. 每页暗/亮各一张；补设置、会话、1280×800。
4. 输出 `production-shots/manifest.json`，字段：`file/page/theme/width/height`。
5. 与设计图逐页对比，记录差异：布局、字号、颜色、间距、状态。

### 视觉验收门

- 1280×800 无横向滚动。
- 125% / 150% / 200% DPI 不重叠。
- 亮色下 hover/selected/error 可区分。
- 暗色下不用纯黑；亮色下不用大面积纯白。
- 每页首屏有可操作数据面，不是四宫格仪表盘。

---

## 10. 测试与打包

```powershell
uv run pytest -q
uv run python -m compileall -q src
uv run protolink
```

- UI 改造不应改变 service 契约；如果测试因 UI 结构失败，优先改测试选择器，不改业务行为。
- 打包按项目现有脚本执行；打包后至少启动一次，走 3 个页面。
- 记录 Python/PySide6/Windows 版本；不要用“在我机器上能跑”当验收。

---

## 11. 回滚

每个任务在 `tasks.yaml` 里都有 `rollback`。实际执行时：

1. 改前 `git diff --stat` 留底。
2. 任务失败且 30 分钟内无法修复：`git checkout -- <scope 文件>`，保留设计资源。
3. 不要回滚整个 phase；只回滚当前任务。
4. 回滚后在 `worklog.md` 写：失败现象、已尝试、回滚点、下一步。

---

## 12. 完成定义

- [ ] 15 个模块全部可从导航进入，page id 未变。
- [ ] 15 页暗/亮截图齐全；1280×800 通过。
- [ ] 所有可见业务标签中文；白名单技术词保留。
- [ ] 串口完整收发台；TCP/UDP/MQTT 均有共享发送台。
- [ ] 右侧状态可折叠；主数据区不被挤坏。
- [ ] 50k 帧/30 分钟长跑不冻结；降采样与计数正确。
- [ ] 主题切换不重置视图；减少动效生效。
- [ ] `uv run pytest -q` 通过；`uv run protolink` 无 traceback。
- [ ] 交付包含 README / DESIGN_SPEC / WORKFLOW / tasks.yaml / 资源 / 截图。

---

## 13. 发布（可选）

设计母版是单文件 HTML，可按 `html` 技能发布到 doubao-html。发布前：

1. 确认 HTML 内无本地绝对路径依赖。
2. 重新跑 `node --check` 与浏览器 console error 检查。
3. 记录 app_id / online_url；不要覆盖 v6 应用，除非明确要保留同一链接。
4. 发布是异步的，必须看到 `finished` 才算完成。
