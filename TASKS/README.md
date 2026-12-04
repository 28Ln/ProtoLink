# TASKS — 任务目录

一任务一卡：`TASKS/TASK-NNNN-<slug>.md`。卡里只写四件事：目标、验收、不做、证据。

## 状态流转

`planned` → `in_progress` → `done`（作废走 `blocked`）。

- `done` 必须同时有：验收全过、`EVIDENCE/YYYY-MM-DD/<task-id>/` 里有可点开的证据、`check_core.py` 通过、`STATE.json` 已更新、`HANDOFF.md` 已写下一步。
- 少一条只能算 `in_progress`；不许只改状态不交证据。

## 当前状态指针（原根 `TASKS.md` 迁入）

- 当前状态与分子/分母：`docs/STATUS.md`（明细）＋ 根 `STATUS.md`（看板，由 `STATE.json` 生成）
- 模块台账与模块进度：`docs/seal/LEDGER.md`
- 文档索引：`docs/INDEX.md`
- 治理映射、差距与风险：`governance/00-START-HERE.md`
- 长期方向：`docs/BLUEPRINT.md`

## 任务清单

| 任务 | 状态 | 证据 |
|---|---|---|
| `TASK-0001-v2-core.md` | done | `EVIDENCE/2026-12-03/v2-core/` |
| `TASK-0002-r1-spine.md` | done | `EVIDENCE/2026-12-04/night-r1-spine/` |
| `TASK-0003-ui-ir-contract.md` | in_progress | `EVIDENCE/2026-12-04/ui-ir-contract/` |
