# V2-CLOSURE-REPORT

- 项目：ProtoLink（`PRJ-PROTOLINK-001`）
- 日期：2026-12-03
- 分支：`main`
- 验收提交：`6b6e808de8adc7cfaa7f28bd0b039252107e9ab5`（`chore(governance): finalize V2.0-Core acceptance`）
- 状态翻转提交：本文件所在的提交（`STATE.json` 的 `M-V2-CORE` 改 `done`，`last_verified.commit` 指向验收提交）
- 门禁版本：`check_core.py` v2.0.1（与规范目录同一份，逐字节复制）

## 1. Core 门禁

```text
SUMMARY 19 PASS / 1 WARN / 0 FAIL
```

- WARN 明细：`root_clutter` → `dist/`（本机测试、门禁、截图与归档产物，`.gitignore` 内，不进版本库）
- Waiver：`EVIDENCE/2026-12-03/v2-core/warn-waiver.md`
- 其余此前两条 WARN 已按 v2.0.1 规则消解：`CLAUDE.md` 是 ≤12 行且指向 `AGENTS.md` 的指针；`docs/STATUS.md` 顶部明确写“当前看板：根 `STATUS.md`”，属豁免的“指针+明细”。

## 2. 旧门禁

| 检查 | 命令 | 结果 |
|---|---|---|
| 治理完整性 | `scripts/governance_check.py --json` | PASS 43 / 0 WARN / 0 FAIL |
| 真值一致性 | `scripts/verify_canonical_truth.py --expected-mainline PL-014 --expected-pytest-count 558` | 通过（退出 0，成功时无输出） |
| 根目录审计（严格，无 `--allow-dirty`） | `scripts/audit_root_integrity.py` | 23/23 PASS |
| 全量自检 | `scripts/run_full_test_suite.py --json-only` | 558 passed / 93 files / 0 failed（384.2s） |

命令回显：`legacy-governance-check.txt`、`legacy-canonical-truth.txt`、`legacy-root-audit.txt`、`legacy-full-suite.json`（均在本目录）。

说明：`verify_canonical_truth.py` 的两个参数是必需项（无默认值），按 CI 口径传 `PL-014` 与当前基线 `558`。

## 3. 改动范围

治理文件，25 个路径：

- 根：`AGENTS.md`（100 行）、`PROJECT.md`、`STATE.json`、`STATUS.md`（生成）、`HANDOFF.md`、`TASKS.md`（legacy 指针）、`README.md`（文档份数 13→14）
- 目录：`TASKS/`、`EVIDENCE/`（含本报告与全部证据）、`docs/governance/AGENTS-DETAILS.md`、`scripts/governance/{check_core,render_status}.py`
- 指针与索引：`docs/HANDOFF.md`（3 行指针）、`docs/INDEX.md`（登记新文档）、`docs/STATUS.md`（3 行指针头 + 明细保留）
- 门禁接线：`.github/workflows/ci.yml` 新增 `V2.0 Core gate` 步骤；`scripts/audit_root_integrity.py` 白名单与未跟踪文件统计
- 业务代码 diff：0（`src/`、`tests/`、`design/`、`dist/` 均无改动）

## 4. 未做 / 留给 Full

- docs 合并：未做，`docs/` 14 份保持原样。
- scripts 分组：未做，27 个平铺脚本未搬，仅在 `scripts/governance/` 新增 2 个固定脚本。
- temp 清理：未做，`dist/` 仍约 765 MB，瘦身单列为下一批。
- `docs/STATUS.md` 未砍成 3 行：5 个脚本读其数字，v2.0.1 已按“指针+明细”豁免；彻底收敛需先改造读取方。
- 业务代码：零改动。
- CI：`check_core` 步骤已接入 workflow；远端运行结果见本会话回复（取决于推送是否成功）。

## 5. 已知偏差

`STATE.json` 的 `last_verified.commit` 指向验收提交 `6b6e808`，而不是状态翻转提交。原因：门禁与旧检查全部在 `6b6e808` 这棵树上跑过；状态翻转提交只追加 `done` 标记与看板，不再改任何被验证内容。两者相差一个提交，属有意记录“验证发生在哪个树”。

## 6. CI 状态

**V2.0 Core 门禁：已绿。** `.github/workflows/governance.yml` 只跑 `check_core.py`，run #1（`6d32122`）8 秒完成，结论 `success`，徽章 `passing`：
`https://github.com/28Ln/ProtoLink/actions/workflows/governance.yml`

**主 CI（`ci.yml`）：仍红，属既有问题。** 仓库 33 次 run 全部失败，最早可追到 2026-11-29（`1af956a`）；本次 run #35（`4a4034f`，job `144354776001`）失败在 “Run authoritative full test suite” 这一步，与本次迁移无关。失败日志需凭据（未认证 API 返回 403），本机无 GitHub token，API 限流至 2026-12-04 00:06，本会话取不到步骤级细节。

已做的补偿：`ci.yml` 里 `V2.0 Core gate` 提到依赖安装之前（第 4 步），后续步骤失败时它仍会先跑出结论；独立 `governance.yml` 让门禁状态与主 CI 解耦、可单独观察。

结论：主 CI 从红变绿需要先修 “全量自检” 在 runner 上的失败（既有问题，需日志与单独任务卡），不在本批假装通过。
