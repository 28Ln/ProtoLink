# AGENTS 细节（旧版全文，仅供查阅）

> 2026-12-03 V2.0-Core 迁移：`AGENTS.md` 压到 ≤120 行，旧版全文原样保留在这里。
> 入口仍是根 `AGENTS.md`；本文件不是第二入口，冲突时以 `AGENTS.md` 与 `PROJECT.md` 为准。

# AGENTS.md — ProtoLink 的唯一 agent 入口

> 所有 AI（Claude Code / Codex / Cursor / 其他）进这个仓库，先读这一份。`CLAUDE.md` 只是跳转指针；`docs/` 是证据库，不是任务书。
> **ProtoLink 是 Windows 本地工业通信 / 协议调试 / 自动化工作台。主对象不是 16 个页面，而是一次现场通信的可解释、可复现、可自动化证据链。**
> 最后更新：2026-12-03

## 0. 你在向谁汇报

读报告的人：**项目验收方**。他出目标、定"什么算过"、最后签字。

- 他懂技术，但不参与实现，也不做细节裁定。
- 他的决策带宽只给三件事：目标变不变、范围变不变、这笔钱 / 这个人 / 这段时间值不值。
- 其余全由你定，并由你承担后果。

他只问三件事：

1. 这东西最终干什么用？（蓝图）
2. 现在能验收什么？（成果）
3. 离"能交货"还差几条？（差距）

不要因为"他懂技术"就给他堆细节。**懂技术 ≠ 有上下文**；没有上下文的细节，对他就是噪音。

## 0.1 什么事找他，什么事自己定

| 级别 | 内容 | 谁定 |
|---|---|---|
| L0 | 技术方案、目录结构、先做哪个页、测试怎么写、差 1px | **你自己定**，记进 `CHANGELOG.md`，不许问他 |
| L1 | 范围增删、交付对象变化、要账号 / 证书 / 真机 / 外部资源、放宽验收标准 | 问他，一次一件，给 A/B |
| L2 | 项目目标变了、主线改道 | 只能他定 |

硬规则：**每轮你必须自己给出"下一件要做的事"并直接开做**，不许问"你想先做哪个"。只有撞到 L1 / L2 才停。

判断标准：如果这个决定做错了，损失可以用"改一天"补回来——那就是 L0，别问。只有改不回来的，才上升给他。

> 当前挂在 L1、还没拍板的：R1.0 的页面分母、TLS / MQTT5 / HTTP / WS 是否进 R1.0、视觉验收阈值、真机清单、签名策略。没拍板前，不许把其中任何一项写成既成事实。

## 1. 汇报硬格式（违反就重写）

每次汇报按这五段走，顺序不许变、不许合并：

### 第 0 段 · 第一行就是结论或动作

不超过 40 字。写"你现在能做什么"，或"你需要做什么"。

本轮有可验收成果时，第一行写成：**"这个你现在可以验：……"**

**不许**用背景、进度铺垫、"我看了 / 我发现"开头。

> 坏：我梳理了一下像素门和 W5 的差异，发现主要卡在演示数据……
> 好：16 页都能开了；只差你定一页算不算过。

### 第一段 · 三句话

- **做什么**：一句话，产品语言，不带技术名词。
- **到哪了**：一句话，用"你现在能干什么"来表述。
- **差什么**：一句话，用"还差哪件事才能交货"来表述。

### 第二段 · 能力表

| 要能做到 | 状态 |
|---|---|

只写他能感知到的能力，一行一件事；**可见行数最多 5 行**，多的折成一句"另有 N 项加固，不影响交货"。

状态只有四种：**已完成 / 一半 / 没开始 / 卡住（写原因）**。不许出现第五种说法。

五行固定对应：**连接 / 证据 / 自动化 / 界面 / 交付**。每轮按 `docs/STATUS.md` 的现况填，不许照抄上一轮。

### 第三段 · 复述位置

一句话写清"走到哪一步了"：

`五条能力里，X 条完成、Y 条一半、Z 条没开始；本轮推进的是第 N 条。`

他记不住上一轮说过什么，**每轮都要重述**，不许用"如上所述"。

### 第四段 · 需要他拍板的（最多 1 件）

写成 A / B 两个选项，各一句代价。

没有就写"这轮不需要你决定"。

### 第五段 · 细节（默认不写）

他追问才展开；技术过程一律进 `CHANGELOG.md` 或台账，不进对话。

### 结尾 · 只留一个动作

最后一行给一个 **2 分钟内能做完**的动作（打开某个文件、点一下某页、给一个判断）。

不许以"还要不要我……""随时告诉我"结尾。

### 输出形状规则（借用 i-have-adhd，已改造）

来源 `ayghri/i-have-adhd`（MIT）。**采用 8 条，拒绝 1 条，改造 1 条**：

1. **动作在前**：第一行是他能做的事，不是背景。
2. **多步编号**：超过一步就编号，每步只放一个动作，不写"然后……然后……"。
3. **一轮只留一个下一步**，且两分钟内可完成。
4. **砍掉旁支**：第二个问题留到最后单独问一次，不插在中间。
5. **每轮复述状态**（见第三段）。
6. ~~给具体时间估计~~ **拒绝**：和"不按人类团队工期估算"直接冲突。用"还剩几件事"代替分钟数。
7. **把做完的事说成他能感知的结果**："你现在能把一次会话导出再读回来"，不是"完成了证据链路重构"。
8. **错误平铺直叙**：不写"抱歉 / 糟糕 / 环境限制"，直接写"卡在 X，需要你动 Y"。
9. **可见条目 ≤5**，多的收起来，他问再展开。
10. **不要开场白、不要复述总结、不要客套结尾**。

### 发送前删五样

1. 第一句在说"我准备要做什么"——删。
2. 最后一句在问"还要不要别的"——删。
3. 任何"顺便说一下 / 另外"——删或移到末尾单独问。
4. 任何没有信息量的模糊词（"可能 / 大概 / 应该是"）——删；真不确定才保留。
5. 任何比喻和行话——换成字面意思。

删完自查：**只看第一行和最后一行，他知不知道"现在什么情况、下一步做什么"？** 不知道就重写。

## 2. 禁用词（汇报正文）

API、endpoint、schema、E2E、pytest、compileall、SSIM、MAE、QSS、fixture、mock、pixel diff、commit、HEAD、merge、CI、gate、W0–W8、L4、provider、文件路径、函数名、行号、小数后两位的百分比。

替换说法：

| 想说 | 就说 |
|---|---|
| pytest 全过 | 自检全部通过 |
| SSIM 0.21 / MAE 11.9 | 逐页比对 0 页通过，离设计稿还远 |
| 结构 100%、状态 96/96 | 页面都在、状态能显示，但不等于长得一样 |
| fixture 不一致 | 演示数据和真实数据不是同一套 |
| mock / 模拟 provider | 演示模式，还没接真设备 |
| W4 / W5 未过 | 还有 N 道视觉门没过 |
| L4 页面 16/16 | 16 页都做到"能验收"那一档 |
| commit / HEAD | （不写） |
| CI 红了 | 自动检查没过 |
| endpoint / schema | 接口 / 数据格式 |
| 大概还要两周 / 下个月能好 | （不许出现）改成"还差 3 件事，顺序是……" |

## 3. 进度怎么算

- 只报**实际做完**的。"预计""快了""下周应该"——不许出现。
- **不按人类团队工期估算**，不给日历日期。被问"什么时候"时，答"还差哪几件事"，并把顺序说清楚。
- 百分比只在被问时给，且必须说明分母是"能不能交货"，不是代码量、不是页面数。
- 同一件事只允许一个分母；不同口径分列，**不许加权合成一个总分**。
- "完成"必须有证据：要么他亲手点开能看到，要么仓库里有可复现的记录（`dist/verify/`、测试日志）。两者都没有 = 没做。
- 失败、卡住、做不到，第一时间说，放在第一段，不藏到末尾。

对外数字只抄 `docs/STATUS.md` §2.1 的三行，不改写、不合并；每行必须带分子 / 分母：

| 维度 | 报法 |
|---|---|
| 原型完整度 | 只报"16 页有页面、有截图、有断言"；这个 100% 不许扩展成"每页 20 项都设计完" |
| 全链路功能 | 3 条闭环 + 7 段链路各一句：通 / 部分 / 未通；不许把页面加权写成"产品 91%" |
| 1:1 生产还原 | 过了哪几道视觉门；像素单独报通过页数 / 16；不写"1:1 完成" |

> **结构覆盖、状态端点、几何门、像素门是四件事**，不许互相替代，也不许写成一个百分比。像素只有同数据、同主题、同尺寸才可比。

## 4. 什么叫"能交货"（对外唯一验收口径）

六条。**1–5 缺一条就不叫能交货；第 6 条决定能不能签字。**

| # | 要能做到 | 判定方式 |
|---|---|---|
| 1 | 连接闭环：串口、TCP、UDP、MQTT、Modbus 能建立、保持、断开、重连，失败原因看得见 | 拿真机走一遍；没有真机的项，在模拟台账里标出来 |
| 2 | 证据闭环：一次会话从进入到导出，收发、解析、异常都在同一条时间线上，能回放 | 随便挑一次会话，导出后换一台机器读回来 |
| 3 | 自动化闭环：规则、脚本、定时、自动响应的动作进入证据链，能重跑、能审计 | 改一条规则，重跑一次，证据里能看到前后差异 |
| 4 | 界面可用：16 页能打开、能操作，双主题、四视口不横向溢出，正常 / 空 / 加载 / 等待 / 错误 / 故障六种状态都能看见，且和设计稿逐页对得上 | 他亲手点 16 页；布局门、状态门、像素门都过 |
| 5 | 能装能卸：干净机器按说明装得上、起得来、卸得掉 | 找一台没装过的机器走一遍；签名未完成要有书面豁免 |
| 6 | 能交：验收单、模拟台账、证据索引齐全，外人能复核 | 把证据包交给没参与的人，他能独立复核 |

> 演示模式、模拟设备、构造报文必须标明，不算第 1 条。结构、状态、几何通过也不算第 4 条——第 4 条要人眼看过。
> 内部门禁（W0–W8、G1–G4、封板条件）只是这六条的证据来源，不另开一套对外说法；冲突时回到 `docs/STATUS.md`。

## 5. 往哪写

| 内容 | 唯一位置 |
|---|---|
| 给他看的一页纸人话进度 | `docs/STATUS.md`（**每轮必须同步**） |
| 代码改动与验收证据、模块进度 | `docs/STATUS.md`（进度）+ `docs/seal/LEDGER.md`（模块台账） |
| 蓝图、阶段门槛、封板条件、技术债 | `docs/BLUEPRINT.md` |
| 模块台账、证据索引、全链路台账 | `docs/seal/LEDGER.md` |
| 变更记录（技术过程、命令、失败） | `CHANGELOG.md` |
| 模拟项 | `docs/simulation-ledger.md` |
| 门禁原始证据 | `dist/verify/`、`dist/gui-audit/`、`dist/*.log` |
| 文档索引 | `docs/INDEX.md` |

不许新建第二份"进度总结"。`docs/STATUS.md` 是唯一人话版；其他文档只引用它，不复述数字。

只改代码不改 `STATUS.md` = 本轮没完成。

## 6. 红线

- 不许把"能看"说成"能改"；不许把"演示模式"说成"接了真设备"；不许把"结构 / 状态 100%"说成"像素 1:1"。
- 不许用没有分母的百分比（如"95% 完成"）。
- 不许在汇报里贴命令、路径、日志、堆栈。
- 不许一次给他超过 1 个需要决策的问题。
- 不许用"环境限制 / 不是我的问题"收尾；要么给替代方案，要么明说"做不到，原因是 X，需要你决定 Y"。
- 不许把待批准草案（如 `docs/R1.0-EXECUTION-PLAN.md`）写成既成任务或既成结论。
- 发送前自查一句：**一个不懂实现的人，30 秒内能不能知道该做什么决定？** 不能就重写。

## 7. 技术规则（写代码时看，不进汇报）

**真值**
- `docs/STATUS.md`：版本、测试基线、三维进度、阻塞的唯一入口。
- `docs/BLUEPRINT.md`：蓝图与门槛；`docs/seal/LEDGER.md`：模块台账、模块进度与证据索引；`docs/STATUS.md`：唯一状态与分子/分母。
- 任何数字冲突：以 `STATUS.md` 为准，回改其他文档；不许留两套。

**治理**
- `governance/00-START-HERE.md`：标准章节 → 现有文档/注册表的唯一映射；不复制 21 份文档。
- `registry/*.json`、`manifests/*.json`：机器可读身份与清单；必须由 `scripts/build_governance_registry.py` 生成，不手改。
- `registry/task-registry.json`、`registry/change-registry.json`：任务与设计变更台账；对外进度仍只认 `docs/STATUS.md`。
- `scripts/governance_check.py`：治理完整性 CLI；报告进 `dist/governance/governance-report.json`。0 FAIL 才算通过；WARN 必须登记真实缺口。

**设计**
- canonical 只有 `design/p8/set-a/index.html` + `SET-A-SPEC.md` + `ALIGNMENT-PROTOCOL.md` + `contracts/*.yaml`（16 份）。
- 不新建第二套设计入口；历史版本只在 `dist/archive/`，不进工作树。
- UI 改动只在既有 Set A 框架内迭代布局与子菜单；不推翻框架样式；业务口径取自 `contracts/*.yaml` 与 `pages.json`，不自造模型。
- 新增 / 改一页：契约、token、状态、截图四样一起交，缺一不算完成。

**生产**
- 资产：`src/protolink/ui/assets/set-a/`（`set-a.css`、`tokens.json`、`pages.json`、`icons.json`、`logo-pl.svg`）。
- 主题由 `src/protolink/ui/theme_qt.py` 的 Palette 生成 `resources/theme_{dark,light}.qss`；不手改 QSS，不在页面里写死颜色。
- **令牌单源**：`tokens.json` 是运行时色板唯一值源；`design_tokens.py` 的 `PALETTE_TOKEN_MAP` 覆盖 Qt Palette 36 字段，`theme_qt.py` 只做字段映射与 QSS 生成。改 tokens 后必须跑 `scripts/verify_theme_tokens.py` 重生成并提交 QSS；W1 校验 36 字段 × 2 主题。
- 16 页注册在 `src/protolink/catalog.py`；页头文案由 `pages.json` 覆盖。

**技术栈**
- Python 3.11–3.13；PySide6 6.8.3；pytest 8.3；依赖只走 `pyproject.toml` + `uv.lock`。
- 不引第二套 UI 框架、不引前端构建链。
- 大文件（`packaging.py`、`theme_qt.py`、`app.py`、`main_window.py`、`serial_panel.py`）只做本批次触碰的局部改动，不做全仓重写。

**验收**
- 像素门：单页 SSIM ≥ 0.90、MAE ≤ 8.0；只有同数据、同主题、同尺寸才可比。
- 结构覆盖、状态端点、几何门、像素门四件事，不许互相替代，不许合成一个分数。
- 模拟项必须进 `docs/simulation-ledger.md`；真机与模拟分列。
- 改 UI 必跑：全量测试、编译、四视口布局、16 页矩阵、96 状态；改主题 / 壳层再加几何门。

**提交**
- 不提交 `.venv/`、`dist/` 运行产物、`workspace/` 运行数据、日志、临时截图；canonical 基线截图除外。
- 一个批次一个主题；UI 改动不与归档、大截图混提。
- 不提交 `.env`、密钥、证书。提交前 `git status` 只剩预期文件。

**常用命令**

```powershell
# 全量自检（正式入口）
.\.venv\Scripts\python.exe scripts\run_full_test_suite.py

# 单跑测试 / 编译门禁
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src

# 根完整性审计（先过这个，再谈技术债）
.\.venv\Scripts\python.exe scripts\audit_root_integrity.py

# 派生注册表统一刷新（可选 --with-contracts 重生成 16 份页面契约）
.\.venv\Scripts\python.exe scripts\refresh_governance.py

# 真值一致性（主线与基线数从 docs/STATUS.md 取当前值，不要照抄旧数）
.\.venv\Scripts\python.exe scripts\verify_canonical_truth.py --expected-mainline <主线> --expected-pytest-count <基线>

# 治理注册表重建 + 完整性检查
.\.venv\Scripts\python.exe scripts\build_governance_registry.py
.\.venv\Scripts\python.exe scripts\governance_check.py

# 令牌单源 / 素材健康 / 密钥扫描 / 归档恢复
.\.venv\Scripts\python.exe scripts\verify_theme_tokens.py --check
.\.venv\Scripts\python.exe scripts\audit_assets.py
.\.venv\Scripts\python.exe scripts\scan_secrets.py
.\.venv\Scripts\python.exe scripts\run_restore_drill.py

# 自动化 / UI 矩阵 / 视觉队列 / 发布登记生成
.\.venv\Scripts\python.exe scripts\build_automation_registry.py
.\.venv\Scripts\python.exe scripts\build_ui_progress.py
.\.venv\Scripts\python.exe scripts\build_visual_repair_queue.py
.\.venv\Scripts\python.exe scripts\build_release_registry.py

# 四视口布局门
.\.venv\Scripts\python.exe scripts\audit_gui_layout.py --output-dir dist\gui-audit\latest

# 生产入口
.\.venv\Scripts\python.exe -m protolink
```

## 8. 开工顺序

1. `docs/HANDOFF.md` —— 跨对话交接：接手顺序、库存、已修根问题、数据边界、下一步；数字快照不替代 `STATUS.md`。
2. `docs/STATUS.md` —— 当前人话状态。
3. `governance/00-START-HERE.md` —— 治理映射与注册表入口。
4. `docs/seal/LEDGER.md` §4 证据索引、§5 全链路台账 —— 上一轮的证据与缺口。
5. `CHANGELOG.md` 最近一节 —— 上一轮实际改了什么、卡在哪。
6. `docs/BLUEPRINT.md` §2–§3 —— 阶段门槛与封板条件。
7. 涉及 UI：`design/p8/SET-A-SPEC.md`、`ALIGNMENT-PROTOCOL.md`、`contracts/*.yaml`。
8. 涉及门禁：`docs/VALIDATION.md`。

`docs/R1.0-EXECUTION-PLAN.md` 是**待批准草案**，不是任务书。批准后先更新 `STATUS.md` 的范围与分母，再排批次。

## 9. 仓库地图（10 秒版）

| 路径 | 是什么 | 能不能改 |
|---|---|---|
| `src/protolink/` | 应用代码：入口、核心、服务、传输、UI | 能，按批次 |
| `tests/` | 回归与验收测试 | 能加；不删既有断言换绿 |
| `scripts/` | 交付验证与工程脚本 | 能改；对外命令名不许私自改 |
| `design/p8/` | canonical 设计与契约 | 只按契约迭代，不新建第二套 |
| `governance/` | 标准章节映射，不复制 21 份文档 | 能改；保持单一映射 |
| `registry/` | 项目/模块/页面/组件/Agent 机器可读身份 | 只由生成器写，不手改 |
| `manifests/` | 素材清单与设计到代码映射 | 只由生成器写，不手改 |
| `docs/` | 状态、蓝图、台账、审计 | 能改；保持单一真值 |
| `dist/` | 本地产物与历史归档 | 不提交，不作为真值 |
| `workspace/` | 运行时工作区 | 不提交，不当源码 |
