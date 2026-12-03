# ProtoLink Validation

Last updated: 2026-12-04

> 当前**唯一状态入口**是 `docs/STATUS.md`；本文件保留门禁命令与通过标准，不维护第二套进度数字。

## 当前验证基线

- `uv run python scripts/run_full_test_suite.py` -> 全绿（基线数只认 `docs/STATUS.md` §1）
- `uv run python scripts/verify_canonical_truth.py --expected-mainline PL-014 --expected-pytest-count <STATUS 基线数>` -> passed
- `uv run python scripts/run_targeted_regressions.py --suite all` -> passed
- `uv run python scripts/audit_gui_layout.py --output-dir dist\gui-audit\latest` -> passed
- `uv run protolink --audit-plugin-manifests` -> passed
- `uv run protolink --list-extension-descriptors` -> passed
- `uv run protolink --plan-extension-loading` -> passed
- `uv run protolink --load-enabled-extensions` -> passed
- `uv run python scripts/verify_release_staging.py --name ci` -> passed
- `uv run python scripts/build_release_deliverables.py --name release-0.2.5 --target-dir dist\deliverables` -> passed
- `uv run python scripts/verify_release_deliverables.py --target-dir dist\deliverables` -> passed
- `python scripts/verify_dist_install.py --artifact-version 0.2.5` -> passed
- `python scripts/run_soak_validation.py --cycles 2 --sleep-ms 0 --require-all-ready` -> passed
- `uv build` -> passed
- `uv run protolink --headless-summary` -> passed
- `uv run protolink --smoke-check` -> `smoke-check-ok`
- `uv run protolink --diagnose --json` -> 仓库工作区 11 PASS / 1 WARN / 0 FAIL（WARN 为已知 `workspace.nested`）；FAIL 返回 3
- `uv run protolink --export-evidence night-check` -> 导出 `protolink-evidence-v1`；`--verify-evidence <dir>` -> `ok=true`；`--read-evidence <dir>` -> 记录数/链头/会话/类型摘要
- `uv run python scripts/verify_fixture_parity.py` -> fixture、原型常量、demo 审计全 PASS；只证同源，不是像素门
- `PROTOLINK_DEMO=1` + `audit_gui_layout.py --module dashboard` -> demo 布局 `clean`
- full-suite 基线不在本文件复述，见 `docs/STATUS.md` §1
- P8 生产页矩阵：`96` 组，`failures=[]`、`warnings=[]`、`0 页面级横向溢出`
- P8 页级状态矩阵：`96` 组（16 页 × 6 状态），`failures=[]`
- P8 壳层几何门：`96/96 PASS`（1440 `[200,38,300,32,(898,300)]`；1280 `[182,38,278,32,(778,278)]`；1180 `[176,38,238,32,(724,238)]`）
- P8 波形矩阵：`36` 组，`passed=true`
- P8 页面契约：`16` 份，`48` 个 Tab；页级状态 `96/96`（100%）
- P8 正常态像素 diff：`96/96` 对，`0` 通过；mean SSIM `0.21158`、MAE `11.933`
- P8 同状态像素 diff：`96/96` 对，`0` 通过；mean SSIM `0.23853`、MAE `10.884`
- 四视口布局门：`72/72 clean`（1440/1280/1180/1920 × 16 模块）
- 令牌单源：`uv run python scripts/verify_theme_tokens.py --check` -> `72 palette checks`，双主题 QSS 一致
- 素材健康：`uv run python scripts/audit_assets.py` -> `172 assets / 172 unique hashes / 0 duplicates / 0 unused / 0 gaps`
- 治理检查：`uv run python scripts/governance_check.py` -> `43 PASS / 0 WARN / 0 FAIL`
- 密钥扫描：`uv run python scripts/scan_secrets.py` -> `0 high / 0 review`
- 归档恢复：`uv run python scripts/run_restore_drill.py` -> `30/30 files / 0 mismatch`

## 本地开发验证

```powershell
uv sync --python 3.11 --extra dev
uv run python scripts/run_full_test_suite.py
uv run python scripts/verify_canonical_truth.py --expected-mainline PL-014 --expected-pytest-count <STATUS 基线数>
uv run python scripts/audit_gui_layout.py --output-dir dist\gui-audit\latest
uv run python scripts/verify_theme_tokens.py --check
uv run python scripts/audit_assets.py
uv run python scripts/governance_check.py
uv run python scripts/scan_secrets.py
uv run protolink --diagnose --json
uv run protolink --export-evidence night-check
uv run protolink --verify-evidence <bundle-dir>
uv run protolink --read-evidence <bundle-dir>
uv run python scripts/verify_fixture_parity.py
uv run protolink --audit-plugin-manifests
uv run protolink --list-extension-descriptors
uv run protolink --plan-extension-loading
uv run protolink --load-enabled-extensions
```

## UI / owner-surface 相关验证

```powershell
uv sync --python 3.11 --extra dev --extra ui
uv run python scripts/run_targeted_regressions.py --suite all
uv run protolink --smoke-check
```

## 当前 bundled release 验证

```powershell
uv run python scripts/verify_release_staging.py --name local
uv run python scripts/build_release_deliverables.py --name release-0.2.5 --target-dir dist\deliverables
uv run python scripts/verify_release_deliverables.py --target-dir dist\deliverables
python scripts/verify_dist_install.py --artifact-version 0.2.5
uv run protolink --build-native-installer-scaffold proto-stage
uv run protolink --verify-native-installer-scaffold <scaffold-dir>
uv run protolink --verify-native-installer-toolchain
python scripts/verify_native_installer_lane.py
python scripts/run_soak_validation.py --cycles 2 --sleep-ms 0 --require-all-ready
uv build
```

- 当前 `0.2.5` 正式发布门禁仍是 bundled-runtime 路线；`verify_native_installer_lane.py` 默认只输出 probe truth，不把 toolchain / signed MSI 作为当前 release blocker。
- `verify_native_installer_lane.py` 默认会输出 `current_canonical_release_lane`、`native_installer_lane_phase`、`blocking_items`、`next_action`，用于解释 native installer 当前处于 probe、toolchain-ready、unsigned 或 signed-ready 的哪一阶段。
- `uv run protolink --verify-native-installer-scaffold` 现在会校验 lifecycle contract，并要求 manifest / WiX source / WiX include 在 `install_scope`、`install_dir_name`、`upgrade_strategy`、`downgrade_error_message`、静默安装命令等字段上保持一致。
- `uv run protolink --verify-native-installer-scaffold` 还会校验 manifest `checksums` 是否完整覆盖 `included_entries`，并验证 `ProtoLink.wxs`、`ProtoLink.Generated.wxi` 与 payload digest。
- `verify_native_installer_lane.py` 现在会把 `lifecycle_contract_ready` 纳入 `stage_status`；contract 不完整时会输出 `contract-incomplete` phase 与 `repair_lifecycle_contract` next_action。
- `verify_native_installer_lane.py` 现在支持 `--receipt-file <path>`，可把 lane truth 持久化为 JSON receipt。
- `verify_native_installer_lane.py` 现在会从 `docs/NATIVE_INSTALLER_CUTOVER_POLICY.json` 读取 `manual_cutover_requirements`，并把 `policy_id`、`policy_format_version`、`policy_checksum` 一起写入 receipt。
- `verify_native_installer_lane.py` 现在会输出 `policy_status` 与 `policy_ready`，把 signing / timestamp / approvals / rollback / clean-machine validation 的缺口拆成结构化 blocker。
- `verify_native_installer_lane.py` 现在支持 `--cutover-evidence-file <path>`，可显式提供 approvals / rollback / clean-machine validation evidence。
- `build_release_deliverables.py` 现在会在目标目录写出 `deliverables-manifest.json` 与 `native-installer-lane-receipt.json`。
- `build_release_deliverables.py` 现在会把 `NATIVE_INSTALLER_CUTOVER_POLICY.json` 一起归档到 `dist/deliverables`。
- `build_release_deliverables.py` 现在会把 `native-installer-cutover-evidence.json` 一起归档到 `dist/deliverables`。
- `verify_release_deliverables.py` 会复核 deliverables manifest、archive checksum、package verifier 结果与 native lane receipt；默认不把 native installer `policy_ready=false` 视为 bundled release blocker。
- `run_soak_validation.py` 在使用 `--require-all-ready` 时会把非 ready 循环转为非零退出码，并输出 `cycle_ready`、`failing_cycles`、`total_duration_ms`。
- `run_full_test_suite.py` 以逐文件方式聚合 full-suite 真值，是当前正式的 pytest 基线入口。
- `audit-plugin-manifests` 会静态审计 `workspace/plugins/*/manifest.json`；任何 invalid manifest 都会进入 `--release-preflight` 阻断。
- `list-extension-descriptors` 只列出通过静态校验的扩展描述清单；`plan-extension-loading`、`load-enabled-extensions` 与 `release-preflight` 共同解释可装载状态、显式 Class A runtime execution 与正式交付门禁。
- `audit_gui_layout.py` 当前在目标分辨率下返回 `highest_severity=clean`，dashboard 与报文分析台的已知布局压缩警告已收敛。
- 当前活动文档只认 `docs/INDEX.md` 列出的集合；2.0 过渡文档已归档，不在本文件维护第二套链路说明。

## Native installer cutover evaluation

```powershell
uv run protolink --build-native-installer-msi <scaffold-dir>
uv run protolink --verify-native-installer-signature <msi-file>
python scripts/verify_native_installer_lane.py --require-toolchain
python scripts/verify_native_installer_lane.py --require-signed
```

- 这些命令只用于 future signed native installer cutover 评估，不属于当前 bundled-runtime 正式发布 gate。
- `--require-toolchain` 只在评估 WiX / SignTool 已就绪时启用。
- `--require-signed` 只在 MSI 已完成签名与签名校验后启用。

## Extension boundary verification

当前 extension runtime boundary 的验证口径是：

1. `uv run protolink --audit-plugin-manifests` 能发现并校验 `workspace/plugins/*/manifest.json`
2. invalid manifest 会进入 `--release-preflight` 阻断
3. `uv run protolink --list-extension-descriptors` 只列出 valid manifest 汇总出的 descriptor registry
4. `uv run protolink --plan-extension-loading` 会输出 `eligible_for_loading` / `review_required` / `blocked_high_risk` / `blocked_registry_invalid` 等状态
5. `uv run protolink --load-enabled-extensions` 只会显式执行 enabled 且 `effective_state=eligible_for_loading` 的 Class A `register()`
6. `uv run protolink --release-preflight` 会复用同一条 Class A runtime gate，并在 `load_failed` 时写入 failure evidence
7. Class B 当前仍停留在 `review_required`，Class C 当前不进入该 runtime CLI 的执行范围

当前验证通过并不代表：

- 应用启动时会自动加载外部扩展
- Class B / Class C 已被允许运行时激活
- UI、transport、automation 或 script host 扩展注入已开放

## Native installer scaffold 真值门禁

- 当前 CLI 基线已暴露：
  - `--build-native-installer-scaffold`
  - `--verify-native-installer-scaffold`
  - `--verify-native-installer-toolchain`
  - `--build-native-installer-msi`
  - `--verify-native-installer-signature`
- 这些命令必须满足以下门禁：
  1. `uv run protolink --help` 可见
  2. `README.md` 包含精确 flag 名称
  3. `docs/NATIVE_INSTALLER_PLAN.md` 包含精确 flag 名称与用途
  4. `docs/RELEASE_CHECKLIST.md` 包含精确 flag 名称与发布前检查要求
  5. `scripts/verify_canonical_truth.py` 通过
  6. `--verify-native-installer-scaffold` 能校验 lifecycle / identity contract，而不只是 payload checksum
  7. native installer scaffold manifest `checksums` 必须覆盖 `included_entries`

## 通过标准

一个可交接、可继续迭代的基线至少应满足：

1. full pytest 通过
2. targeted regressions 通过
3. canonical truth 校验通过
4. release-staging 校验通过
5. fresh-install 校验通过
6. build 产物可生成

## 演示路径（无硬件可跑，8–10 分钟）

> 演示是**离屏渲染 + 本机回环**，不是真机硬件实测（见 `docs/simulation-ledger.md`）。
> 每步给预期画面与失败兜底；任一步异常只记录现象、截图与复现步骤，不在演示中修复。

准备：

```powershell
.\.venv\Scripts\python.exe -m protolink --smoke-check      # 期望：smoke-check-ok
.\.venv\Scripts\python.exe -m protolink                    # 启动 GUI
```

主题默认暗色，`PROTOLINK_THEME=light` 可切亮色；减少动效可用 `PROTOLINK_REDUCED_MOTION=1`。

| 段 | 时长 | 做什么 | 预期 | 兜底 |
|---|---|---|---|---|
| 0 | 0:00–0:30 | 启动，落到工作台总览 | 主窗口出现，标题栏品牌 + 面包屑，侧栏模块可见；空状态不报错 | 设置文件损坏则删除重试；日志不应有 traceback |
| 1 | 0:30–2:30 | 串口页连 `loop://`，发 `48 65 6C 6C 6F`，看帧详情，暂停/恢复 | 状态胶囊正常；接收表出现 1 帧；帧详情显示原始 HEX/ASCII/校验；计数守恒 | 计数不一致记 P1 |
| 2 | 2:30–4:00 | TCP 服务端监听随机端口，客户端连入，互发 `PING`/`PONG` | 服务端会话表出现 1 个客户端；双向收发可见 | 端口占用换端口；回环失败记 P1 |
| 3 | 4:00–5:30 | Modbus RTU 构造 01/03/0/10；Modbus TCP 构造 MBAP+PDU；寄存器监视加点位 | 报文预览含校验；解析面板显示功能码/地址/数量；虚拟表新增行 | 无真实从站时用构造帧验证解码，标注为模拟 |
| 4 | 5:30–7:00 | 报文分析台、数据工具、自动化规则、脚本控制台 | 原始帧汇聚、编码/校验回填、规则命中可见、脚本输出可见 | 脚本故意写错，错误证据应出现在输出 |
| 5 | 7:00–8:30 | 导出抓包与回放计划；切主题；命令面板；帮助抽屉 | 文件生成、路径可点；配色随动无告警；过滤与跳转可用 | — |
| 6 | 8:30–9:30 | 关闭后重启 | 主题、工作区、最近会话保持；无异常框，日志无 traceback | 恢复失败记 P1，回滚上一绿色 tag 排查 |

## 注意事项

- 文档中的数字与主线 ID 必须与验证真值同步更新。
- `uv` 管理的环境是当前正式验证口径。
- 临时环境、临时 workspace 与本地审计产物不应作为正式交付真值。
- `scripts/verify_dist_install.py` 默认自动选择 dist/ 中最新且 wheel/sdist 同版本成对存在的产物；若最新 wheel 与 sdist 版本不一致，脚本会显式报错并提示使用 `--artifact-version` 或先清理旧产物。
