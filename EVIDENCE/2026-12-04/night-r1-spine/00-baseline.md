# 00 · 夜间长任务基线（P0）

- 开始时间：2026-12-04（Asia/Shanghai）
- 分支：`night/r1-spine-2026-12-04`
- HEAD：`d8b70e2 docs(governance): record governance gate green and main CI status`
- 工作树：开工前干净

## 已核实基线

| 项 | 结果 | 证据 |
|---|---|---|
| check_core | 19 PASS / 1 WARN / 0 FAIL；WARN=`dist/` | `check-core-baseline.json` |
| 全量测试 | 558 passed / 93 files / 0 failed，约 438 秒 | `full-suite-baseline.txt` |
| 治理检查 | 43 PASS / 0 WARN / 0 FAIL | 本地运行 |
| 根审计 | 23/23 PASS | 本地运行 |
| smoke-check | `smoke-check-ok` | 本地运行 |
| headless-summary | 16 模块 / 6 传输 | 本地运行 |
| release-preflight | `ready=true` | 本地运行 |
| 原型严格覆盖 | 60/300；非 normal 状态 0/30；`event_waveform` 7/20 | `dist/governance/prototype-coverage.json` |
| 像素 | 0/16 页；mean SSIM 0.21158 / MAE 11.933 | `dist/verify/pixel/summary.json` |
| dist 体积 | 765.1 MB / 7030 files | 本地统计 |
| 测试文件 | 93 个 `test_*.py`；0 skip/xfail | `tests/` |
| 代码大文件 | packaging 2659 / theme_qt 1934 / main_window 1872 / app 1736 / serial_panel 1370 行 | 本地统计 |

## P0 动作

1. 备份原设置到 `settings-before.json`。原 `active_workspace` 指向
   `C:\Users\Administrator\AppData\Local\Temp\tmp.INQsifFz4i\ws`。
2. 将 `.protolink/app_settings.json` 复位为仓库 `workspace`，只保留一个 recent。
3. 验证：
   - `--print-workspace` → `C:\Users\Administrator\Desktop\ProtoLink\workspace`
   - `--list-recent-workspaces` → 仅仓库 workspace
4. 登记 `workspace/workspace` 嵌套：`nested-workspace-inventory.json`。
   本阶段不删除、不移动。
5. 登记 legacy 死指针候选：`docs/HANDOFF.md`、根 `TASKS.md`。
   本阶段不删除。

## 未做 / 留给后续阶段

- 未清理 `workspace/workspace`（需清单 + owner 批准）。
- 未清理 `dist/`（765MB，P4 出清单）。
- 未改任何业务代码（P1 开始）。
