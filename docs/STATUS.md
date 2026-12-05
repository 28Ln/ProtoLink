# ProtoLink Status

> 当前看板：根 `STATUS.md`（由 `STATE.json` 生成）；机器状态：`STATE.json`。
> 本文件保留分项分母、门禁与证据明细；机器读取方（审计、治理检查、真值校验）仍指向这里。
> 其他文档只引用本文件，不复述版本、进度、测试基线数字；两份冲突时以 `STATE.json` 与根 `STATUS.md` 为准。
> 版本：`2.0`　维护责任：MainAgent（状态）　最后更新：2026-12-04（UI IR V2 纵切）
> 上一收敛基线：`30c2833`；治理基线提交：`4ac9b22`；当前 UI IR 提交：`31355cf`；当前分支/提交以 `git log -1` 为准。
> 维护规则：先修生成器或源文件，再改本文件，禁止两套并存。

## 1. 版本与基线

| 项 | 值 |
|---|---|
| 产品版本 | `0.2.5`（`pyproject.toml` / `src/protolink/__init__.py`） |
| Python | 3.11–3.13（本机 3.13.18，`.venv`） |
| UI | PySide6 6.8.3 |
| 分支 | `night/r1-spine-2026-12-04`（基线 `d8b70e2`） |
| 测试基线 | **579 passed / 97 files，0 failed** |
| 测试命令 | `.\.venv\Scripts\python.exe scripts\run_full_test_suite.py` |
| 测试证据 | `dist/pytest-root-audit.log`、`EVIDENCE/2026-12-04/night-r1-spine/full-suite-after.txt` |
| 编译门禁 | `.\.venv\Scripts\python.exe -m compileall -q src` → OK |
| 布局门禁 | 4 视口 × 16 模块 = 64 个模块审计 + 8 项壳层检查，**72/72 clean，0 error** |
| 治理检查 | **43 PASS / 0 WARN / 0 FAIL**；`dist/governance/governance-report.json` |
| 根完整性审计 | **23/23 PASS**；`dist/governance/root-audit.json` |

## 2. 总进度（按轨道，不虚构单一百分比）

### 2.1 三维总进度（对外汇报口径）

| 维度 | 分子 / 分母 | 口径与证据 |
|---|---|---|
| 原型结构交付 | 16/16 页 | 145 张 canonical 截图；236/236 布局断言；119/119 交互断言；6 状态与浮层在原型层全覆盖 |
| 原型 20 项严格覆盖 | 60/300 项 | 15 个产品页；`event_waveform` 单独 7/20 项；报告 `dist/governance/prototype-coverage.json` |
| 全链路（本机回环） | 14/14 条 | 非真机；真机 / 弱网 / 5 万 / 10 万规模 **0 项已验** |
| 全链路（页面与状态） | 16/16 页、96/96 状态 | 16 个模块、48/48 页内 Tab、16 份 YAML 契约 |
| 1:1 生产还原 | 25/100 分 | W0 5 + W1 10 + W3 10；W2 组件矩阵、W4 Dashboard、W5 其余 15 页、W6 业务可达均未过门禁 |
| 逐页像素 | 0/16 页 | 0/96 对；未达阈值 |
| 治理检查 | 43/43 项 | 0 警告 0 失败 |

> **不再合成“全链路 91%”这类加权总分。** 每一行独立报，分母写清；结构覆盖、状态覆盖、几何门不等于像素还原。
> 1:1 只按 W0–W8 门禁计分，未过门禁的阶段不计分。
> “原型结构交付 16/16 页”只表示每页有页面、截图和断言，不表示 20 项都设计完；严格覆盖单独按 60/300 报。

### 2.2 本轮门禁真值（2026-12-04）

| 门禁 | 结果 | 入口 |
|---|---|---|
| 全量测试 | **579 passed / 97 files，0 failed** | `dist/pytest-root-audit.log`、`EVIDENCE/2026-12-04/night-r1-spine/full-suite-after.txt` |
| 编译 | `compileall` OK | 本机 `.venv` |
| 四视口布局 | **72 项 clean**；侧栏 200/182/176/220，右栏 300/278/238/360；导航滚动 0 | `dist/gui-audit/` |
| 16 页生产矩阵 | **96/96**，0 失败、0 页面级横向溢出 | `dist/verify/pages/`、`audit_pages.py` |
| 96 页级状态 | **96/96**，0 失败 | `dist/verify/states/`、`audit_states.py` |
| 壳层几何门 | **96/96 PASS**，unique_shells=3 | `dist/verify/geometry/summary.json` |
| 波形生产验证 | **36/36 PASS** | `dist/verify/waveform/`、`audit_waveform.py`；构造 fixture，验证布局/状态，非真机波形 |
| 严格 20 项覆盖 | 产品页 **60/300**；`event_waveform` **7/20** | `dist/governance/prototype-coverage.json` |
| 正常态像素 | 96/96 对，**0 通过**；mean SSIM **0.21152**，MAE **11.939** | `dist/verify/pixel/summary.json` |
| 同状态像素 | 96/96 对，**0 通过**；mean SSIM **0.23853**，MAE **10.884**；非 normal 0/80 | `dist/verify/pixel/state_summary.json` |
| 令牌单源 | **36 字段 × 2 主题 = 72/72**，0 mismatch；双主题 QSS 与生成结果一致 | `design/p8/verify/set-a-tokens.json` |
| 素材健康 | 172 项、172 个唯一哈希；0 重复、0 未引用、0 字体/图标缺口；截图 145 与资产包一致 | `dist/governance/asset-health.json` |
| 自动化注册 | 13 项（业务 6、治理 7），入口全部存在 | `registry/automation-registry.json` |
| UI 进度矩阵 | 16 页 × 9 阶段，0 缺列；全阶段通过 **0/16** | `registry/ui-progress-registry.json` |
| 发布登记 | **NOT_READY**；0 产物；签名 **UNSIGNED**；干净机安装 **UNVERIFIED** | `registry/release-registry.json` |
| 密钥扫描 | **0 高置信、0 待复核** | `dist/governance/secret-scan.json` |
| 归档恢复演练 | **30/30 文件，0 哈希不符** | `dist/governance/restore-drill.json` |

> 像素门阈值：单页 SSIM ≥ 0.90、MAE ≤ 8.0。当前 0/16 页通过，Dashboard SSIM 0.16749、MAE 13.96。原因仍是生产空数据与原型演示数据不是同一 fixture，且 15 页布局未逐页重建；不得用几何门或结构覆盖替代。

### 2.2.1 R1.0 证据链纵切（2026-12-04）

| 项 | 结果 | 证据 |
|---|---|---|
| 运行诊断 | `--diagnose` 12 项检查；仓库 11 PASS / 1 WARN / 0 FAIL，WARN 为已知 `workspace.nested` | `EVIDENCE/2026-12-04/night-r1-spine/diagnose-repo.json` |
| 诊断负例 | 坏 settings → 6 PASS / 1 WARN / 5 FAIL；坏 transport log → 10 PASS / 1 WARN / 1 FAIL；TEMP 工作区 → WARN `env.paths` | `diagnose-bad-settings.json`、`diagnose-bad-log.json`、`diagnose-temp-healthy.json` |
| 日志预算 | 500 MB / 24 h；超预算停止写入，只记一次 `log_budget_exceeded`，不删除已有日志；清空后可恢复 | `tests/test_logging.py`、`src/protolink/core/logging.py` |
| 应用日志 | `workspace/logs/application.log`，5 MB × 3 轮转；启动写一条 INFO | `EVIDENCE/2026-12-04/night-r1-spine/application-log-sample.txt` |
| 证据哈希链 | 6 条记录导出；`chain_head=c51cb064…28dd7f`；`--verify-evidence` ok=true | `evidence-export.json`、`evidence-verify.json`、`evidence-read.json` |
| 篡改检测 | 改 manifest 摘要 → `sha256 mismatch`；改记录并同步 manifest → `record_hash mismatch` | `evidence-tamper.json`、`evidence-tamper-chain.json` |
| 同源 demo | 3 会话 / 184,320 帧 / 1 异常 / 100% / 209 MB / 4 会话行 / 3 风险行 / 16 模块健康 | `src/protolink/resources/fixtures/demo-session.json`、`dist/verify/demo/screenshots/1440x900/dashboard-window.png` |
| fixture parity | fixture、原型常量、demo 审计全部 PASS；demo 布局 `clean` | `dist/verify/demo/fixture-parity.json` |
| 文档真值 | 根审计 23/23、活动文档 15 份、TASK-0001 done、状态/交接同步 | `EVIDENCE/2026-12-04/night-r1-spine/00-baseline.md`、本文件、`HANDOFF.md` |

> 这纵切只解决“可诊断、可举证、可同源”。它不改变像素门：demo 模式证明 Dashboard 能按同一夹具渲染，不等于生产空工作区的像素还原通过；逐页像素仍是 **0/16**。真机 / HIL / 弱网仍为 **0 项已验**。

### 2.2.2 UI 对齐 V2 纵切（2026-12-04）

| 项 | 结果 | 证据 |
|---|---|---|
| U0 合同方向 | `build_contracts.py` 输出改到 `dist/verify/contracts/implementation/`；规范合同在 `design/p8/contracts/normative/`；旧根 16 份 YAML 保留为 legacy，尚未迁引用 | `design/p8/contracts/README.md`、`dist/verify/contracts/implementation/` |
| U0 像素门 | `audit_pixel_diff.py` 增加 `--page/--theme/--size`；失败退出码 1；全量 96 对仍 0 通过 | `design/p8/verify/audit_pixel_diff.py`、`dist/verify/pixel/summary.json` |
| U1 reference | `serial_studio × normal × dark × 1440x900`；真实视口 `1440×900@1`；184 个节点；SHA256 `173e72a2…` | `design/p8/reference/serial_studio/1440x900.json`、`.png` |
| U1 fixture | 6 条收发记录、4 条发送历史、右栏运行状态/最近事件/选中帧；SHA256 `b5d52a85…` | `design/p8/fixtures/serial_studio.normal.json` |
| U2 规范合同 | 8 个 region、8 个 state（normal designed；其余为 todo）、7 个 action；`page_header` / `evidence_strip` / `send_history` / `rail` 已从 product_gap 改为 implemented；lint PASS，0 WARN | `design/p8/contracts/normative/serial_studio.yaml`、`dist/verify/contracts/lint.json` |
| U3 首轮基线 | `structure` 6/7，缺 `page_header`；`bounds` 0/4，max Δ **541.75px**；`screenshot` SSIM **0.15868**、MAE **13.358**；interactions 4/7；states endpoint 1/2；九维全部 FAIL | 旧基线副本见 `EVIDENCE/2026-12-04/ui-ir-contract/alignment/` |
| U3 第二轮 | `structure` **7/7 PASS**（无 missing / product_gap）；页面补页头、证据条、6 行 fixture、4 行发送历史表、右栏三卡；`bounds` 0/8，max Δ **656.75px**；`screenshot` SSIM **0.23877**、MAE **13.297**；仍 `red_baseline` | `EVIDENCE/2026-12-04/ui-ir-contract/u3-r2/` |
| U3b 壳层（当前） | 页头/页签/链路条提出 splitter，做成跨主内容 1240px 顶部区；右栏从 link_bar 下方开始；`tabs` 改指真实 tab bar `P7PageTabBar`、`send_history` 改指卡片 `SerialSendHistoryCard`（语义修正）；`bounds` **5/8，max Δ 118.5px**；`screenshot` SSIM **0.24304**、MAE **13.072**；页头/页签/链路条/证据条 Δ≤2px；gate 仍 `fail`（type/color/icons/states/interactions/a11y 六维红） | `dist/verify/alignment/serial_studio/normal/1440x900.json`、`.png`、`qt-tree.json`；`EVIDENCE/2026-12-04/ui-ir-contract/u3-r2b/` |
| 阶段结论 | 现在不是“16 页正在对齐”，而是“基础设施 + 第一页结构已打通、壳层已跨列，像素/边界仍在收敛”；1:1 门禁仍是 **25/100**，像素仍 **0/16** | 本文件 §2.1、§3 |
| 回归 | `check_core.py --json` 0 FAIL（1 WARN：根 `dist/`）；全量测试 **580 passed / 1 skipped，0 failed** | `pytest -q`；`EVIDENCE/2026-12-04/ui-ir-contract/u3-r2b/full-suite.txt` |

> V2 的关键变化是合同方向：以前的 16 份 YAML 是从运行代码反向生成，只能证明代码与代码自己一致；现在 `serial_studio` 的规范合同从设计意图写，reference/fixture 有独立 SHA256，verifier 能分别报结构、bounds、字号、颜色、图标、状态、交互、a11y、截图。U3b 已把页头/页签/链路条/证据条提到跨主内容 1240px，右栏起点对齐 reference；剩余 bounds 差异来自发送台（224 vs 138.75）和收发表（300 vs 179）的控件内部结构——reference 把发送条嵌在收发卡里，生产是独立控件。下一轮要决定是否合并控件结构，而不是用平均分宣称 1:1。

### 2.3 功能方向边界（已验 / 未验）

| 方向 | 状态 | 已验 | 未验或缺口 |
|---|---|---|---|
| 串口 | 主路径通 | 回环打开/发送/接收/关闭；文件分块/校验/取消 | 真机、弱网、长稳 |
| Modbus RTU/TCP | 主路径通 | 组帧、解析、校验、寄存器解码、轮询启停；构造帧验收 | 真实从站/PLC；功能码仅 0x03/0x04 |
| TCP 客户端/服务端 | 主路径通 | 本机回环、会话表、发送历史、服务端监听 | HTTP/HTTPS、WebSocket Client；真机/弱网 |
| UDP | 主路径通 | 绑定/远端、空载荷、超长帧、本机回环 | 弱网、超大报文、真机 |
| MQTT 客户端/服务端 | 主路径通 | 本地 broker、连接/订阅/发布/收发 | TLS、认证、Will、Retain、Clean Session、MQTT5；规模 |
| 报文/波形/证据 | 部分 | 报文表、帧详情、波形六态、构造数据布局、导出回读 | 统一会话/证据模型；抓包生命周期；10 万级 |
| 自动化/脚本 | 部分 | 规则命中、脚本执行、错误注入、输出可见 | 动作证据链、确定性回放、重跑审计 |
| 数据工具/网络诊断 | 主路径通 | 编码/校验、回填发送；探测/拒绝/超时/导出 | 与发送台自动联动；真实网络故障 |
| 交付/设置 | 部分 | 打包入口、冒烟、安装器脚手架、签名校验 | 正式签名/时间戳；设置界面产品化 |

## 3. W0–W8 门禁

| 阶段 | 权重 | 状态 | 证据 |
|---|---:|---|---|
| W0 基线/布局 | 5 | passed | 4 视口布局门 clean |
| W1 token | 10 | passed | 36 个映射字段 × 2 主题 = 72 次检查，0 mismatch；Palette 来自 `tokens.json`，QSS 与生成结果逐字符一致 |
| W2 组件状态矩阵 | 15 | partial | 组件画廊 2 张；13 个注册公共组件 × 6 状态 = 78 未实现 |
| W3 壳层 | 10 | passed | 侧栏/右栏/导航滚动四视口通过 |
| W4 Dashboard 像素 | 15 | failed | 0/6；SSIM 0.16749 < 0.90 |
| W5 其余 15 页 | 30 | not_started | 15 页未逐页重建；像素门 0/16 |
| W6 状态可达性 | 10 | partial | 状态端点 96/96；loading/error 业务可达 0/16 |
| W7 证据 | 3 | partial | 布局/token/像素/素材/发布证据已生成；浮层与组件状态矩阵证据未闭环 |
| W8 最终验收 | 2 | blocked | W4/W5/W6 未完成，不能宣称 W8 通过 |

> 2026-12-04 UI 对齐 V2 修订：上表 W4–W8 是 V1 门禁记录；当前执行顺序改按 `design/p8/WORKFLOW_SET_A_1TO1.md` 的 U0–U8，`serial_studio` 先做纵切，Dashboard 不再作为前置。数字与状态仍以本文件 §2 为准。

## 4. canonical 结构（唯一版本）

| 类型 | 唯一入口 |
|---|---|
| 设计原型 | `design/p8/set-a/index.html` |
| 设计规范 | `design/p8/SET-A-SPEC.md`、`ALIGNMENT-PROTOCOL.md` |
| 严格覆盖分母 | `design/p8/prototype-coverage.json`（15 个产品页 × 20 项；`event_waveform` 单独） |
| 页面契约 | 规范：`design/p8/contracts/normative/`；实现快照：`dist/verify/contracts/implementation/`；根 16 份 YAML 为 legacy |
| 原型截图 | `design/p8/set-a/shots/`（145 张，`manifest.json` 唯一索引） |
| 生产资产 | `src/protolink/ui/assets/set-a/`（`set-a.css`、`tokens.json`、`pages.json`、`icons.json`、`logo-pl.svg`） |
| 生产主题 | `src/protolink/resources/theme_{dark,light}.qss`，由 `theme_qt.py` 从 `tokens.json` 生成；36 个 Palette 字段全覆盖 |
| 生产页面 | `src/protolink/ui/main_window.py` + 16 个 panel；页头文案由 `pages.json` 覆盖 |
| 治理注册 | `registry/project-manifest.json`、`module-registry.json`、`ui-registry.json`、`component-registry.json`、`automation-registry.json`、`ui-progress-registry.json`、`release-registry.json` |
| 门禁证据 | `dist/verify/`、`dist/gui-audit/`、`dist/governance/` |
| 历史版本 | Git 历史；本地归档 `dist/archive/convergence-2026-12-02/` |

> 历史旧设计目录 `design/a-ultimate*`、`ui-variants`、`archive`、Set B/C/D 换肤稿已移出工作树；仓库内不再保留第二套设计入口。

## 5. 未完成与阻塞

| 级别 | 项 | 状态 |
|---|---|---|
| P0 | 像素级 1:1 | **未完成**：0/16 页；demo 模式已同源，但默认生产工作区仍为空，像素门未重算 |
| P0 | W5 其余 15 页逐页重建 | **未开始**：当前只完成壳层、主题、页头、导航和 Dashboard 结构 |
| P0 | W2 13 组件 × 6 状态矩阵 | 部分：只有 2 张组件画廊 |
| P0 | W6 loading/error 业务可达性 | 0/16；状态面可见不等于业务路径可触发 |
| P1 | 无真实设备 / HIL | **未验**：本轮只做代码与离屏验证；真机、弱网、长稳、50k/100k 均未验 |
| P1 | CI `ci.yml` 仍红 | 未解决；`governance.yml` 绿，主 CI 自 2026-11-29 起失败，本地无 token 复核 |
| P1 | `workspace/workspace` 嵌套 | 已登记 10 条清单，未删除未移动；等 owner 批准后归档 |
| P1 | 1180 右栏 238 vs 原型 246 | **已记录偏差**：246 会让 mqtt/tcp/udp 5 页出现 8px 横向滚动，生产取 238 |
| P1 | 原生安装器正式签名/时间戳 | 未完成；需企业证书与审批，代码链已就绪；发布登记为 `UNSIGNED` |
| P1 | 设置界面产品定义 | 未完成；原型中的设置弹框仍是提案 |
| P2 | P4-03「加载更早 5,000 条」 | 阻塞：依赖原始证据落盘；证据账本 v1 已提供可读回的基础 |
| P2 | HIL / 长稳 / 50k / 100k | 未开始；当前为模拟/soak |

## 6. 下一步

1. 用同一 fixture 重算 Dashboard 像素（demo 模式），把“同源”与“像素”分开报；再按 W5 逐页重建 15 页主区/右栏/表格密度。
2. 补 W2 13 组件 × 6 状态矩阵、W6 loading/error 业务可达路径。
3. 有真实设备后先做 HIL 冒烟：串口、TCP、UDP、Modbus RTU/TCP 各一条真实链路；没有设备前不用模拟结果替代。
4. 保持全量自检全绿、四视口布局门 clean；每批提交只包含一个主题，禁止混入归档/截图大文件。
5. 像素门通过后再开 W8；未通过前不得写“1:1 完成”。

## 7. 治理 P2b–P4（2026-12-03）

- P2b 令牌单源：`tokens.json` 的 dark/light 各 38 键，覆盖 Qt Palette 36 字段；`design_tokens.py` 的 `PALETTE_TOKEN_MAP` 是唯一映射；`theme_qt.py` 只从 token 构造 Palette；`scripts/verify_theme_tokens.py` 校验/重生成 QSS 与 `design/p8/verify/set-a-tokens.json`。当前 72/72 检查通过，QSS 内容与历史版本逐字符一致。
- P2c 素材健康：`scripts/audit_assets.py` 报告 172 项、172 个唯一哈希、0 重复、0 未引用、0 字体/图标缺口；资产包截图计数从旧 148 修正为 145，与 canonical 清单一致。
- P3 自动化与视觉队列：`registry/automation-registry.json` 登记 13 项（业务 6、治理 7）；`registry/ui-progress-registry.json` 建立 16 页 × 9 阶段矩阵；像素差异图写入 `dist/verify/pixel/`。
- P4 发布与恢复：`registry/release-registry.json` 登记 `REL-PL-0.2.5-DEV` 为 `NOT_READY`，无产物、`UNSIGNED`、干净机未验；`scripts/scan_secrets.py` 扫描 326 个跟踪文本文件，0 高置信；`scripts/run_restore_drill.py` 恢复归档 30/30 文件，0 哈希不符。
- 这些结果只表示治理基础与证据层完成，不表示六条对外验收通过；W4/W5/W6 仍是 1:1 的硬阻塞。

## 8. 相关入口

- 治理总入口：`governance/00-START-HERE.md`
- 项目身份/模块/页面/组件/自动化/UI 进度/发布：`registry/*.json`
- 素材清单与设计到代码映射：`manifests/*.json`
- 治理检查：`scripts/governance_check.py`；报告 `dist/governance/governance-report.json`
- 严格覆盖：`scripts/prototype_coverage.py`；报告 `dist/governance/prototype-coverage.json`
- 素材健康：`scripts/audit_assets.py`；报告 `dist/governance/asset-health.json`
- 自动化注册：`scripts/build_automation_registry.py`
- UI 进度矩阵：`scripts/build_ui_progress.py`
- 视觉修复队列：`scripts/build_visual_repair_queue.py`
- 发布登记：`scripts/build_release_registry.py`
- 密钥扫描 / 恢复演练：`scripts/scan_secrets.py`、`scripts/run_restore_drill.py`
- 蓝图与门槛：`docs/BLUEPRINT.md`
- 模块台账、模块进度与证据索引：`docs/seal/LEDGER.md`
- 接管顺序与库存：根 `HANDOFF.md`
- 治理对照、差距、风险、卫生规则：`governance/00-START-HERE.md`
