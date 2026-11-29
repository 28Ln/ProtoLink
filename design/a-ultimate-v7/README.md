# ProtoLink v7 · 终极 UI 基线

> 15 个生产模块 · 中文界面 · 暗/亮双主题 · 可折叠状态 · 长数据友好  
> 版本 7.0 · 2026-11-28 · 设计基线，不是生产已改造版本。

---

## 这是什么

这是 ProtoLink 生产 UI 改造的**设计母版 + 资源包 + 可执行任务清单**。  
目标不是再做一版“好看的 demo”，而是给 `src/protolink/ui/` 的 PySide6 改造提供可直接对照的最终视觉、交互、文案和验收基线。

**当前状态**

- 已完成：v7 HTML 原型（15 模块 / 双主题 / 中文映射 / 通用发送台 / 折叠状态 / 动效）。
- 已完成：35 张截图（15 页 × 暗亮 + 设置/会话浮层 + 1280 窄屏）、全页面总览图。
- 已完成：token、双主题 QSS、完整 CSS、SVG 图标、中文术语表。
- 已完成：设计规范、改造工作流、18 个可执行任务。
- 已完成生产 P0/P1：基线冻结、token/QSS、44px 顶栏/192px 侧栏/390px 上下文壳层、15 模块分组导航、PageHeader/MetricStrip/FoldPanel 原语；`391 passed`。
- 未完成：生产 15 个页面尚未迁移到 v7（P2 0/15）；截图仍来自设计原型，不是生产 UI。
- 未完成：P3 长数据/中文替换、P4 生产截图与打包回归。
- 已发布：v7 设计基线 `app_17jxybjs2ce`，release `7713187666140957892` finished。
- 阻塞：无。

---

## 快速打开

```powershell
# 交互原型
start "C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v7\ProtoLink-v7-终极原型.html"

# 全页面截图总览
start "C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v7\UI-视觉总览.html"

# 总览长图
start "C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v7\shots\00-contact-sheet.png"
```

原型支持：

- 左侧 15 模块导航。
- 顶栏暗/亮切换。
- 串口完整收发台（HEX/STR/双栏、时间戳、暂停、查找、清屏、保存、定时、序列、预设、状态折叠）。
- TCP / UDP / MQTT / Modbus 等页面的通用发送台。
- 设置、会话配置浮层。
- 1280×800 窄屏回归。

---

## 文件索引

| 路径 | 用途 |
|---|---|
| `ProtoLink-v7-终极原型.html` | 可交互设计母版，约 310KB，单文件 |
| `UI-视觉总览.html` | 全页面截图总览（暗/亮 + 浮层 + 窄屏） |
| `shots/` | 35 张截图 + `manifest.json` + `00-contact-sheet.png` |
| `DESIGN_SPEC.md` | 信息架构、壳层、组件、长数据、主题、动效、中文、验收 |
| `WORKFLOW.md` | 改造执行顺序、逐页动作、测试、回滚、发布 |
| `tasks.yaml` | 18 个任务，含 scope / depends_on / acceptance / verify / rollback |
| `AUTORUN_PROMPT.md` | 可直接交给执行代理的自主改造提示词 |
| `resources/tokens.json` | 颜色、字体、间距、栅格、动效、数据阈值 |
| `resources/theme_dark.qss` | 暗色 QSS（由生产 `theme_qt.py` 生成） |
| `resources/theme_light.qss` | 亮色 QSS（同上） |
| `resources/protolink-v7-ui.css` | 原型完整 CSS，查组件细节用 |
| `resources/icons.svg` | SVG 图标雪碧图 |
| `resources/zh-CN-terms.csv` | 中英文术语表，迁移前先落字符串表 |
| `capture-v7.js` | 重新生成设计截图 |
| `shot-contact.js` | 重新生成总览长图 |

---

## 18 个任务怎么跑

```powershell
cd C:\Users\Administrator\Desktop\ProtoLink
uv sync --extra ui --extra dev
uv run pytest -q
```

然后按 `tasks.yaml` 的 phase 顺序执行：

1. **P0** 基线冻结。
2. **P1** token/QSS → 壳层/15 导航 → 页面原语。
3. **P2** 共享发送台 → 串口 → TCP/UDP → MQTT → Modbus → 自动化/脚本 → 报文/工具 → 工作台。
4. **P3** 中文替换 → 长数据/虚拟表 → 动效/DPI/键盘。
5. **P4** 生产截图 → 打包/长跑 → 交付。

每个任务只改 `scope` 内文件，跑完 `verify` 再进下一个。  
不要跳 P1 直接改 panel，否则会出现 15 套颜色和 15 套标题。

---

## 设计约束（必须守住）

- 保留 15 个 catalog 模块，不删除 page id。
- 不用 v3 的“4 工作面替代 15 模块”。
- 不新增“数据洞察 / 计划预设”独立页面。
- 不显示状态样张条、`1–5` 快捷键、“状态样张”设置。
- 工具合并只允许导航分组，不合并 `data_tools` / `network_tools` 页面。
- 技术缩写可保留：`TCP`、`UDP`、`MQTT`、`Modbus`、`RTU`、`HEX`、`CRC`、`QoS`、`TLS`、`MBAP`、`PDU`。
- 不用阴影、渐变、玻璃拟态；圆角 2–3px；黄铜色只用于主操作/选中态。
- 暗色 `#090C0F`，亮色 `#F3F0E8`；一套 QSS + 两组 token。

---

## 生产改造入口

| 层 | 文件 |
|---|---|
| 主窗口/壳层 | `src/protolink/ui/main_window.py` |
| 主题 | `src/protolink/ui/theme_qt.py`、`theme.py` |
| 模块目录 | `src/protolink/catalog.py` |
| 文本 | `src/protolink/ui/text.py` |
| 页面 | `src/protolink/ui/*_panel.py` |
| 入口 | `protolink.app:main`（`uv run protolink`） |

**不要改**：`catalog.py` 的 page id、`main_window.py` 的 service 注入、panel 对链路对象的持有方式、现有 `objectName`。

---

## 重新生成截图

```powershell
node design/a-ultimate-v7/capture-v7.js
node design/a-ultimate-v7/shot-contact.js
```

注意：`capture-v7.js` 每次必须带唯一 query 并 `reload`；只改 hash 会把所有页面截成工作台。

---

## 发布

v7 已发布为独立设计基线应用：

- `app_id`：`app_17jxybjs2ce`
- release：`7713187666140957892`，状态 `finished`
- 入口文件：`ProtoLink-v7-终极原型.html`

v6 在线应用（历史参考）：`app_17jxxtfp1wq`  
后续改动若覆盖 v7，带 `--app-id app_17jxybjs2ce` 重发即可；不要覆盖 v6。

---

## 下一步

`P0/P1` 已执行完。下一步从 `P2-01` 共享发送台开始，随后迁移串口页。  
如果只做设计评审，先看 `UI-视觉总览.html` 和 `DESIGN_SPEC.md`，不用改生产代码。
