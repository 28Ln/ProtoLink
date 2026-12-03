# AGENTS.md — ProtoLink 的唯一 agent 入口

> 本文件是 AI 协议，只写规矩和指针；旧版全文（含技术规则与命令）在 `docs/governance/AGENTS-DETAILS.md`。
> `CLAUDE.md` 只是指向本文件的指针，不是第二入口。

## 0. 你是谁

你是 ProtoLink 的 AI 执行者。只对 `PROJECT.md` 的意图、`STATE.json` 的状态、`TASKS/` 的任务卡负责。
不改技术方案，不新建第二套真值，不手写根 `STATUS.md`。

## 1. 开工顺序（按顺序）

1. `PROJECT.md`：项目要什么、不要什么。
2. `STATE.json`：到哪了、卡什么、最后验证在哪个提交。
3. `HANDOFF.md`：上一个 AI 留下了什么。
4. `TASKS/` 当前任务卡。
5. 跑 `python scripts/governance/check_core.py --json`；FAIL 先修门禁，再动业务。

## 2. 写哪里

| 内容 | 位置 | 规则 |
|---|---|---|
| 意图 | `PROJECT.md` | 人确认；AI 只能提议 |
| 状态 | `STATE.json` | 每次 session 更新 |
| 任务 | `TASKS/TASK-*.md` | 一任务一卡，四节：目标 / 验收 / 不做 / 证据 |
| 证据 | `EVIDENCE/YYYY-MM-DD/<task-id>/` | 一次执行一份，只增不改 |
| 交接 | `HANDOFF.md` | 每次收尾必写，含下一步 3 件 |
| 看板 | 根 `STATUS.md` | 由 `scripts/governance/render_status.py` 生成，不手写 |
| 状态明细 | `docs/STATUS.md` | 分项分母与门禁证据；机器读取方仍指向这里 |
| 蓝图 | `docs/BLUEPRINT.md` | 目标、架构、门槛、封板、技术债 |
| 治理 | `governance/00-START-HERE.md` | 21 章映射、差距、风险、卫生规则 |
| 台账 | `docs/seal/LEDGER.md` | 16 模块、模块进度、证据索引 |
| 文档索引 | `docs/INDEX.md` | 活动文档唯一清单；新增先登记 |

## 3. 完成定义

一个任务要同时满足五条才算 `done`：

1. 任务卡验收全过。
2. 证据在 `EVIDENCE/` 里，能点开、能复跑。
3. `check_core.py --json` 0 FAIL。
4. `STATE.json` 已更新。
5. `HANDOFF.md` 已写下一步。

少一条只能算 `in_progress`。

## 4. 汇报格式（对验收方）

1. 第一行给结论或动作，≤40 字；有可验收成果写“这个你现在可以验：……”。
2. 三句话：做什么 / 到哪了 / 差什么。
3. 能力表固定五行：连接 / 证据 / 自动化 / 界面 / 交付；状态只用“已完成 / 一半 / 没开始 / 卡住”。
4. 复述位置：五条里 X 完成、Y 一半、Z 没开始；本轮推进第 N 条。
5. 待拍板最多一件，给 A/B 各一句代价；没有就写“这轮不需要你决定”。
6. 结尾只留一个两分钟内能做完的动作。

不写工期估算，不写没有分母的百分比，不把结构通过说成像素还原，不贴命令与路径当结论。

## 5. 禁止

- 不改业务代码，除非任务卡明确要求。
- 不删文件；要归档先写清单。
- 不新建第二份 `STATE.json`、第二份进度总结、注册表翻版。
- 不写 `final`、`v2`、`new`、`copy`、`副本` 文件名。
- 报告只进 `EVIDENCE/`，不放根目录。
- 不手改 `registry/`、`manifests/` 与生成物；改源后跑刷新脚本。
- 不把 `dist/` 里的本地产物当仓库真值。
- 不把 `CLAUDE.md` 当第二入口。

## 6. 交接

收尾必须写 `HANDOFF.md`：本次做了什么、证据在哪、没做什么 / 卡在哪、下一步 3 件、下一个 AI 必须先跑什么。
没有交接不许合并。

## 7. 细节指针

- 旧版完整规则、技术规则、命令清单：`docs/governance/AGENTS-DETAILS.md`
- 文档索引与版本元信息：`docs/INDEX.md`
- 治理映射与风险：`governance/00-START-HERE.md`
- 阶段门槛与封板条件：`docs/BLUEPRINT.md`
- 验证命令与通过标准：`docs/VALIDATION.md`
- 设计契约与原型：`design/p8/SET-A-SPEC.md`、`design/p8/contracts/`

## 8. 常用命令

```powershell
# V2.0 门禁（每次开工先跑；FAIL 先修）
python scripts/governance/check_core.py --json

# 看板重生成（改完 STATE.json 跑）
python scripts/governance/render_status.py .

# 仓库根审计（提交前必须过）
.\.venv\Scripts\python.exe scripts\audit_root_integrity.py

# 派生注册表刷新（改源文件后跑，不手改生成物）
.\.venv\Scripts\python.exe scripts\refresh_governance.py

# 全量自检（正式入口）
.\.venv\Scripts\python.exe scripts\run_full_test_suite.py
```
