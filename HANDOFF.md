# HANDOFF

## 本次 session

- 日期：2026-12-04
- 目标：R1.0 证据链与可诊断性纵切（P0–P4），在无真实设备前提下先完成功能代码、文档与证据
- 分支 / 基线：`night/r1-spine-2026-12-04`，基线 `d8b70e2`
- 本轮提交：`77bd2d6`（`feat(r1): add diagnostics, log budget, evidence chain, and demo fixture`）；状态收口提交紧随其后

## 已完成 + 证据

- P0 接班止损：复位 `.protolink/app_settings.json` 到仓库 `workspace/`；登记 `workspace/workspace` 10 条嵌套；基线证据在 `EVIDENCE/2026-12-04/night-r1-spine/00-baseline.md`。
- P1 运行可诊断：新增 `--diagnose --json` 12 项检查（settings/env/workspace/manifest/nested/logs/storage/permissions/plugins）；仓库 11 PASS / 1 WARN / 0 FAIL；负例见 `diagnose-bad-settings.json`、`diagnose-bad-log.json`、`diagnose-temp-healthy.json`。
- P1 日志预算：`WorkspaceJsonlLogWriter` 500 MB / 24 h 停写、只记一次 `log_budget_exceeded`、不删旧日志；`workspace/logs/application.log` 5 MB × 3 轮转；样本见 `application-log-sample.txt`。
- P2 证据链：`protolink-evidence-v1` 哈希链；`--export-evidence` / `--verify-evidence` / `--read-evidence`；6 条记录导出、`chain_head=c51cb064…28dd7f`、verify ok；篡改分别触发 `sha256 mismatch` 与 `record_hash mismatch`。见 `evidence-*.json`。
- P3 同源 demo：`src/protolink/resources/fixtures/demo-session.json` 驱动 `PROTOLINK_DEMO=1` Dashboard：3 会话 / 184,320 帧 / 1 异常 / 100% / 209 MB / 4 会话行 / 3 风险行 / 16 模块健康；`scripts/verify_fixture_parity.py` 全 PASS；demo 布局 `clean`。截图 `dist/verify/demo/screenshots/1440x900/dashboard-window.png`。
- P4 文档真值：`docs/STATUS.md` 根审计改 23/23、测试基线改 579/97、补 R1 纵切；`docs/INDEX.md` 活动文档 15 份；`TASKS/README.md` TASK-0001 done、新增 TASK-0002；`STATE.json` 增 `M-R1-SPINE`；清理清单 `cleanup-inventory.md`。
- 全量测试：**579 passed / 97 files，0 failed**，入口 `scripts/run_full_test_suite.py`，证据 `full-suite-after.txt`、`dist/pytest-root-audit.log`。

## 未完成 / 阻塞

- **无真实设备**：真机 / HIL / 弱网 / 长稳 / 50k / 100k 均未验；本轮只做代码、离屏渲染与构造数据，不能宣称真机通过。
- **像素门 0/16 未变**：demo 同源只证明 Dashboard 能按同一夹具渲染，不等于生产空工作区像素还原；W5 其余 15 页仍未逐页重建。
- **CI `ci.yml` 仍红**：`governance.yml` 绿；主 CI 自 2026-11-29 起失败，本地无 token 复核最新 run。
- **`workspace/workspace` 嵌套仍在**：已登记、未删除、未移动；`--diagnose` 仍 WARN `workspace.nested`，等 owner 批准后归档。
- **`dist/` 765.4 MB 未瘦身**：archive 493.7 MB、gui-audit 153.0 MB、verify 44.9 MB；只出清单，不删。
- **布局门未全量重跑**：本轮只重跑 demo dashboard（clean）；72/72 四视口布局是 2026-12-03 结果，不能当作今天全量结论。
- **W2 / W6 未做**：13 组件 × 6 状态矩阵、loading/error 业务可达仍未闭环。

## 下一步 3 件

1. 有真实设备后先做 HIL 冒烟：串口、TCP、UDP、Modbus RTU/TCP 各一条真实链路；没有设备前不用模拟结果替代。
2. 用 demo fixture 重算 Dashboard 像素，把“同源”与“像素”分开报；再按 W5 逐页重建其余 15 页。
3. owner 批准后按 `cleanup-inventory.md` 归档 `dist/` 旧批次与 `workspace/workspace`；同时把 CI 拆成 core gate 与 release delivery。

## 下一个 AI 必须先跑

```powershell
python scripts/governance/check_core.py --json
.\.venv\Scripts\python.exe scripts\run_full_test_suite.py
```

FAIL 先修门禁，再改业务；不要用 `dist/` 旧截图当真相。

## 接手顺序

1. `PROJECT.md`：项目要什么、不要什么。
2. `STATE.json`：现在到哪、卡什么、最后验证。
3. `TASKS/`：`TASK-0002-r1-spine.md` 是本轮任务卡。
4. 根 `STATUS.md`（看板）与 `docs/STATUS.md`（明细）。
5. `EVIDENCE/2026-12-04/night-r1-spine/`：基线、诊断、证据链、全量、清理清单。
6. `governance/00-START-HERE.md`：21 章映射、差距、风险、卫生规则。
7. `CHANGELOG.md` 最近一节：上一轮实际改了什么。

## 用户与项目约束

- 用户是项目验收方：出目标、定什么算过、最后签字；懂技术，但不参与实现。
- 只报实际进度；不按人类团队工期估算；不接受没有分母的百分比和加权总分。
- 先修根，再谈技术债；根包括仓库卫生、文档真值、台账、脚本、契约、数据边界。
- 项目只在本机 `C:\Users\Administrator\Desktop\ProtoLink` 开发；不换机 clone，不跨电脑复制。
- 没有真实设备时先完成功能代码，但不得把代码通过写成真机通过。
- 不删除文件；要归档先写清单并等 owner 批准。
