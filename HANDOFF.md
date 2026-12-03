# HANDOFF

## 本次 session

- 日期：2026-12-03
- 目标：V2.0-Core 最终收口（同步 v2.0.1 门禁 → 重生成看板 → 跑新旧门禁 → 提交 → 状态置 done）
- 分支 / 提交：`main` @ `6b6e808de8adc7cfaa7f28bd0b039252107e9ab5`（验收提交）；状态翻转提交紧随其后

## 已完成 + 证据

- v2.0.1 门禁同步与结果：19 PASS / 1 WARN / 0 FAIL，唯一 WARN 是 `dist/` → `EVIDENCE/2026-12-03/v2-core/check-core.json`、`warn-waiver.md`
- 旧门禁四条全绿：治理 43/0/0、真值校验通过、根审计 23/23 严格通过、全量自检 558/93/0 → `legacy-*.txt`、`legacy-full-suite.json`
- 收口报告：`EVIDENCE/2026-12-03/v2-core/V2-CLOSURE-REPORT.md`
- 迁移报告（上一批）：`EVIDENCE/2026-12-03/v2-core/V2-MIGRATION-REPORT.md`
- 看板：根 `STATUS.md` 由 `STATE.json` 生成，`M-V2-CORE=done`，`Progress: 1/1`

## 未完成 / 阻塞

- **CI**：V2.0 Core 门禁已绿（独立 `governance.yml`，run #1 `6d32122`，8 秒 success）；主 `ci.yml` 仍红，33 次 run 全部失败，失败点在 “全量自检”，属 2026-11-29 起的既有问题；日志需凭据，本地无 token。
- `docs/STATUS.md` 仍是“指针+明细”：5 个脚本读它的数字，v2.0.1 已豁免；彻底收敛要改这 5 个读取方。
- `dist/` 约 765 MB 未瘦身，WARN 已登记豁免，复查时间定在 Full / 瘦身批次。
- 历史证据（逐页 / 状态 / 布局 / 像素）仍是 2026-12-02 产物；UI 代码未改，不能说成“今天重新验证过”。
- `PROJECT.md` 仍待 owner 确认（AI 只能起草）。

## 下一步 3 件

1. `dist/` 瘦身：765 MB → 约 100 MB，只保留 12-03 证据，其余进归档清单。
2. 改造 `docs/STATUS.md` 的 5 个读取方，把分项分母搬进 `STATE.json`，再收敛成 3 行指针。
3. Dashboard 单页按设计稿重建，逐页比对从 0/16 起步。

## 下一个 AI 必须先跑

```powershell
python scripts/governance/check_core.py --json
```

FAIL 先修门禁，再改业务。

## 接手顺序

1. `PROJECT.md`：项目要什么、不要什么。
2. `STATE.json`：现在到哪、卡什么、最后验证。
3. `TASKS/`：当前任务卡。
4. `docs/STATUS.md`（明细）与根 `STATUS.md`（看板）。
5. `governance/00-START-HERE.md`：21 章映射、差距、风险、卫生规则。
6. `docs/seal/LEDGER.md` §4–§5：证据索引与 7 段链路台账。
7. `CHANGELOG.md` 最近一节：上一轮实际改了什么。

不要先打开 `dist/` 里的旧截图当真相；它是本地产物，不是 Git 真值。

## 用户与项目约束

- 用户是项目验收方：出目标、定什么算过、最后签字；懂技术，但不参与实现。
- 只报实际进度；不按人类团队工期估算；不接受没有分母的百分比和加权总分。
- 先修根，再谈技术债；根包括仓库卫生、文档真值、台账、脚本、契约、数据边界。
- UI 只能在既有 Set A 框架内迭代；组件唯一分母是 13 个注册公共组件 × 6 状态 = 78。
- 技术栈：Python 3.11–3.13、PySide6 6.8.3、pytest 8.3；依赖只走 `pyproject.toml` 与 `uv.lock`。

## 唯一结构

| 层 | 入口 | 作用 |
|---|---|---|
| AI 协议 | `AGENTS.md` | 开工顺序、写哪里、完成定义、禁止、交接 |
| 意图 | `PROJECT.md` | 用户、问题、做什么/不做什么、验收原则、真值指针 |
| 机器状态 | `STATE.json` | 阶段、里程碑、任务、阻塞、最后验证 |
| 人看板 | 根 `STATUS.md` | 由 `STATE.json` 生成，不手写 |
| 状态明细 | `docs/STATUS.md` | 分项分母、门禁、阻塞（机器读取方仍指向这里） |
| 蓝图 | `docs/BLUEPRINT.md` | 目标、架构、门槛、封板、技术债 |
| 治理 | `governance/00-START-HERE.md` | 21 章映射、差距、风险、卫生规则 |
| 台账 | `docs/seal/LEDGER.md` | 16 模块、模块进度、证据索引、链路台账 |
| 文档索引 | `docs/INDEX.md` | 活动文档唯一清单 |
| 任务 | `TASKS/` | 一任务一卡，四节齐全 |
| 证据 | `EVIDENCE/YYYY-MM-DD/` | 一次执行一份，只增不改 |
| 机器真值 | `registry/`、`manifests/` | 身份、清单、映射；只由生成器写 |
| 原型与契约 | `design/p8/set-a/`、`design/p8/contracts/` | canonical 原型与 16 份页面契约 |
| 本地产物 | `dist/` | 测试、门禁、截图；不进 Git，不作仓库真值 |

## 原型、素材、样式在哪里

| 资产 | 位置 |
|---|---|
| canonical 原型 | `design/p8/set-a/index.html` |
| 原型截图 | `design/p8/set-a/shots/`（145 张，`manifest.json` 唯一索引） |
| 原型规范 | `design/p8/SET-A-SPEC.md`、`ALIGNMENT-PROTOCOL.md` |
| 页面契约 | `design/p8/contracts/`（16 份 YAML + index） |
| 生产资产 | `src/protolink/ui/assets/set-a/` |
| 设计令牌 | `src/protolink/ui/assets/set-a/tokens.json`（dark/light 各 38 键） |
| 生产主题 | `src/protolink/resources/theme_{dark,light}.qss`（生成物，不手改） |
| 素材清单 | `manifests/asset-manifest.json`（172 项） |
| 设计到代码 | `manifests/design-to-code-map.json`（16/16） |
| 页面注册 | `src/protolink/catalog.py`、`pages.json`（16 页、48 Tab） |

## 数据边界：真实、构造、过期

**真实发生的**：根审计、治理检查、全量自检在本机实际跑过；素材、截图、契约、组件有清单可追溯。

**明确是构造 / 模拟的**：

- 波形用构造日志与构造寄存器采样，只证明布局、六状态与 Tab 可达，不是真机波形。
- 本机回环链路不是真实串口、PLC、MQTT Broker 或硬件设备。
- 原型正常态用演示数据；生产截图是空工作区；两者不是同一套数据。

**已知过期但仍在本地**：逐页、状态、布局、像素证据是 2026-12-02 生成；UI 本轮未改，语义仍对应旧界面，但不能说成“今天重新验证过”。

## 禁止事项

- 不许把根审计通过说成产品验收通过；不许把结构覆盖说成每页 20 项都设计完。
- 不许把门禁分说成像素已对齐；不许合成加权总分或无分母百分比。
- 不许把本机回环说成真机验证，不许把构造数据说成真机数据，不许把旧截图说成当前验证。
- 不许恢复无清单的组件分母；唯一分母是 13×6=78。
- 不许手改 `registry/`、`manifests/` 或生成物；改源后走 `scripts/refresh_governance.py`。
- 不许新建第二份“进度总结”或“注册表翻版”。
- 不许删除文件；要归档先写清单。

## 未决的 L1 事项（不要写成既成事实）

- R1.0 的页面分母（16 页全量 / 先收 4 页）。
- TLS / MQTT5 / HTTP / WebSocket 是否进入 R1.0。
- 视觉验收阈值是否调整。
- 真机清单。
- 签名策略。

## 结论

**可以交接的是根**：入口、状态、任务、证据、索引、契约来源、模拟边界都已收口。
**不能交接的是“产品已完成”这个结论**：六条交货口径仍按 `docs/STATUS.md` 分项报。
