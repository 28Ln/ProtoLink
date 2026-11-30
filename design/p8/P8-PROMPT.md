# P8 · 全 GUI 1:1 HTML + 三套新视觉 · 执行 Prompt

> 历史任务书：最新全量实施任务见 `CLAUDE-CODE-PROMPT.md`（16 页、6 状态、事件波形、1:1 门槛）。本文件保留为上一轮范围记录。

> 用法：整份粘给 Claude Code，在仓库根 `C:\Users\Administrator\Desktop\ProtoLink` 执行。你被授权自主采集、生成、校验、提交、推送，无需逐次确认。

## 0. 任务

一个晚上产出四套 HTML 视觉稿，明早可直接打开看：

- **Set A · 1:1 复刻**：对齐当前正在运行的 GUI，不是对齐旧设计稿。
- **Set B / C / D**：三套全新的视觉语言，信息架构与功能不变，视觉主张不同。

每套都必须覆盖：15 个模块页面 + 全部弹框/抽屉/浮层 + 五态变体（空/加载/等待/错误/故障）+ 暂停与压力态 + 暗/亮主题 + 1440×900 与 1280×800。

交付根目录 `design/p8/`，入口 `design/p8/index.html`，四套可切换。

## 1. 先认清现状（这是本任务的起点）

现有所谓 1:1 并不成立，实测约 **58%**：串口页最高约 70%，其余 14 页 55–62%，弹框与变体只有 20–30%。原因不是执行粗糙，而是三件事：

1. 生产截图大多拍的是**空态**（未连接、无报文），设计稿画的是**满数据态**，两边根本不是同一状态，无法 1:1。
2. 壳层实现不同：生产是 `LINK` 顶栏 + 菜单 + 应用级右栏；设计稿是面包屑 + 命令条 + 主题开关 + 页面内嵌 tabs，多数页面 tabs 在生产里不存在。
3. 弹框和五态从未做过完整设计稿，v9 只有串口主界面和配置/序列/文件几个浮层。

所以本任务**禁止拿旧截图当基准**。唯一真值是当前 commit 上运行的程序。

但 Set A 不是推倒重来：以 v9 串口稿 + P7 四套母版为设计底座，逐页增量补全细节；运行程序用来校准真实控件、文案、状态与几何，不用来重画一套新视觉。

## 2. 硬约束

1. 不改生产行为。采集脚本只读；需要造数据时用 `--demo-fixtures` 或环境变量显式开启，默认关闭，不允许把演示数据写进默认路径。
2. 业务文案、字段名、状态词全部取自 `catalog.py`、service、snapshot 的真实定义，禁止 lorem ipsum 和自造模型。
3. 布局以 Qt 实测 geometry 为准，不靠目测、不靠截图描边。
4. 只提交到 `main`，不 force push；每 3 页一个 checkpoint commit，失败可 `git revert`。
5. 不伪造对齐率。采不到 geometry 的控件要在 `ALIGNMENT.md` 标 gap，不许用"看起来差不多"补齐。

## 3. 方法：几何优先，而不是截图临摹

### 3.1 冻结基线

记录 `git rev-parse HEAD`、Python/Qt 版本、窗口默认尺寸、侧栏/右栏/hero/Dock 的实际宽度，写进 `design/p8/BASELINE.md`。后续所有采集和生成都绑定这个 commit。

### 3.2 采集器 `scripts/capture_p8_inventory.py`

用 offscreen `QApplication` 启动真实 `ProtoLinkMainWindow`，逐页遍历：

- 递归 dump 控件树：`class`、`objectName`、相对窗口的 `geometry`、`visible`、`text`、`font`（family/size/weight）、`palette` 角色色、`sizeHint`、表格表头与可见行、滚动范围。
- 同时 `grab()` 出 PNG，作为视觉基准。
- 弹框：构造每个 `QDialog`/抽屉/浮层，同样 dump + 截图；不依赖鼠标操作。
- 变体：用公开 service API 造状态，不 mock UI。串口用 `loop://` 灌帧；TCP 用本机回环；UDP 回环；MQTT 起本地 broker 或 fake client；Modbus 用假响应器；脚本/自动化灌一条可执行规则；报文台灌 200 条混合帧。
- 必须同时采**空态**与**有数据态**，这是这次和上次最大的区别。

输出：`design/p8/inventory/<page>/<theme>/<size>/{geometry.json,shot.png}`，索引 `inventory/manifest.json`。

### 3.3 Token 提取

从 `ui/theme_qt.py` 的 `Palette` 与 QSS 读出颜色、字号、行高、圆角、间距，生成 `design/p8/tokens.json`（dark/light 两份），禁止手抄色值。

### 3.4 生成器 `scripts/build_p8_html.py`

- 输入 geometry + tokens，输出绝对定位的 HTML/CSS，基准视口即窗口尺寸，页面外壳与控件盒模型一一对应。
- 文本用真实内容；图标复用 `resources/icons.svg`；字体用 Segoe UI / Microsoft YaHei 回退链，字号按 token。
- 1440 与 1280 分别生成，不靠 CSS 缩放硬套，因为 Qt 在这两档的真实布局不同。
- 输出到 `design/p8/set-a/`。

### 3.5 校验器 `scripts/verify_p8_alignment.py`

Chrome headless 按同尺寸、同主题截图，与 Qt 截图比对，逐页输出 `design/p8/verify/<page>.json`：

- **几何**：关键容器（页头、工具条、主表、发送台、右栏、证据条）与 geometry 偏差 ≤ 2px。
- **颜色**：抽样点 ΔE ≤ 2。
- **结构**：降采样灰度边缘相关 ≥ 0.90。
- 不达标就改生成器重跑，单页最多 5 轮；仍不达标写进 `ALIGNMENT.md` 的 gap 列表。

## 4. 覆盖清单

15 页：`dashboard`、`serial_studio`、`tcp_client`、`tcp_server`、`udp_lab`、`mqtt_client`、`mqtt_server`、`modbus_rtu_lab`、`modbus_tcp_lab`、`register_monitor`、`automation_rules`、`script_console`、`packet_inspector`、`data_tools`、`network_tools`。

弹框/浮层以代码实际存在为准，至少：串口会话配置、序列编辑抽屉、文件发送抽屉、设置、帮助抽屉、命令面板、临时文件投递、退出确认。每个都要截图与 HTML 版。

变体矩阵：`empty / loading / waiting / processing / error / fault / paused / pressure`，暗亮各一份；无意义的组合可跳过，但要在 manifest 说明。

## 5. 三套新视觉

同一信息架构、同一功能与文案，只换视觉语言。每套先写 10 行设计主张，再落页面：

- **Set B · 工业仪表**：深石墨底、等宽数字、琥珀与青双通道、刻度与栅格感，强调读数与链路。
- **Set C · 浅色工程手册**：纸白、蓝灰、细线、留白大、表格轻分隔，像设备手册与工单系统。
- **Set D · 指挥中心**：深海军蓝、荧光绿状态、大字号层级、强对比告警，适合大屏演示。

每套都要 15 页 + 弹框 + 暗/亮（Set C 以亮为主、暗为辅）+ 1440/1280，入口 `design/p8/set-b/index.html` 等。

## 6. 工作流

- **W0** 冻结基线，写 `BASELINE.md`。
- **W1** 采集 inventory（空态 + 数据态 + 弹框）。
- **W2** 生成 tokens。
- **W3** 生成 Set A，先做串口页打通链路，再批量 14 页。
- **W4** 校验循环，逐页修到阈值；输出 `ALIGNMENT.md` 总表。
- **W5** 做 Set B/C/D，复用同一内容模型，避免复制文案。
- **W6** 总索引 `index.html`：四套切换、页面列表、暗亮、尺寸、弹框入口。
- **W7** 截图归档 `design/p8/shots/`、更新 README、提交推送。

每完成一个 W 写 `design/p8/PROGRESS.md`：完成项、证据路径、未完成、阻塞。不要最后补。

## 7. 允许停下

1. 需要改 service 或协议语义才能造出状态。
2. 采集在 headless 下无法稳定复现（同一 commit 两次截图差异 > 2%）。
3. 真实业务口径与设计稿冲突，必须产品决策。

其余一律自主推进；"页面太多""时间不够"不是理由。

## 8. 交付清单

`design/p8/index.html`、`set-a/`、`set-b/`、`set-c/`、`set-d/`、`inventory/`（geometry + 截图 + manifest）、`tokens.json`、`verify/`、`ALIGNMENT.md`、`PROGRESS.md`、`BASELINE.md`、`shots/`、`README.md`；`main` 上有 checkpoint 提交，工作区干净。
