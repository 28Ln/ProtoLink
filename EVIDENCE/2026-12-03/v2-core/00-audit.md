# 00 · 迁移前审计（只读）

- 日期：2026-12-03
- 基线：`main` @ `c6d297d9788ce4bb334e232c6156abb45d36e33e`
- 工作树：`git status --short` 为空（干净），未覆盖任何未提交改动

## 现状

| 项 | 迁移前 |
|---|---|
| `AGENTS.md` | 309 行，含汇报格式全文与技术规则 |
| `CLAUDE.md` | 98 字节，已是指针 |
| 现有真值 | `docs/STATUS.md`（人话）、`docs/INDEX.md`（索引） |
| `STATE.json` | 不存在 |
| `EVIDENCE/` | 不存在 |
| `TASKS/` | 不存在；根 `TASKS.md` 为 5 行指针 |
| `docs/` | 13 份 `.md` |
| `scripts/` | 27 个 `.py`，全部平铺，无子目录 |
| `registry/` | 10 个 `.json`；`manifests/` 2 个 `.json` |
| CI | `.github/workflows/ci.yml` 已存在，无 V2.0 门禁步骤 |
| 注册表身份 | `PRJ-PROTOLINK-001` / `ProtoLink` / `0.2.5` |

## 迁移前门禁基线

| 门禁 | 结果 |
|---|---|
| 全量自检 | 558 passed / 93 files / 0 failed（`dist/pytest-root-audit.log`） |
| 根审计 | 23/23 PASS |
| 治理检查 | 43 PASS / 0 WARN / 0 FAIL |

## 发现的约束（决定本次不做什么）

1. `docs/STATUS.md` 被 5 个脚本读取：`verify_canonical_truth.py`、`audit_root_integrity.py`、`governance_check.py`、`build_ui_progress.py`、`build_automation_registry.py`；`verify_canonical_truth.py` 还硬性要求其中出现 “558 passed / 16/16 页 / 96/96”。直接砍成 3 行会让 CI 与现有自检变红。
2. `audit_root_integrity.py` 的根白名单只认已登记根入口，新工件必须先登记，否则 ROOT-003 失败。
3. `audit_root_integrity.py` 的 ROOT-022 要求 `AGENTS.md` 里出现 `audit_root_integrity.py` 与 `refresh_governance.py`；压缩时不能把这两个引用删掉。
4. `TASKS.md` 必须保留字符串 `` `docs/STATUS.md` ``，否则 `verify_canonical_truth.py` 失败。

## 结论

可以按 V2.0-Core 增量接入；唯一需要偏离字面要求的是 `docs/STATUS.md`：本次只加 3 行指针头，不砍成 3 行，理由见上。
