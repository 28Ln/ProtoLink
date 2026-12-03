# V2.0-Core 迁移报告 — ProtoLink

- 日期：2026-12-03
- 基线提交：`c6d297d9788ce4bb334e232c6156abb45d36e33e`（本次改动未提交、未推送）
- 任务卡：`TASKS/TASK-0001-v2-core.md`

## 1. 迁移前 → 迁移后

| 项 | 迁移前 | 迁移后 |
|---|---|---|
| `AGENTS.md` | 309 行，汇报格式 + 技术规则 + 命令全在里面 | 100 行；旧版全文移入 `docs/governance/AGENTS-DETAILS.md` |
| `CLAUDE.md` | 98 字节指针 | 未动（仍是 98 字节指针） |
| 状态 | 只有 `docs/STATUS.md` | `STATE.json`（机器）+ 根 `STATUS.md`（生成）+ `docs/STATUS.md`（明细） |
| 任务 | 根 `TASKS.md` 5 行指针 | `TASKS/`（README + TASK-0001），根 `TASKS.md` 缩成 3 行 legacy 指针 |
| 证据 | 无 `EVIDENCE/` | `EVIDENCE/README.md` + `EVIDENCE/2026-12-03/v2-core/` |
| 交接 | `docs/HANDOFF.md` 单文件 | 根 `HANDOFF.md`；`docs/HANDOFF.md` 3 行指针 |
| 门禁 | 无 V2.0 门禁 | `scripts/governance/check_core.py` + `render_status.py`，CI 增加一步 |
| `docs/` | 13 份 | 14 份（新增 `governance/AGENTS-DETAILS.md`） |
| `scripts/` | 27 个平铺 + 0 子目录 | 27 个平铺 + `scripts/governance/` 2 个固定脚本（原脚本一个没动） |
| 业务代码 | — | 零改动：`src/`、`tests/`、`design/` 均无 diff |

## 2. 新增 / 修改清单

**新增**

- `PROJECT.md`、`STATE.json`、根 `STATUS.md`、根 `HANDOFF.md`
- `TASKS/README.md`、`TASKS/TASK-0001-v2-core.md`
- `EVIDENCE/README.md`、`EVIDENCE/2026-12-03/v2-core/`（本报告、`00-audit.md`、`check-core.json`、`full-suite.json`、`git-status.txt`、`git-diff-stat.txt`）
- `docs/governance/AGENTS-DETAILS.md`
- `scripts/governance/check_core.py`、`scripts/governance/render_status.py`

**修改**

- `AGENTS.md`：309 → 100 行，H1 固定，保留开工顺序 / 写哪里 / 完成定义 / 汇报格式 / 禁止 / 交接 / 命令
- `docs/STATUS.md`：加 3 行指针头（当前看板 → 根 `STATUS.md`，机器状态 → `STATE.json`），正文数字表保留
- `docs/HANDOFF.md`：改为 3 行指针
- `TASKS.md`：改为 3 行 legacy 指针（保留 `docs/STATUS.md` 字符串，真值校验依赖它）
- `docs/INDEX.md`：登记 `governance/AGENTS-DETAILS.md`，份数 13 → 14
- `README.md`：文档份数 13 → 14，补 AGENTS-DETAILS 一行
- `.github/workflows/ci.yml`：新增 `V2.0 Core gate` 步骤
- `scripts/audit_root_integrity.py`：根白名单加入 6 个新工件；ROOT-003 统计时把未跟踪文件也计入根目录集合（否则未提交前会误报“缺失”）

## 3. 门禁输出

```text
check_core.py       18 PASS / 2 WARN / 0 FAIL
root audit          23/23 PASS（--allow-dirty：本次未提交）
governance_check    43 PASS / 0 WARN / 0 FAIL
canonical truth     0（通过）
full suite          558 passed / 93 files / 0 failed（337.7s）
```

`check_core.py` 的两条 WARN：

| WARN | 明细 | 处理 |
|---|---|---|
| `root_clutter` | `CLAUDE.md`、`uv.lock`、`workspace/` | `CLAUDE.md` 是协议要求的指针，固定脚本白名单未收录；`uv.lock` 是依赖锁；`workspace/` 在 `.gitignore` 内。属脚本白名单口径，不改固定脚本 |
| `duplicates` | `docs/STATUS.md` | 见下节偏离说明 |

## 4. 与字面要求的一处偏离：`docs/STATUS.md` 没砍成 3 行

要求是“docs/STATUS.md 改成 3 行指针”。实际只加了 3 行指针头，正文保留，原因：

1. `scripts/verify_canonical_truth.py` 硬性要求 `docs/STATUS.md` 里出现 “558 passed”、“16/16 页”、“96/96”，并作为 CI 步骤运行；砍掉即 CI 变红。
2. `scripts/audit_root_integrity.py`（ROOT-011）、`scripts/governance_check.py`（GOV-073）、`scripts/build_ui_progress.py`、`scripts/build_automation_registry.py` 都读它的表格。
3. 要真砍，必须先改造这 5 个读取方，把分项分母搬进 `STATE.json`；这属于 Full 阶段工作量，不在本次“只做 V2.0-Core”的范围。

替代做法：`docs/STATUS.md` 顶部声明“当前看板 = 根 `STATUS.md`、机器状态 = `STATE.json`”，并在 `STATE.json.truth.status_detail` 留指针。两个文件不再各自声称是唯一入口。

## 5. 没做的事（Full 阶段）

- 不搬 `scripts/` 27 个平铺脚本，不建分组。
- 不合并、不删除 `docs/` 现有文档。
- 不改业务代码、不改页面、不重抓截图。
- 不 commit、不 push（按要求）。
- 不改造 `docs/STATUS.md` 的 5 个读取方。
- 不清理根目录 `uv.lock`、`workspace/` 这类 WARN 项。

## 6. 风险

1. **双状态过渡**：`STATE.json` 与 `docs/STATUS.md` 并行期间，`check_core` 会持续报 `duplicates` WARN；`docs/STATUS.md` 一旦与 `STATE.json` 漂移，没有门禁能发现（现有门禁只校验它的数字，不校验与 STATE 一致）。
2. **未提交状态**：根审计的 ROOT-001/002 在干净树上才严格通过；本次按“不 commit”留脏树，严格模式必失败，`--allow-dirty` 才是 23/23。
3. **CI 尚未实跑**：新增步骤只在本地验证过命令，远端未跑。
4. **`AGENTS-DETAILS.md` 是旧版快照**：它仍写着“docs/STATUS.md 是唯一真值”，与新的双文件结构有措辞差；已在新 AGENTS 里定调，细节文档只作查阅。

## 7. 下一步 3 件

1. 改造 5 个读取方 → 把分项分母搬进 `STATE.json` → `docs/STATUS.md` 真正收敛成 3 行指针。
2. `dist/` 瘦身：765 MB → 约 100 MB，只留 12-03 证据，其余写归档清单。
3. Dashboard 单页按设计稿重建，逐页比对从 0/16 起步。

## 8. `git status` 与 `git diff --stat`

见同目录 `git-status.txt`、`git-diff-stat.txt`（本次结束时重新采集）。改动只涉及治理文件：根入口 4 个、`docs/` 4 个、`TASKS.md`、`scripts/audit_root_integrity.py`、`.github/workflows/ci.yml`，加上新增的 `TASKS/`、`EVIDENCE/`、`scripts/governance/`、`docs/governance/`。`src/`、`tests/`、`design/`、`dist/` 无改动。
