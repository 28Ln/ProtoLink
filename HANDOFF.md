# HANDOFF

## 2026-12-05 U3b 壳层改造 session

- 目标：把 `serial_studio` 的页头 / 页签 / 链路条从左侧 splitter 的 908px 内提到跨主内容 1240px 的顶部区，右栏从 link_bar 下方开始；不做 U4、不铺 16 页、不做通用转译器。
- 已完成：
  - `SerialStudioPanel` 拆出 `page_chrome`（页头 + 真实 `QTabBar` + 链路条）与 `body_column`；`mount_page_chrome()` / `unmount_page_chrome()` / `mount_evidence_strip()` / `unmount_evidence_strip()` 交给宿主。
  - `ProtoLinkMainWindow` 新增 `page_chrome_host`（splitter 上方）与 `page_evidence_host`（下方），只在 `serial_studio` 挂载；其它页保持原行为。
  - `PageTabs(external_bar=True)`：页签 region 用真实 `QTabBar`（`P7PageTabBar`，34px，非拉伸），与 `QTabWidget` 双向同步；切换仍换真实页面控件。
  - 壳层几何对齐 reference：titlebar 38px、sidebar 通高、body/content 间距 0、content 行 12/10/12/8、主/栏 gap 10、WindowSurface 无边框、QMainWindow separator 0、serial 页隐藏状态栏；`EvidenceStrip` 26px、`PageHeader` 88px。
  - 语义修正（非改阈值）：`tabs` region → `P7PageTabBar`；`send_history` region → `SerialSendHistoryCard`；verifier `_page_roots()` 增加两个宿主根。
- 九维结果：`structure` **7/7 PASS**（missing/product_gap 空）；`bounds` **5/8、max 118.5px**（页头/页签/链路条/证据条 Δ≤2px，rail Δ2px）；`screenshot` SSIM **0.24304** / MAE **13.072**（基线 0.23877 / 13.297，不回退）；gate 仍 `fail`，type/color/icons/states/interactions/a11y 六维红。
- 证据：`EVIDENCE/2026-12-04/ui-ir-contract/u3-r2b/`（README、alignment json/png/qt-tree、check-core、contract-lint、targeted-tests、full-suite、root-audit-precommit）。
- 门禁：定向测试 42 passed / 1 skipped；全量 **580 passed / 1 skipped**；`check_core` 19 PASS / 1 WARN / 0 FAIL；合同 lint PASS。
- 未完成 / 阻塞：
  - `scripts/run_full_test_suite.py` 逐文件入口在 `test_ui_script_console_panel.py` 退出时报 Windows 堆损坏（0xC0000374）；**基线 30c19b2 同样复现**，不是本轮引入；单进程 `pytest tests/` 580/1 通过。
  - 发送台 224px（reference 138.75）、收发表 300px（reference 179）：reference 把发送条嵌在收发卡内部，生产是独立控件，属控件结构差异，未合并。
  - 像素仍 0/16；U3 未过，不进入 U4，不铺 16 页。
- 下一步 3 件：
  1. U3 收口：决定是否把发送条并入收发卡内部结构（会动 `TxConsole` / `ReceiveLogView` 组合），或把该差异登记为合同例外；然后重跑九维。
  2. 逐维点亮 type / color / icons / a11y 的断言（当前是占位说明），不靠截图总分。
  3. 全量逐文件入口的堆损坏先复现定位（是否 PySide6 offscreen 销毁顺序），再决定是否改 runner。
- 下一个 AI 先跑：
  ```powershell
  python scripts/governance/check_core.py --json
  .\.venv\Scripts\python.exe design\p8\verify\check_contracts.py
  .\.venv\Scripts\python.exe design\p8\verify\verify_page_alignment.py --page serial_studio --state normal --theme dark --width 1440 --height 900
  ```
  第三条当前预期退出 1；structure/bounds/截图三项见 `EVIDENCE/2026-12-04/ui-ir-contract/u3-r2b/README.md`。

## 2026-12-04 UI IR / V2 session

- 目标：把“HTML 原型 → 任意项目语言”的缺口落到 ProtoLink 的可执行流程，不再从生产代码反生成合同。
- 已完成：
  - U0 部分：`build_contracts.py` 输出改到 `dist/verify/contracts/implementation/`；`audit_pixel_diff.py` 支持 `--page/--theme/--size`，像素失败退出码 1；`page.schema.json`、`alignment-report.schema.json` 建立。旧根 16 份 YAML 保留为 legacy，尚未迁引用。
  - U1：`serial_studio × normal × dark × 1440×900` reference 与 fixture 已提取，真实视口断言 `innerWidth=1440 / innerHeight=900 / dpr=1`；reference 184 节点，SHA256 `173e72a2…`；fixture 6 条接收 + 4 条发送历史，SHA256 `b5d52a85…`。
  - U2：`design/p8/contracts/normative/serial_studio.yaml` 完成 8 region / 8 state / 7 action；lint PASS，0 WARN；`page_header` / `evidence_strip` / `send_history` / `rail` 已从 product_gap 改为 implemented。
  - U3 首轮基线：`verify_page_alignment.py` 输出九维报告；structure 6/7 缺 `page_header`，bounds 0/4 max Δ 541.75px，screenshot SSIM 0.15868 / MAE 13.358；全部九维 FAIL，退出码 1。
  - U3 第二轮：`serial_studio` 补页头/证据条/6 行 fixture/4 行发送历史表；右栏从“状态/帧详情”Tab 改为运行状态/最近事件/选中帧三张常驻卡片；壳层外边距 0、侧栏 200、splitter 20、titlebar 47；structure **7/7 PASS**，screenshot SSIM **0.23877** / MAE **13.297**；`bounds` 仍 0/8 max Δ 656.75px，gate 仍 fail。
- 证据：`EVIDENCE/2026-12-04/ui-ir-contract/`（旧基线）+ `EVIDENCE/2026-12-04/ui-ir-contract/u3-r2/`（本轮）；报告 `dist/verify/alignment/serial_studio/normal/1440x900.json`。提交 `ed4817a` + `b177c06`。
- 未完成：U0 合同目录迁移；U3 页面头/页签/链路条仍被 splitter 限制在左侧 908px，而 reference 要求跨 1240px；右栏卡片纵向起点仍早约 95px；像素仍 0/16。全量测试已跑：580 passed / 1 skipped，0 failed；`check_core` 0 FAIL；root audit 需在提交后复跑。
- 下一步 3 件：
  1. U3b：把页头/页签/链路条提出 splitter，做成跨 1240px 的 serial 顶部区，右栏从 linkbar 下方开始；再重跑九维 verifier。
  2. U0 收尾：迁 16 份 legacy 合同到实现快照并同步 registry/root audit 引用；拍板页面分母 300+20 还是 320。
  3. 全量测试不下降后，再按 U4 扩 empty/loading/waiting/error/fault/paused/pressure。
- 下一个 AI 先跑：
  ```powershell
  python scripts/governance/check_core.py --json
  .\.venv\Scripts\python.exe design\p8\verify\check_contracts.py
  .\.venv\Scripts\python.exe design\p8\verify\verify_page_alignment.py --page serial_studio --state normal --theme dark --width 1440 --height 900
  ```
  第三条当前预期退出 1；不要把它当回归，红色基线是起点。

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

## 上一轮 R1.0 的下一步（历史，已被上面的 UI IR session 取代）

1. 有真实设备后先做 HIL 冒烟：串口、TCP、UDP、Modbus RTU/TCP 各一条真实链路；没有设备前不用模拟结果替代。
2. 按 `design/p8/WORKFLOW_SET_A_1TO1.md` V2 与 `TASKS/TASK-0003-ui-ir-contract.md`，先做 U0–U2：合同方向复位、`serial_studio` reference/fixture、验证器红色基线；Dashboard 不再是前置，未过 U3 不铺 16 页。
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
3. `TASKS/`：`TASK-0002-r1-spine.md` 已完成；`TASK-0003-ui-ir-contract.md` 为 `in_progress`，U1/U2/U3-r2 已过，U0 迁移与 U3b 壳层待做。
4. 根 `STATUS.md`（看板）与 `docs/STATUS.md`（明细）。
5. `EVIDENCE/2026-12-04/night-r1-spine/`：基线、诊断、证据链、全量、清理清单。
6. `design/p8/WORKFLOW_SET_A_1TO1.md`：当前 UI 对齐 V2 工作流；先按 U0–U2 做 `serial_studio`，不要直接铺 16 页。
7. `governance/00-START-HERE.md`：21 章映射、差距、风险、卫生规则。
8. `CHANGELOG.md` 最近一节：上一轮实际改了什么。

## 用户与项目约束

- 用户是项目验收方：出目标、定什么算过、最后签字；懂技术，但不参与实现。
- 只报实际进度；不按人类团队工期估算；不接受没有分母的百分比和加权总分。
- 先修根，再谈技术债；根包括仓库卫生、文档真值、台账、脚本、契约、数据边界。
- 项目只在本机 `C:\Users\Administrator\Desktop\ProtoLink` 开发；不换机 clone，不跨电脑复制。
- 没有真实设备时先完成功能代码，但不得把代码通过写成真机通过。
- 不删除文件；要归档先写清单并等 owner 批准。
