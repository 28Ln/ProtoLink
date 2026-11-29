# ProtoLink v9 · 串口终极版交付包

状态：设计包完成；串口页生产改造 **18/18（17 已完成 + 1 模拟完成 P6-02）**；P7 的其余 14 页统一改造 **19/19（19 项全部完成；全产品 15 页均已迁移到 A/B/C/D 母版）**；已封板入库（tag `v9-sealed-a`）。
日期：2026-11-29（2026-11-30 封板轮同步）。
设计基线：v8 串口极致版（`design/a-ultimate-v8/`）。

## 先看什么

1. 打开 `ProtoLink-v9-串口终极版.html`：可交互设计稿，默认落在串口页。
2. 打开 `UI-视觉总览.html`：11 张验收图的索引，按暗/亮筛选。
3. 读 `DESIGN_SPEC.md`：布局、token、组件、长跑、状态、动效、验收。
4. 执行改造时读 `WORKFLOW.md` 与 `tasks.yaml`；启动 agent 用 `AUTORUN_PROMPT.md`。
5. 发给 Claude Code 时用 `CLAUDE_CODE_PROMPT.md`；执行期进度看 `EXECUTION_PROGRESS.md`。
6. 其余 14 页的统一改造看 `P7-14PAGES-PLAN.md`、`p7-tasks.yaml`、`P7-EXECUTION_PROGRESS.md`；先看 `p7-pages/P7-PAGE-GRAMMAR.md` 和 `p7-pages/P7-页面母版.html`。交给 Claude Code 时粘贴 `P7-CLAUDE_CODE_PROMPT.md`。

## 文件索引

| 路径 | 内容 |
|---|---|
| `ProtoLink-v9-串口终极版.html` | 单文件可交互设计稿；默认串口页 |
| `UI-视觉总览.html` | 截图索引页 |
| `DESIGN_SPEC.md` | 完整设计规范与生产差距 |
| `WORKFLOW.md` | 可直接执行的改造流程、命令、验收 |
| `tasks.yaml` | 18 个任务、依赖、scope、verify、rollback |
| `AUTORUN_PROMPT.md` | 给执行 agent 的启动提示 |
| `CLAUDE_CODE_PROMPT.md` | 可直接粘贴给 Claude Code 的 100% 执行提示 |
| `EXECUTION_PROGRESS.md` | 串口页 18 项任务的详细进度板；执行时逐项更新 |
| `P7-14PAGES-PLAN.md` | 其余 14 页的差距矩阵、四套页面母版与施工顺序 |
| `p7-tasks.yaml` | P7 的 19 项任务、依赖、scope、verify、rollback |
| `P7-EXECUTION_PROGRESS.md` | P7 19 项任务的进度板；当前 19/19 |
| `P7-CLAUDE_CODE_PROMPT.md` | 直接粘贴给 Claude Code 的 P7 全量执行提示（3/19 → 19/19） |
| `p7-baseline/` | 14 页旧 UI 基线：42 张截图、入口清单、manifest |
| `p7-production-shots/` | P7 生产截图：14 页 × 1440 暗/亮 + 1280 暗（42 张）+ `states/` 8 张五态 + `manifest.json` |
| `p7-pages/P7-页面母版.html` | 单文件四套母版：A 总览 / B 传输 / C 协议 / D 工具，暗/亮与 1440/1280 |
| `p7-pages/P7-PAGE-GRAMMAR.md` | 四套页面语法、五态、共享原语与 14 页映射 |
| `p7-pages/shots/` | 12 张母版设计截图 + manifest；不是生产截图 |
| `worklog.md` | 实际进度记录（逐任务已完成/模拟完成） |
| `simulation-ledger.md` | 所有模拟项（外部条件）与残余风险 |
| `production-shots/` | **生产版** 1440/1280 暗/亮、配置、抽屉、暂停、压力截图（10 张） |
| `production-shots/manifest.json` | 生产截图元数据（page/theme/state/size/evidence） |
| `baseline/` | P0 冻结基线：git/pytest/compileall/基线截图/production.diff |
| `shots/` | 主界面、配置、序列、文件、暂停、压力截图 |
| `shots/manifest.json` | 截图元数据 |
| `resources/tokens.json` | 双主题 / 布局 / 动效 / 长跑 token |
| `resources/protolink-v9-ui.css` | 设计稿完整 CSS，仅供参考 |
| `resources/serial-v9.css` | 串口组件 CSS delta |
| `resources/theme_dark.qss`、`theme_light.qss` | 生产 QSS 基线；生产由 theme_qt.py 生成 |
| `resources/icons.svg` | 线性图标库 |
| `resources/zh-CN-terms.csv` | 中文术语与保留策略 |

## 当前进度（只写实际）

- 设计稿：已完成，默认串口页，暗/亮与 1440/1280 已截图。
- 资源：已完成，token/CSS/QSS/图标/术语/截图齐。
- 任务清单：已完成，18 项，P0–P6，依赖和 verify 已写。
- **生产改造：18/18 完成（17 已完成 + 1 模拟完成 = P6-02 加速长跑）。**
- 生产基线：`403 passed` → 改造后 **`454 passed`**；`compileall` OK；QSS 0 告警。
- 生产截图：`production-shots/` 10 张，`manifest.json` 完整。
- P7：**19/19 = 100%**。P7-01 基线截图、P7-02 四套母版、P7-03 共享原语（当时全量 `463 passed`），P7-04 起逐页接入至 P7-19 交付，14 页全部迁移完成。
- **当前全量测试基线以 `docs/STATUS.md` 为准（封板轮 464 passed）。**
- 工作区：封板轮已提交并打 tag `v9-sealed-a`（旧世代截图由 `.gitignore` 覆盖，不入库）。

## 打开方式

```powershell
# 设计稿
Start-Process 'C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v9\ProtoLink-v9-串口终极版.html'
# 生产截图索引（用系统图片查看器逐张打开）
Start-Process 'C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v9\production-shots'
```

## 交付方式（生产）

- 生产入口：`.\.venv\Scripts\python.exe -m protolink.app`（PySide6 6.8 / Python 3.13）。
- 主题：`theme_qt.py` 为唯一生成源；`PROTOLINK_LEGACY_STYLE=1` 回退旧样式；`PROTOLINK_THEME=dark|light`。
- 减少动效：标题栏“动效 开/关”或命令面板“切换减少动效”，或 `PROTOLINK_REDUCED_MOTION=1`。
- 生产截图：`.\.venv\Scripts\python.exe scripts\capture_serial_studio.py` → `production-shots/`。
- 长跑回归：`.\.venv\Scripts\python.exe scripts\stress_serial_ui.py`（加速模拟，标 SIMULATED_LONGRUN）。

## 设计要点

- 串口页四行：模块头 / 链路条 30px / 工作区 1fr / 报文台 34px。
- 主列接收流 + 发送台 224/198；右栏 300/278；页面不横向溢出。
- 接收表 50k 环形、10/7 行窗口；`窗口 10 / 18,240`、`降采样 1:10`、`丢弃 0`。
- 发送台双栏双向同步；最终字节预览；定时/序列/文件/预设。
- 配置 680px 3 列 12 字段；DTR/RTS 实际电平。
- 暗/亮同结构；黄铜 accent 只用于焦点/选中/主动作。
- 暂停与缓冲压力都是内联提示，说明边界，不伪装成异常。

## 复跑与回归

从 `P0-01` 开始；不要跳过基线。生产入口：

```powershell
Set-Location -LiteralPath 'C:\Users\Administrator\Desktop\ProtoLink'
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
```

详细见 `WORKFLOW.md`；任务见 `tasks.yaml`。
