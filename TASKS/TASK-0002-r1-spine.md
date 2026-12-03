# TASK-0002: R1.0 证据链与可诊断性纵切

## 目标

在没有真实设备的前提下，把 ProtoLink 的“可诊断、可举证、可同源”做成一条可运行、可验证的纵切：运行诊断、日志/存储预算、证据哈希账本、同源 demo fixture、Dashboard demo、文档真值收口。功能代码必须先落地，原型与生产不再各说各话。

## 验收

- [x] `--diagnose --json` 输出 12 项检查，仓库工作区为 11 PASS / 1 WARN / 0 FAIL；负例能 FAIL。
- [x] `WorkspaceJsonlLogWriter` 受 500 MB / 24 h 预算约束；超限停写且只记一次 `log_budget_exceeded`，不删除已有日志。
- [x] `workspace/logs/application.log` 使用 5 MB × 3 轮转，启动写 INFO，不阻断启动。
- [x] `--export-evidence` / `--verify-evidence` / `--read-evidence` 可导出、校验、读回 `protolink-evidence-v1` 账本；篡改可被 `sha256 mismatch` 或 `record_hash mismatch` 拒绝。
- [x] `PROTOLINK_DEMO=1` 时 Dashboard 从 `src/protolink/resources/fixtures/demo-session.json` 渲染 3 / 184,320 / 1 / 100% / 209 MB，4 会话、3 风险、16 模块健康。
- [x] `scripts/verify_fixture_parity.py` 校验 fixture、原型常量、demo 审计同源，PASS。
- [x] 原型 `design/p8/set-a/index.html` 修为 16 模块 / 16 页，模块健康合计 16。
- [x] 全量测试 579 passed / 97 files，0 failed；`check_core.py` 0 FAIL；根审计 23/23。
- [x] `docs/STATUS.md`、`docs/INDEX.md`、`TASKS/README.md`、`STATE.json`、`HANDOFF.md` 全部同步。

## 不做

- 不做 16 页 W5 逐页重建，不追像素门；demo 同源不等于像素通过。
- 不做 W2 78 个组件状态、TLS / MQTT5 / HTTP / WebSocket、全 Modbus 功能码、安装器签名。
- 不做真机 / HIL / 弱网；没有真实设备，不宣称真机验证。
- 不删除 `dist/`、`workspace/`、`workspace/workspace` 嵌套或任何用户文件；清理只出清单，等 owner 批准。
- 不新建第二套状态、证据、注册表或进度总结。

## 证据

- 证据目录：`EVIDENCE/2026-12-04/night-r1-spine/`
- 基线：`00-baseline.md`、`check-core-baseline.json`、`full-suite-baseline.txt`、`settings-before.json`、`settings-after.json`、`nested-workspace-inventory.json`
- 诊断：`diagnose-repo.json`、`diagnose-temp-healthy.json`、`diagnose-bad-settings.json`、`diagnose-bad-log.json`、`application-log-sample.txt`
- 证据链：`evidence-export.json`、`evidence-verify.json`、`evidence-read.json`、`evidence-tamper.json`、`evidence-tamper-chain.json`、`evidence-manifest-sample.json`、`evidence-ledger-sample.jsonl`
- demo：`dist/verify/demo/screenshots/1440x900/dashboard-window.png`、`dist/verify/demo/fixture-parity.json`、`dist/verify/demo/gui-layout-audit.json`
- 全量：`full-suite-after.txt`、`dist/pytest-root-audit.log`
- 收口：`cleanup-inventory.md`、`docs/STATUS.md`、`HANDOFF.md`

## 状态

- 状态：`done`（2026-12-04，提交 `77bd2d6`）
- Owner：AI
- 开始：2026-12-04
- 完成：2026-12-04
