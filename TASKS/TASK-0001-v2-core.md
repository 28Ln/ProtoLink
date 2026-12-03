# TASK-0001: V2.0-Core 契约迁移

## 目标

仓库接入 V2.0-Core 契约：根上有一份机器状态、一份人看板、一份交接，AI 开工有固定顺序，门禁一条命令跑完。业务功能与现有脚本一个不动。

## 验收

- [x] `python scripts/governance/check_core.py --json` 0 FAIL
- [x] `AGENTS.md` ≤120 行，H1 声明唯一入口
- [x] 根 `STATUS.md` 由 `render_status.py` 从 `STATE.json` 生成
- [x] `PROJECT.md` / `STATE.json` / `TASKS/` / `EVIDENCE/` / `HANDOFF.md` / `STATUS.md` 六件齐全
- [x] 业务代码零改动（`src/`、`tests/`、`design/` 无 diff）
- [x] 未提交任何 `dist/`、`workspace/` 产物

## 不做

- 不搬 `scripts/` 27 个平铺脚本，不合并 `docs/`，不删除任何文件。
- 不改业务功能、不改页面、不重抓截图。
- 不 commit、不 push。
- 不新建第二套 registry / manifests。
- 不把 `docs/STATUS.md` 直接砍成 3 行：5 个门禁脚本与 24 项测试读它的数字，砍了会让现有自检变红；本次只加指针头，改造排进下一步。

## 证据

- 证据目录：`EVIDENCE/2026-12-03/v2-core/`
- 必须包含：迁移前审计 `00-audit.md`、门禁输出 `check-core.json`、改动清单 `git-status.txt` 与 `git-diff-stat.txt`、迁移报告 `V2-MIGRATION-REPORT.md`
- 现有构建证据：`dist/pytest-root-audit.log`（558 passed / 93 files）、`dist/governance/root-audit.json`、`dist/governance/governance-report.json`

## 状态

- 状态：`done`（2026-12-03 验收提交 `6b6e808`；`PROJECT.md` 仍待 owner 确认）
- Owner：AI
- 开始：2026-12-03
- 完成：2026-12-03
