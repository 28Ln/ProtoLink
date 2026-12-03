# 清理清单（R1.0 纵切，2026-12-04）

> 本清单只登记，不删除、不移动、不重命名任何文件。每项都要 owner 批准后才执行；执行前再生成一次清单并核对哈希/数量。

## 1. 本地产物 `dist/`

| 目录 | 文件数 | 大小 | 性质 | 建议 | 批准 |
|---|---:|---:|---|---|---|
| `dist/archive/` | 3,701 | 493.7 MB | 2026-12-02 前的归档与旧证据 | 移到仓库外归档盘；仓库只留索引 | 待批 |
| `dist/gui-audit/` | 2,136 | 153.0 MB | 四视口截图与审计，可重生成 | 只保留最近一次；旧批次移归档 | 待批 |
| `dist/verify/` | 493 | 44.9 MB | 逐页/状态/像素/几何/波形/demo 证据 | 保留 2026-12-04 demo 与最近一次全量；旧批次移归档 | 待批 |
| `dist/` 其余 | 705 | 约 73.8 MB | pytest 日志、治理报告、临时导出 | 保留报告 JSON 与最近日志；临时导出清 | 待批 |
| **合计** | **7,035** | **765.4 MB** | 全部为本地产物，不进 Git | 目标约 100 MB，只保留当前真值 | 待批 |

## 2. 工作区与嵌套

| 项 | 数量/大小 | 性质 | 建议 | 批准 |
|---|---|---|---|---|
| `workspace/` | 5 文件，约 0 MB | 当前仓库工作区 | 保留 | — |
| `workspace/workspace/` | 10 条（文件/目录） | 历史嵌套，诊断 WARN `workspace.nested` | 先归档到 `EVIDENCE/2026-12-04/night-r1-spine/nested-workspace/`，再从工作区移除；不直接删 | 待批 |
| 旧 TEMP 工作区 `C:\Users\Administrator\AppData\Local\Temp\tmp.INQsifFz4i\ws` | 未统计 | 设置曾指向的临时目录 | 不追删；设置已复位到仓库 `workspace/` | — |

嵌套明细见 `nested-workspace-inventory.json`（10 条，含路径、类型、大小）。

## 3. 测试

| 项 | 数量 | 性质 | 建议 | 批准 |
|---|---:|---|---|---|
| `tests/test_*.py` | 97 个文件 | 全量 579 用例，0 skip/xfail | 保留 | — |
| `tests/test_app.py` | 2,140 行 | mega test | 下一批按页面/服务拆分，不改行为 | 待排期 |
| `tests/test_validation_scripts.py` | 1,465 行 | mega test | 按脚本族拆分 | 待排期 |
| `tests/test_packaging.py` | 1,369 行 | mega test | 按打包阶段拆分 | 待排期 |

## 4. 脚本与文档

| 项 | 数量 | 性质 | 建议 | 批准 |
|---|---:|---|---|---|
| `scripts/` | 32 个文件 | 平铺脚本 | 下一批按 `governance/`、`verify/`、`release/` 分组；先不改入口 | 待排期 |
| `docs/` | 15 个文件 | 活动文档，已校正计数 | 保留；新增先登记 `docs/INDEX.md` | — |
| `docs/HANDOFF.md` | 1 个指针 | 指向根 `HANDOFF.md` | 保留指针，不维护第二份 | — |
| 根 `TASKS.md` | 1 个指针 | legacy 指针 | 保留指针，不维护第二份 | — |

## 5. 本轮不动的东西

- 不删 `dist/`、`workspace/`、`workspace/workspace`、任何测试、脚本、文档。
- 不移动仓库内文件到别的目录；不跨电脑复制。
- 不把 `dist/` 本地产物当 Git 真值；不把 demo 截图当生产验收。
- 不清理 `.protolink/app_settings.json` 的备份；它在 `EVIDENCE/2026-12-04/night-r1-spine/`。

## 6. 执行顺序（批准后）

1. 重新生成清单，记录每项文件数、总字节、关键哈希。
2. 先归档 `dist/archive/` 与旧 `dist/verify/` 批次到仓库外；校验归档可读回。
3. 再归档 `workspace/workspace/`，跑 `--diagnose --json` 确认 `workspace.nested` 从 WARN 变 PASS。
4. 最后清 `dist/gui-audit/` 旧批次；保留最近一次可复跑证据。
5. 每步单独提交，提交信息写清“归档/移出”，不写“删除”。
