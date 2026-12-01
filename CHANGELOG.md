# Changelog

## Unreleased - 2026-12-01 (P8 状态与布局收口轮)

- 页级状态从 54/96 补齐到 **96/96（100%）**：`PAGE_STATES` 增加 loading/error，新增 `PageStateOverlay`，`DataTools`/`NetworkTools`/`SerialStudio` 接入真实页级状态面
- 新增 96 页级状态矩阵（16 页 × 6 状态），实跑 `96 renders, 0 failures`；状态契约生成器识别 `state_overlay`
- 新增同状态像素基线：生产 96 张 vs 原型 96 张，mean SSIM 0.22989、MAE 11.418；正常态 96 对比 mean SSIM 0.19502、MAE 13.065
- 壳层几何门 **96/96 PASS**：1440 `[192,38,300,32,(906,300)]`、1280 `[192,38,278,32,(768,278)]`、1180 `[192,38,278,32,(668,278)]`
- 布局对齐：标题栏 44→38、紧凑 Dock 34→32、16 页 P7 页面统一紧凑 Dock、页面/面板边距归零以匹配原型主列 906px
- 全量回归基线 **542 passed, 1 skipped, 0 failed**
- 三维真值：原型 100%/10.0；全链路 **91%/9.1**；1:1 生产还原 **61%/6.1**（像素门仍 0/16）

## Unreleased - 2026-12-01 (P8 真值统计轮)

- 16/16 生产页注册，48/48 页内 Tab；事件波形数据层/Qt 页/6 状态接入
- 生产矩阵 96 组（16 页×暗/亮×1440/1280/1180）0 失败、0 页面级横向溢出；波形 36 组 PASS
- 页级状态契约实测修正为 54/96（56.3%）：1 页 6/6、12 页 4/6、3 页 0/6
- 全量回归基线提升到 `541 passed, 1 skipped, 0 failed`
- 三维真值：原型 100%/10.0；全链路 84%/8.4；1:1 生产还原 53%/5.3
- `docs/STATUS.md` / `docs/BLUEPRINT.md` / `docs/seal/LEDGER.md` 收口；`verify_canonical_truth.py` 改为校验当前 STATUS

## Unreleased - 2026-11-30 (v9 封板轮)

- v9 串口生产改造 18/18、P7 全 14 页统一改造 19/19，全产品 15/15 页面覆盖（详见 `docs/STATUS.md`）
- 全量回归基线提升到 `464 passed`（`docs/STATUS.md` 为唯一真值）
- 仓库卫生：去除重复 v6 HTML（与 v5 同哈希）、调试脚本归档到 `design/archive/`、prompt 归入 `docs/prompts/`、旧世代截图 `.gitignore`
- 建立单一真值入口 `docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md`
- 打封板 tag `v9-sealed-a`

## Unreleased - 2026-04-16

- raised full pytest baseline to `356 passed`
- formalized explicit Class A extension runtime loading via `--load-enabled-extensions`
- tightened plugin manifest entrypoint validation to require `module:function` format
- added runtime-loading coverage for lazy sibling imports, duplicate module-name isolation, and high-risk plugin non-auto-load behavior
- wired controlled Class A runtime loading into release-preflight and failure evidence recording
- made headless summary expose runtime gate counts without implicitly executing plugin code
- cleared formal GUI audit warnings for the dashboard and packet-console delivery layout at target resolutions
- added 2.0 project-flow / feature / issue / dependency / handoff documentation baseline
- removed obsolete temp probe directories and stale dist artifacts

## 0.2.5 - 2026-04-15

- raised full pytest baseline to `332 passed`
- reworked main window, packet console, complex protocol panels, and transport panels into tabbed/scrollable layouts
- reduced default packet-console dock footprint and restored primary working-area height
- added retry-tolerant authoritative full-suite execution for transient Windows UI test crashes
- tightened hero, quick-navigation sidebar, and small-window context auto-collapse for better first-screen focus
- made packet-console filters collapsed by default to reduce visual noise during normal operation
- added `scripts/build_release_deliverables.py` to materialize deliverable archives into `dist/deliverables`
- continued product-facing copy cleanup across dashboard, owner surfaces, Modbus pages, and transport drafts
- added `scripts/audit_gui_layout.py` for formal offscreen GUI layout and screenshot auditing
- added `scripts/run_full_test_suite.py` as the authoritative full-suite validation entry
- moved CI full-suite truth to `run_full_test_suite.py`
- added `scripts/verify_native_installer_lane.py` for end-to-end native installer lane validation
- kept native installer lane in probe mode by default, with `--require-toolchain` / `--require-signed` for hard gates
- added `scripts/run_soak_validation.py` for repeated headless/smoke/preflight soak cycles
- added `--require-all-ready` strict gating plus per-cycle readiness/timing evidence to soak validation
- extended regression coverage for validation scripts
- added native installer MSI build CLI
- added native installer signature verification CLI
- advanced `PL-014` from scaffold/toolchain stage into MSI build/signature verification stage

## 0.2.3 - 2026-04-15

- raised full pytest baseline to `288 passed`
- added native installer toolchain verification CLI
- added WiX/MSI scaffold generation and verification CLI
- advanced `PL-014` from route planning into executable scaffold/toolchain stage

## 0.2.2 - 2026-04-14

- added formal native installer and signing route plan
- added formal extension contract and plugin boundary specification
- kept `PL-014` active with documented target shape, cutover conditions, verification strategy, and rollback boundary

## 0.2.1 - 2026-04-14

- raised full pytest baseline to `280 passed`
- hardened `verify_dist_install.py` for multi-version dist artifact selection
- added release-preflight blocking for recorded service shutdown failures
- added shutdown failure evidence regression coverage for session services

## 0.2.0 - 2026-04-14

- stabilized full pytest baseline at `274 passed`
- completed release-staging and fresh-install validation closure
- formalized README, handoff, risk register, validation, and task documents
- aligned UI/test contracts and hardened port-conflict regression cases
- reduced packaged delivery noise by filtering selected test/dev payloads

