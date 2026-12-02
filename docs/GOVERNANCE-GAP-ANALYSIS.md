# ProtoLink 治理差距分析（Phase 1）

> 依据：《AI 多项目统一工程治理标准 V1.0》
> 日期：2026-12-02
> 范围：`C:\Users\Administrator\Desktop\ProtoLink` 当前工作树
> 方法：先读标准，再对照仓库现有文件、注册表、门禁证据；不修改业务代码，不伪造未知状态。

## 1. 结论

- **P0 身份 / 注册 / 唯一性：已落地（项目本地层）。** 项目、16 模块、16 页面、16 数据契约、13 组件、172 项素材、16/16 设计与代码映射都有稳定 ID；检查脚本可重复执行。
- **P1 数据契约 / Agent / 任务：基础层完成，契约内容仍缺。** 16 份页面契约已有编号、版本、生产方、使用方、兼容性；任务与设计变更注册已建；契约内的输入/输出 schema 与校验规则仍缺；当前是单 Agent，跨 Agent 调用协议不适用。
- **P2 设计系统 / 正式原型 / 素材 / 代码映射：页面级通过，系统级部分完成。** 原型唯一源和页面级映射已登记；严格 20 项覆盖已重算为产品页 60/300、`event_waveform` 7/20；素材许可已按 `Proprietary` 登记；token 仍不是运行时唯一源，组件级映射只到公共壳层。
- **P3 自动化 / UI 进度 / 视觉回归：有门禁，无治理闭环。** 546 项自检、96/96 状态、布局门可用；像素门 0/16，fixture 不一致；没有 automation 注册表和统一 UI 进度看板。
- **P4 发布 / 备份 / 安全：未完成。** 无 MSI、无证书、WiX 缺失；没有发布记录绑定设计/素材版本；没有恢复演练与密钥扫描证据。

当前治理检查：**37 PASS / 0 WARN / 0 FAIL，overall=PASS**。这只表示注册层检查通过；六条对外验收仍是 0 完成 / 5 一半 / 1 没开始，不能把治理检查 PASS 说成产品可交。

## 2. 逐章差距

| 标准区域 | 要求 | 当前事实 | 状态 | 证据 / 下一步 |
|---|---|---|---|---|
| 项目身份 | 唯一 `project_id`、名称、类型、版本、状态、入口 | `PRJ-PROTOLINK-001` / `protolink` / `0.2.5` / `ACTIVE` / `src/protolink/app.py` | PASS | `registry/project-manifest.json`；创建时间是从 `PROJECT_BRIEF.md` 推断，已标注 |
| 统一命名 | 项目/模块/页面/组件/素材/契约/任务/发布等 ID | 模块、页面、契约、组件、素材、任务、契约变更已有 ID；验收、发布尚无 ID | PARTIAL | 需补 `QA-*`、`REL-*`；不先造空号 |
| 项目注册中心 | 全局 + 项目本地两层，本地可缓存 | 只有项目本地 `registry/`；没有全局注册中心 | PARTIAL（全局 N/A） | 本地已建；全局接口留空，禁止私建不兼容全局注册 |
| Agent 治理 | agent_id、职责、权限、输入/输出 schema、调用协议 | 单 Agent `AGT-PL-001`，有职责/权限/输入输出 schema；无跨 Agent 调用 | PARTIAL（跨 Agent N/A） | `registry/agent-registry.json`；当前 `execution_mode=single-agent`，不猜测调用 |
| 文档体系 | 建议 00–20 共 21 份，已有等效文档优先整合 | 用一份映射表对接现有文档；没有复制 21 份 | PASS（映射）/ PARTIAL（缺口） | `governance/00-START-HERE.md`；缺口见本文件第 3 节 |
| 数据契约 | contract_id、版本、生产者/消费者、schema、兼容性 | 16 份页面 YAML 已有 `contract_id`、`version`、`producer`、`consumer`、`compatibility`；输入/输出 schema 与校验规则未进 YAML | PARTIAL | `DC-PL-001`–`DC-PL-016`；下一步补 schema/validation，不破坏现有解析 |
| 版本治理 | 代码/设计/素材/契约版本可追溯 | 有 git 标签、CHANGELOG、RELEASE_CHECKLIST；发布记录未绑定 design/assets 版本 | PARTIAL | 无 `REL-*` 记录；P4 补发布记录 |
| 自动化治理 | automation_id、触发、权限、重试、日志 | 有 CI、全量自检、布局/像素门；无 automation 注册表 | PARTIAL | `scripts/run_full_test_suite.py`、`scripts/governance_check.py`；P3 补注册表 |
| 备份与恢复 | 代码/配置/数据/原型/素材/注册表备份与恢复流程 | 有 `dist/archive/`、git 标签、清理台账；无恢复演练 | PARTIAL | 需一次“从归档恢复并校验哈希”的演练记录 |
| 验收 | A–H 八类验收，状态只能 PASS/PARTIAL/FAIL/BLOCKED/N/A | 六条对外验收 0/6 可交；像素 0/16；安装器未完成 | PARTIAL | 见第 4 节；不把结构完成说成交付完成 |
| 设计系统 | token 唯一权威定义；组件有 ID/属性/状态/代码位置 | `tokens.json`、`set-a.css`、`index.html` 内联 CSS、`theme_qt.py` 四处颜色；运行时 70 个 hex / 64 唯一，仅 12 个受 token 约束 | FAIL（单源） | P2 先把 token 生成链接到 `theme_qt.py`，再谈 1:1；当前不能声称“改 tokens 就改应用” |
| 正式原型 | 唯一 `prototype-manifest.json`，页面有版本/状态/截图/组件/素材 | `registry/ui-registry.json` 已登记 16 页、版本、状态、8 张截图/页、组件、素材、token 版本；严格 20 项为产品页 60/300、`event_waveform` 7/20 | PASS（结构）/ PARTIAL（覆盖） | 15 页 `APPROVED`，`event_waveform` 为 `REVIEW`；L3/L4 仍为 0 |
| 素材治理 | asset_id、哈希、尺寸、来源、许可、引用页、重复/缺失检查 | 172 项已哈希；145 张截图、16 契约、11 项设计/生产资产；许可全部 `Proprietary`，第三方 0；重复/未使用/字体图标缺口尚未报告 | PARTIAL | `manifests/asset-manifest.json`、`docs/ASSET-LICENSE-POLICY.md`；下一步补重复/未使用/字体图标报告 |
| 设计到代码 | 每页映射原型→页面 ID→路由→组件→CSS/token→素材→接口→交互→测试→验收 | 16/16 页面有 panel、contract、8 张截图、测试文件；组件只映射公共壳层 | PASS（页面级）/ PARTIAL（组件级） | `manifests/design-to-code-map.json`；下一步补每页组件清单 |
| 响应式与交互 | Desktop/Laptop/Tablet/Mobile；组件状态齐全 | 4 视口、2 主题、96/96 状态、236/236 布局断言、119/119 交互断言 | PARTIAL | 原型证据齐；生产 1180 右栏 238 vs 原型 246，未逐页复验 |
| 设计变更 | change_id、old/new version、影响组件/素材/token、同步状态 | `registry/change-registry.json` 已有 2 项：契约元数据、覆盖/素材元数据；均不冒充 UI 设计变更 | PASS（结构） | `CHG-2026-12-02-001`、`CHG-2026-12-02-002` |
| UI 进度 | 每页 9 个阶段分别记录，禁止凭感觉填完成率 | 每页已登记原型/实现/视觉/功能/响应式/验收状态；严格 300 项分母已重算为 60/300 | PARTIAL | `registry/ui-registry.json`、`dist/governance/prototype-coverage.json`；9 阶段看板仍未建 |
| 视觉回归 | 读批准原型→定页面/视口/数据→截图→对比→差异→修复→复验 | 有像素门与截图；0/16 通过，fixture 不一致；SSIM 0.21 / MAE 11.9 | FAIL | P2 先统一 fixture，再谈像素门；视觉不能替代功能测试 |
| 发布 | release_id、代码/设计/素材/契约版本、测试结果、状态 | 无 MSI、无证书、WiX 缺失；无 `REL-*` 记录 | FAIL | P4；当前只能交内部 RC，不能交公开签名安装包 |
| 安全 | 密钥/Token/密码/凭证不入库、不入日志 | 未做密钥扫描证据；`.env` 是否被跟踪未验证 | PARTIAL | P4 补 `git ls-files` 密钥扫描与日志检查；不在报告里写任何密钥 |
| 标准同步 | 记录 governance_version，升级时做影响分析 | 已记录 `1.0.0`；无升级流程/例外登记 | PARTIAL | P4 补升级检查清单；例外必须写原因/影响/复审时间 |

## 3. 文档缺口（不重复创建）

标准建议 21 份，但本仓库已有等效物。真正缺的是：

1. `05-TASK-COORDINATION`：已补任务注册表（7 项真实批次）；跨 Agent 执行仍 N/A。
2. `06-DATA-CONTRACT` 的 schema/validation：16 份 YAML 已有 `contract_id`、`version`、`producer/consumer`、`compatibility`；输入/输出 schema 与校验规则仍未进 YAML。
3. `07-VERSION` 的发布记录：没有 `REL-*` 把代码、设计、素材、契约绑在一起。
4. `08-AUTOMATION` 的 automation 注册表：脚本存在，但没有 owner/trigger/retry/timeout/logging 登记。
5. `09-BACKUP` 的恢复演练：有归档，没有“恢复后哈希一致”的证据。
6. `20-DESIGN-CHANGELOG`：已建变更注册表并登记 1 项契约元数据变更；尚无 UI 设计变更。
7. `19-UI-PROGRESS` 的严格分母：已按 `shots/manifest.json` 重算 15 页 × 20 项 = 60/300，`event_waveform` 7/20；旧“2–3%”作废。

## 4. 验收 A–H 现状

| 验收类 | 状态 | 说明 |
|---|---|---|
| A 项目治理 | PARTIAL | 身份/注册/本地唯一性已建；任务/契约变更 ID 已建；验收/发布 ID 未建 |
| B Agent 治理 | PARTIAL | 单 Agent 已登记；跨 Agent 调用 N/A，未伪造 |
| C 数据治理 | PARTIAL | 16 契约已有编号/版本/生产方/使用方/兼容性；输入输出 schema/校验规则未进 YAML |
| D 设计治理 | PARTIAL | 唯一原型源 + 页面注册已建；token 单源未完成 |
| E 素材治理 | PARTIAL | 172 项哈希与许可已完成；重复、未使用、字体/图标缺口报告未完成 |
| F 前端实现 | PARTIAL | 16 页面板存在；组件级映射、生产 1:1 未完成 |
| G 视觉与功能验收 | FAIL | 像素 0/16；功能闭环不单独给百分比；六条验收 0/6 |
| H 发布与持续维护 | FAIL | 无签名安装包、无发布记录、无恢复演练 |

## 5. 优先级

### P0（本轮已完成）
- 项目身份 `PRJ-PROTOLINK-001`。
- 16 模块、16 页面、16 契约、13 组件、172 素材的稳定 ID。
- 页面 ↔ 面板 ↔ 契约 ↔ 截图 ↔ 测试的 16/16 映射。
- 可重复的生成器与检查器；唯一性/路径/哈希检查。
- 治理入口映射，避免 21 份重复文档。

### P1（本批已完成 1–5）
1. 已完成：16 份契约补 `contract_id`、`version`、`producer/consumer`、`compatibility`，现有解析保持兼容。
2. 已完成：任务注册表 `TASK-2026-12-02-001`–`007`，只登记当前真实批次。
3. 已完成：设计变更注册表，已有 2 条；均不冒充 UI 设计变更。
4. 已完成：`governance_check.py` 的 GOV-073 检查“注册表与 STATUS/PROGRESS 关键计数一致”。
5. 已完成：治理检查已接入 CI。

### P2（设计与素材）
1. 未完成：统一 token 单源：让 `theme_qt.py` 从 token 生成运行时色板，或明确声明两套并建立映射校验；在完成前不许说“改 tokens 就改应用”。
2. 已完成：按 `shots/manifest.json` 重算 15 页 × 20 项覆盖，产品页 60/300，`event_waveform` 7/20；旧“2–3%”作废。
3. 部分完成：172 项素材许可已按 `Proprietary` 登记；重复检测、未使用素材、字体/图标缺口报告仍未做。
4. 未完成：补每页组件清单，把组件级映射从“公共壳层”推进到页面级。

### P3（自动化与视觉）
1. 统一像素 fixture，再重跑 16 页像素门；当前 0/16 不是“修图”能解决。
2. 建 automation 注册表，登记 4 个无引用脚本的去留。
3. 建 UI 进度看板与每页 9 阶段状态，禁止手填百分比。
4. 把全量自检从 12.5 分钟压到可接受范围，或拆分快速/全量入口。

### P4（发布与持续治理）
1. WiX + 证书 + 签名 MSI；没有就书面豁免，不假装可交。
2. 建 `REL-*` 发布记录，绑定代码/设计/素材/契约版本。
3. 做一次归档恢复演练并记录哈希。
4. 密钥扫描、日志脱敏、备份策略、标准升级流程。

## 6. 本轮没有做的事

- 没有改业务代码、UI 布局、颜色、原型。
- 没有重新生成全部契约内容；只插入元数据字段，避免无关 diff。
- 没有删除或重命名任何现有文件。
- 没有创建 21 份治理文档。
- 没有伪造第三方许可；项目自有素材按 `pyproject.toml` 的 `Proprietary` 声明登记，第三方素材仍为 0。
- 没有伪造真机、签名、视觉验收或发布状态。
- 没有替用户决定主线 A/B；主线仍是待拍板项。
