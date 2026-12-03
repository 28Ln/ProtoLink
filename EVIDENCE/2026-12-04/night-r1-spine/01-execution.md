# R1.0 证据链与可诊断性纵切 — 执行记录

日期：2026-12-04
分支：`night/r1-spine-2026-12-04`
基线：`d8b70e2`
范围：P0 接班止损、P1 运行诊断/日志预算、P2 证据哈希链、P3 同源 demo、P4 文档与收口。

## P0 接班止损

- 备份并复位 `.protolink/app_settings.json`：`active_workspace` 从 `C:\Users\Administrator\AppData\Local\Temp\tmp.INQsifFz4i\ws` 改到仓库 `workspace/`；`recent_workspaces` 只保留仓库工作区。
- `--print-workspace` 输出仓库 `workspace`；`--list-recent-workspaces` 不再出现 TEMP。
- `workspace/workspace` 嵌套登记 10 条，未删除、未移动；见 `nested-workspace-inventory.json`。

## P1 运行可诊断

`--diagnose --json` 12 项检查，bootstrap 前执行，PASS/WARN 返回 0，FAIL 返回 3。

| 场景 | 结果 | 证据 |
|---|---|---|
| 仓库工作区 | 11 PASS / 1 WARN / 0 FAIL；WARN `workspace.nested` | `diagnose-repo.json` |
| 临时工作区 | 11 PASS / 1 WARN / 0 FAIL；WARN `env.paths` | `diagnose-temp-healthy.json` |
| 坏 settings | 6 PASS / 1 WARN / 5 FAIL | `diagnose-bad-settings.json` |
| 坏 transport log | 10 PASS / 1 WARN / 1 FAIL | `diagnose-bad-log.json` |

日志预算：`WorkspaceJsonlLogWriter` 500 MB / 24 h；超限停写、只记一次 `log_budget_exceeded`、不删除已有日志；清空后可恢复。应用日志 `workspace/logs/application.log` 5 MB × 3 轮转；启动样本见 `application-log-sample.txt`。

## P2 证据哈希链

- `protolink-evidence-v1`，规范化 JSON，`record_hash = sha256(prev_hash + "\n" + canonical_json(record))`。
- `--export-evidence night-test`：6 条记录，`chain_head=c51cb064455787982fa0b2e53a375095be0680c319f756c0c54a20b8b228dd7f`。
- `--verify-evidence`：`ok=true`，`record_count=6`，`session_ids=["1bb1b6786b2d47c4866b335fbddccd3c"]`。
- `--read-evidence`：kinds 为 `transport.internal=2`、`session.start=1`、`transport.tx=1`、`transport.rx=1`、`session.end=1`。
- 篡改证据文件 → `sha256 mismatch`；同步更新 manifest 摘要后再篡改记录 → `record_hash mismatch`。

## P3 同源 demo

- fixture：`src/protolink/resources/fixtures/demo-session.json`；3 会话 / 184,320 帧 / 1 异常 / 100% / 209 MB；4 会话行、3 风险行、16 模块健康；chart_buckets 合计 184,320。
- `PROTOLINK_DEMO=1` Dashboard 渲染 fixture；默认模式仍走真实工作区。
- `scripts/verify_fixture_parity.py`：fixture schema、health 合计 16、chart 合计 184320、原型 16/16、209 MB、metrics 匹配、demo audit clean，全部 PASS。
- 截图：`dist/verify/demo/screenshots/1440x900/dashboard-window.png`；侧栏与看板路径均显示 `workspace`，不再显示临时审计目录。
- 原型修正：`design/p8/set-a/index.html` 由“15 模块 · 15 页”改为“16 模块 · 16 页”，模块健康补“工作台”并合计 16。

## P4 收口

- `docs/STATUS.md`：根审计 23/23、测试基线 579/97、补 §2.2.1 R1 纵切、阻塞与下一步同步。
- `docs/INDEX.md`：活动文档 15 份，验收与交付 5 份。
- `TASKS/README.md`：TASK-0001 done；新增 `TASK-0002-r1-spine.md`，状态 done。
- `STATE.json`：新增 `M-R1-SPINE=done`，blockers 4 条，next_actions 4 条。
- `HANDOFF.md`：本轮完成、阻塞、下一步 3 件、接手顺序。
- `cleanup-inventory.md`：dist 765.4 MB、workspace 嵌套、测试 mega 文件、脚本/文档清单；只登记，不删除。
- 全量：579 passed / 97 files / 0 failed（见 `full-suite-after.txt`）。

## 边界

- 没有真实设备：真机 / HIL / 弱网 / 长稳 / 50k / 100k 均未验。
- 像素门仍 0/16；demo 同源不等于像素通过。
- `workspace/workspace` 仍在，`--diagnose` 仍 WARN；清理等 owner 批准。
- 布局门本轮只重跑 demo dashboard；72/72 是 2026-12-03 的全量结果，不当作今天结论。
