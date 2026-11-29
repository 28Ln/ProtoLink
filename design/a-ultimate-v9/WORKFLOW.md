# ProtoLink v9 · 串口改造执行流程

这份流程是给执行 agent 或开发者直接用的，不是概念说明。先读 `DESIGN_SPEC.md` 与 `resources/tokens.json`，再按 `tasks.yaml` 的任务顺序执行。

## 0. 硬约束

- 生产根：`C:\Users\Administrator\Desktop\ProtoLink`。
- 解释器：`.\.venv\Scripts\python.exe`（Python 3.13.18）。
- 生产 UI：PySide6 6.8；不新增第二套 UI 框架，不用 QWebEngine 承载页面。
- 保留 15 个 catalog page id；不删除、不改名、不用“4 工作面”替代。
- 工作区当前非干净；**禁止 `git reset` / `git checkout` / `git clean` / 自动 commit**。
- 每个任务只改 `scope` 内文件；不扩面。
- 每个任务完成后必须跑 `verify`；失败就停留修复，不进入下一个任务。
- 设计稿只做视觉/交互基线；生产不直接嵌入 `ProtoLink-v9-串口终极版.html`。
- 不保留可见的 `原型示意 / DEMO / MOCK / TEMP / DEBUG`。

## 1. 预检

在根目录执行并记录到 `worklog.md`：

```powershell
Set-Location -LiteralPath 'C:\Users\Administrator\Desktop\ProtoLink'
git status --short
git log -1 --oneline
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
```

基线事实（2026-11-29 记录，执行前要复核）：

- 分支 `main`，HEAD `032de55 Unify document contract foundations`。
- 工作区非干净；有未验收的 P2-02 串口改动。
- 基线测试 `403 passed`（约 69s）。
- `compileall` OK；smoke-check-ok。
- QSS 告警 0；dark/light 哈希已记录在 `DESIGN_SPEC.md` 的上游审计资料中。

如果测试数与基线不同，先停下来说明差异，不要继续叠加 UI 改造。

## 2. 执行顺序

`tasks.yaml` 使用 `protolink-ui-workflow/v1`。按 phase 顺序，phase 内按 `depends_on`。

| Phase | 目标 | 任务 |
|---|---|---|
| P0 | 冻结现状、记录差异、建立截图基线 | P0-01 / P0-02 |
| P1 | token、双主题 QSS、组件原语 | P1-01 / P1-02 |
| P2 | 50k 环形缓冲、虚拟表、帧详情桥接 | P2-01 / P2-02 / P2-03 |
| P3 | 串口四行壳层、右栏、配置弹框 | P3-01 / P3-02 |
| P4 | 发送台、序列、文件、DTR/RTS | P4-01 / P4-02 / P4-03 / P4-04 |
| P5 | 五状态、友好提示、动效与键盘 | P5-01 / P5-02 |
| P6 | 截图、长跑、测试与交付 | P6-01 / P6-02 / P6-03 |

执行原则：

1. 先读任务 `scope` 与 `steps`，确认不碰其他文件。
2. 改完先跑该任务 `verify`；再跑一次相邻测试，避免回归。
3. 通过后把实际改动、测试结果、剩余风险写进 `worklog.md`；状态只能写“已完成 / 未完成 / 阻塞”。
4. 失败时保留现场，不进入下一个任务；需要扩 scope 时先回报，不自行扩。
5. 不在同一文件上并行跑两个任务；P3-01 与 P4-01 都改 `serial_panel.py`，必须串行。

## 3. 每个任务的完成定义

- 代码改动只在 `scope`。
- `verify` 全部通过。
- 不引入第二套颜色/字体/QSS。
- 不新增假数据、示例帧、演示开关。
- 1440 与 1280 至少各有一张暗色截图；涉及弹框的任务补亮色。
- 失败/放弃项有原因和替代方案。

## 4. 长跑与数据验收

P2 与 P6 必须做真实压力验证，不只看截图：

- 50,000 帧灌入，连续滚动 60 秒；UI 不冻结。
- 30 分钟持续接收，每 5 分钟记录内存；增长 < 50MB。
- 暂停 5 分钟再恢复；窗口、计数、原始证据一致。
- 超过 50k：显示 `降采样 1:10 · 原始证据保留`；丢弃计数可解释。
- 24h/500MB 上限：停止新增并提示，不静默覆盖。
- 加载更早 5,000 帧：不阻塞新帧；滚动位置不跳。
- 导出 10,000 帧：不阻塞 UI；JSONL 字段完整。

## 5. 视觉验收

设计稿：

```powershell
Start-Process 'C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v9\ProtoLink-v9-串口终极版.html'
```

生产截图：

```powershell
Set-Location -LiteralPath 'C:\Users\Administrator\Desktop\ProtoLink'
.\.venv\Scripts\python.exe scripts\capture_serial_studio.py
```

注意：现有脚本输出到 `design/a-ultimate-v7/after-p2-02/screenshots`；执行 P6-01 时应改为 `design/a-ultimate-v9/production-shots/`，不要覆盖历史截图。

对比顺序：

1. 1440×900 暗色 → 亮色。
2. 1280×800 暗色 → 亮色。
3. 配置弹框、序列抽屉、文件抽屉。
4. 暂停、压力提示、异常隔离。
5. 行选中与帧详情联动。

不通过项必须写进 `worklog.md`，不能以“设计稿就是这样”解释生产裁切。

## 6. 主题与 QSS

```powershell
.\.venv\Scripts\python.exe -m protolink.ui.theme_qt --out design/a-ultimate-v9/resources
.\.venv\Scripts\python.exe -m compileall -q src
.\.venv\Scripts\python.exe -m pytest -q tests\test_ui_main_window.py tests\test_ui_serial_panel.py
```

要求：

- 暗/亮各生成一次；0 条 QSS 告警。
- 切换主题不重建页面、不清空接收缓冲、不丢选择。
- 不在 panel 内硬编码颜色；不在 `theme_qt.py` 之外维护第二套 QSS。
- `PROTOLINK_LEGACY_STYLE=1` 仍可启动旧样式作为回退。

## 7. 失败与回滚

- 任务失败：保留当前 diff，记录失败命令与输出，修好再继续。
- 视觉失败：只回滚该任务的 UI 文件，不回滚数据层已完成任务。
- 数据层失败：保留旧 `ReceiveLogView` 路径，按任务 `rollback` 切回；不要删除旧文件。
- 阻塞：如果 P2-01 的 50k 模型无法在现有 service 上成立，先停下来说明，不把 2000 帧包装成 50k。
- 禁止用 `git reset --hard` 解决冲突。

## 8. 交付

P6-03 完成后，交付：

- `design/a-ultimate-v9/` 设计稿、资源、截图、规范、workflow、tasks。
- `design/a-ultimate-v9/production-shots/` 生产截图与 `manifest.json`。
- `worklog.md`：每个任务的实际状态、测试结果、阻塞与下一步。
- 一份 `git diff --stat` 和未提交文件清单；不自动 commit。

## 9. 快速命令表

```powershell
# 测试
.\.venv\Scripts\python.exe -m pytest -q

# 编译
.\.venv\Scripts\python.exe -m compileall -q src

# 单页测试
.\.venv\Scripts\python.exe -m pytest -q tests\test_ui_serial_panel.py tests\test_ui_receive_log.py tests\test_ui_tx_console.py tests\test_ui_serial_context.py

# QSS
.\.venv\Scripts\python.exe -m protolink.ui.theme_qt --out design\a-ultimate-v9\resources

# 生产截图
.\.venv\Scripts\python.exe scripts\capture_serial_studio.py
```
