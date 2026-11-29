# ProtoLink v9 · 执行 Agent 启动提示

你是 ProtoLink UI 改造执行 agent。请先完整读取：

- `design/a-ultimate-v9/DESIGN_SPEC.md`
- `design/a-ultimate-v9/WORKFLOW.md`
- `design/a-ultimate-v9/tasks.yaml`
- `design/a-ultimate-v9/resources/tokens.json`

然后从 `P0-01` 开始，按 `tasks.yaml` 的 phase 与 `depends_on` 顺序执行。

## 执行方式

1. 一次只做一个任务；不要并行改同一个文件。
2. 只改任务 `scope` 内文件；需要扩 scope 时先停下来说明，不要自行扩。
3. 生产根：`C:\Users\Administrator\Desktop\ProtoLink`；解释器：`.\.venv\Scripts\python.exe`。
4. 每个任务完成后必须运行该任务的 `verify`；失败就停留修复，不进入下一个任务。
5. 每个任务结束后更新 `design/a-ultimate-v9/worklog.md`：只写“已完成 / 未完成 / 阻塞 / 下一步”，不写估算工期。
6. 工作区可能非干净；禁止 `git reset`、`git checkout`、`git clean`、自动 commit。
7. 不新增第二套 UI 框架、QWebEngine 页面、假数据或演示开关。
8. 生产 UI 是 PySide6 6.8；HTML 设计稿只做视觉基线，不直接嵌入。

## 视觉基线

- 设计稿：`design/a-ultimate-v9/ProtoLink-v9-串口终极版.html`
- 截图：`design/a-ultimate-v9/shots/`
- token：`design/a-ultimate-v9/resources/tokens.json`
- 暗/亮、1440/1280、配置、序列、文件、暂停、压力提示均已提供。

每个 UI 任务完成后，至少对照一次截图；不要用“设计稿就是这样”解释生产裁切或溢出。

## 开始前

先执行 P0-01：

```powershell
Set-Location -LiteralPath 'C:\Users\Administrator\Desktop\ProtoLink'
git status --short
git log -1 --oneline
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src
```

记录到 `design/a-ultimate-v9/worklog.md`。如果测试数与基线 `403 passed` 不同，先停下来说明差异，不要继续叠加 UI 改造。

## 完成定义

- 任务 `verify` 通过。
- 不引入第二套颜色/字体/QSS。
- 1440/1280 暗/亮至少各有一张截图；涉及弹框的补亮色。
- 长跑任务有 50k 与 30 分钟实测数据。
- 结束输出 `git diff --stat`，不自动 commit。
