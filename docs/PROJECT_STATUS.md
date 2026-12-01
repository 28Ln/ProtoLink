# ProtoLink Project Status

Last updated: 2026-12-01

> 当前**唯一状态入口**是 `docs/STATUS.md`；本文保留主线/安装器视角的状态，不维护第二套进度数字。

## 当前阶段

ProtoLink 当前处于：**0.2.5 正式版本基线已冻结，P8 16 页生产页/矩阵已落地；继续推进像素级 1:1、证据闭环与 native installer 签名发布 lane**。

## 当前真实进展

- 工程代码入口、工作区、日志、配置、打包链路已统一
- **542 passed, 1 skipped, 0 failed**
- P8 生产页 16/16、页内 Tab 48/48；生产矩阵 96 组 0 失败、0 页面级横向溢出；波形 36 组 PASS
- 页级状态 96/96（100%）；1:1 综合 61%，逐页像素差异仍 0/16 通过（96/96 对已测）
- 全链路功能 91%（14/14 真跑链路 PASS；真机/规模未验）
- targeted regression 全绿
- release-staging 验证全链通过
- wheel / sdist fresh-install 验证通过
- README、状态文档、风险文档、handoff 文档已形成正式入口
- 已新增 2.0 收尾文档集，覆盖 project flow / features / issue register / dependency audit / handoff
- GUI 改造任务已沉淀为 `docs/GUI_REFACTOR_TASKLIST.md`，不再依赖聊天摘要推进
- `PL-012` 与 `PL-013` 已关闭，当前正式主线已切换为 `PL-014`
- `PL-014` 已具备 WiX scaffold 构建/校验、toolchain 检测、MSI build 与签名校验 CLI
- `PL-014` 已把 native installer scaffold lifecycle contract 纳入 manifest / verify 边界
- `PL-014` 已把 native installer lane receipt 与 deliverables manifest 纳入可归档 evidence
- `PL-014` 已新增 deliverables verifier，可独立复核 `dist/deliverables`
- `PL-014` 已新增 machine-readable native installer cutover policy file
- `PL-014` 已把 cutover policy 解释成 lane `policy_status` 与 `policy_ready`
- `PL-014` 已新增 machine-readable native installer cutover evidence 输入与归档
- 已新增 `core.documents` 基础设施，并把 `settings.py`、`workspace.py`、`automation_rule_profiles.py` 迁移到共享 atomic JSON contract
- 已具备 `verify_native_installer_lane.py` 原生安装器 lane 脚本
- 已具备 `run_soak_validation.py` 本地长稳/soak 验证脚本与 strict ready gate
- 已具备 `workspace/plugins/*/manifest.json` 的发现、静态校验、审计报告与 release-preflight 阻断
- 已具备 valid manifest 到 extension descriptor registry 的受控列举边界
- 已具备基于 `registry.json` 的 controlled loading plan 与显式 Class A runtime loading CLI
- `uv run protolink --release-preflight` 已纳入 enabled Class A runtime load gate，并在 load_failed 时写入 failure evidence
- 当前 Class B 仍为 `review_required`，Class C 仍不进入自动执行范围
- GUI formal audit 已在目标分辨率下达到 `highest_severity=clean`
- 已清理仓库根目录与 dist 下的临时 probe / 过期 smoke / 旧版 dist 噪音

## 当前验证快照

- `uv run python scripts/run_full_test_suite.py` -> `542 passed`
- `uv run python scripts/verify_canonical_truth.py --expected-mainline PL-014 --expected-pytest-count 542` -> passed
- `uv run python scripts/run_targeted_regressions.py --suite all` -> passed
- `uv run python scripts/audit_gui_layout.py --output-dir dist\gui-audit\latest` -> passed
- `uv run python scripts/verify_release_staging.py --name ci` -> passed
- `uv run python scripts/verify_release_staging.py --name local` -> passed
- `uv run python scripts/build_release_deliverables.py --name release-0.2.5 --target-dir dist\deliverables` -> passed
- `uv run python scripts/verify_release_deliverables.py --target-dir dist\deliverables` -> passed
- `python scripts/verify_dist_install.py --artifact-version 0.2.5` -> passed
- `python scripts/run_soak_validation.py --cycles 2 --sleep-ms 0 --require-all-ready` -> passed
- `python scripts/verify_native_installer_lane.py` -> passed

## 未完成事项

### P0
1. 将当前 WiX scaffold / toolchain / MSI build / signature verify 推进到受控签名的正式发布 lane
2. 维持 CI、文档、交付脚本在同一真值口径上，保证 0.2.5 基线不回退

### P1
3. 定义签名与时间戳的受控发布流程
4. 明确脚本与扩展边界，避免被误解为不受信执行环境
5. 在 Class A runtime load 已进入 preflight gate 的基础上推进 lifecycle、Class B review workflow、Class C 执行边界与扩展契约
6. 按 `docs/GUI_REFACTOR_TASKLIST.md` 完成 GUI 的最后一轮视觉收口、滚动层级收敛与产品化文案统一
7. P8 逐页像素 1:1：以 96 组几何基线 + 96 组同状态基线做 diff，按 ≤2px / ΔE≤2 / 结构 ≥0.90 逐页验收（当前 0/16 通过；几何门 96/96）
8. 页级 6 状态补齐：已 96/96；后续只补真实业务事件到状态面的映射与文案

### P2
7. 规划 HIL / 长稳回归能力

## 当前单一主线

- `PL-014` — Native Installer and Signing Path

详见：`docs/MAINLINE_STATUS.md`
