# ProtoLink 治理实施方案与执行结果

> 依据：《AI 多项目统一工程治理标准 V1.0》
> 最后更新：2026-12-03
> 原则：先审计、再差距、再改造；不破坏现有业务；不新建第二套应用；已有等效物优先映射整合。
> 状态数字只认 `docs/STATUS.md`；本文件只保留治理实施阶段与产物。

## 1. 实施策略

- **增量治理层，先收敛入口。** `registry/`、`manifests/`、`governance/` 是机器可读层；`docs/` 只保留 `docs/INDEX.md` 列出的活动文档；历史审计、阶段快照、2.0 过渡文档归档到 `dist/archive/convergence-2026-12-02/`。
- **生成而非手填。** 注册表从 `catalog.py`、`pages.json`、`contracts/*.yaml`、`shots/manifest.json` 等源文件生成；手改 JSON 一律视为漂移。
- **未知就登记未知。** `UNSPECIFIED`、`UNVERIFIED`、`REVIEW`、`NOT_READY` 是合法状态；不编造许可、真机、签名、像素通过。
- **每批一个主题。** 治理层不跟 UI 改动、归档、大截图混提。

## 2. 阶段与状态

| 阶段 | 内容 | 状态 | 产物 |
|---|---|---|---|
| Phase 0 | 全面审计，不改文件 | 已完成 | `docs/AUDIT.md` |
| Phase 1 | 差距分析 | 已完成 | `docs/GOVERNANCE-GAP-ANALYSIS.md` |
| Phase 2 | 方案与注册表设计 | 已完成 | 本文件 + `governance/00-START-HERE.md` |
| Phase 3-P0 | 项目身份、模块/页面/契约/组件/素材 ID、唯一性 | 已完成 | `registry/*.json`、`manifests/*.json` |
| Phase 3-P1 | 契约版本、任务注册、设计变更注册 | 已完成 | `registry/task-registry.json`、`registry/change-registry.json`、契约字段 |
| Phase 3-P2a | 严格覆盖重算、素材许可 | 已完成 | `design/p8/prototype-coverage.json`、`docs/ASSET-LICENSE-POLICY.md` |
| Phase 3-P2b | token 单源、运行时 Palette、QSS 生成 | 已完成 | `scripts/verify_theme_tokens.py`、`tests/test_theme_token_single_source.py` |
| Phase 3-P2c | 素材重复/未引用/字体/图标审计 | 已完成 | `scripts/audit_assets.py`、`dist/governance/asset-health.json` |
| Phase 3-P3 | 自动化注册、UI 进度矩阵、视觉修复队列 | 已完成（结构） | `registry/automation-registry.json`、`registry/ui-progress-registry.json`、`docs/VISUAL-REPAIR-QUEUE.md` |
| Phase 3-P4 | 发布记录、密钥扫描、恢复演练 | 已完成（结构） | `registry/release-registry.json`、`dist/governance/secret-scan.json`、`dist/governance/restore-drill.json` |
| Phase 4 | 自动化验证接入 CI | 已接入覆盖审计 + 治理检查；新增治理脚本待纳入 CI | `scripts/prototype_coverage.py`、`scripts/governance_check.py` |
| Phase 5 | 交付报告 | 未开始 | 最终治理交付包 |

## 3. P0/P1 已落地

| 产物 | 作用 | 验证 |
|---|---|---|
| `registry/project-manifest.json` | 项目唯一身份、入口、依赖、接口、治理版本 | `governance_check.py` GOV-001/002/003 |
| `registry/module-registry.json` | 16 模块 ID、key、名称、阶段、验收、页面/面板 | GOV-010/011 |
| `registry/agent-registry.json` | 单 Agent 身份、职责、权限、输入/输出 schema | GOV-060 |
| `registry/component-registry.json` | 13 个公共组件 ID、代码位置、状态 | GOV-040/041 |
| `registry/ui-registry.json` | 16 页面 ID、路由、版本、状态、截图/页、契约、token 版本 | GOV-020–025 |
| `manifests/asset-manifest.json` | 172 项素材 ID、哈希、尺寸、引用页、许可状态 | GOV-030–034 |
| `manifests/design-to-code-map.json` | 16/16 页面 → 面板/契约/截图/测试映射 | GOV-050–052 |
| `scripts/build_governance_registry.py` | 从源文件重建注册表 | 可重复执行 |
| `scripts/governance_check.py` | 真实 CLI 检查器，输出 PASS/WARN/FAIL 与证据 | `dist/governance/governance-report.json` |
| `governance/00-START-HERE.md` | 标准 21 章 → 现有文档映射 | GOV-070/071/072 |
| 16 份 `design/p8/contracts/*.yaml` | `contract_id`、`version`、`producer`、`consumer`、`compatibility` | GOV-027/028 |
| `registry/task-registry.json` | 11 项真实批次，8 完成、3 进行中 | GOV-061 |
| `registry/change-registry.json` | 设计/契约/计量变更记录，不冒充 UI 设计变更 | GOV-062 |

## 4. P2b–P4 执行结果

| 项 | 结果 | 证据 |
|---|---|---|
| token 单源 | `tokens.json` dark/light 各 38 键，覆盖 Palette 36 字段；72/72 检查通过；QSS 与生成结果一致 | `design/p8/verify/set-a-tokens.json` |
| 素材健康 | 172 项、172 唯一哈希、0 重复、0 未引用、0 字体/图标缺口；截图 145 与资产包一致 | `dist/governance/asset-health.json` |
| 自动化注册 | 13 项（业务 6、治理 7），入口全部存在 | `registry/automation-registry.json` |
| UI 进度矩阵 | 16 页 × 9 阶段，0 缺列；全阶段通过 0/16 | `registry/ui-progress-registry.json` |
| 视觉修复队列 | 16 页全部 OPEN；P0 4、P1 6、P2 6；附最差对差异图 | `docs/VISUAL-REPAIR-QUEUE.md` |
| 发布登记 | `REL-PL-0.2.5-DEV` 为 `NOT_READY`，无产物、`UNSIGNED`、干净机未验 | `registry/release-registry.json` |
| 密钥扫描 | 326 个跟踪文本文件，0 高置信、0 待复核 | `dist/governance/secret-scan.json` |
| 归档恢复 | 30/30 文件，0 哈希不符 | `dist/governance/restore-drill.json` |

> 这些结果只表示治理基础与证据层完成，不表示六条对外验收通过；W4/W5/W6 仍是 1:1 的硬阻塞。

## 5. 后续产品级工作

1. 统一生产/原型 fixture，再重跑像素门；当前 0/16 不是“修图”能解决。
2. W5 其余 15 页逐页重建；W4 Dashboard 单页仍未过 0.90/8.0。
3. W2 13 组件 × 6 状态矩阵、W6 loading/error 业务可达路径。
4. 16 份契约的输入/输出 schema 与校验规则。
5. 组件级设计到代码映射，从公共壳层推进到页面级。
6. 正式签名、时间戳、干净机安装/卸载与发布产物。
7. 真机、弱网、50k/100k 规模证据。

## 6. 风险与控制

| 风险 | 控制 |
|---|---|
| 新增注册表变成“第三套真值” | 注册表由源文件生成；`governance_check.py` 校验；STATUS 仍是状态唯一入口 |
| 手工改 JSON 让检查变绿 | 只允许改生成器/源文件；检查报告留证据 |
| 治理层拖慢交付 | P0–P4 结构已完成；产品级事项按批次推进，不阻塞 R1.0 收口 |
| 伪造素材许可/视觉通过 | 未知标 `UNSPECIFIED`/`FAIL`；检查器 WARN/FAIL 不隐藏 |
| 目录扩散 | 只增加 `registry/`、`manifests/`、`governance/` 三个治理层；不复制 21 份文档 |

## 7. 当前退出标准

- `scripts/governance_check.py` 0 FAIL；当前 43 PASS / 0 WARN / 0 FAIL。
- 16/16 页面、16 个模块、16/16 契约、172/172 素材可追溯。
- 严格覆盖可复算：产品页 60/300，`event_waveform` 7/20；L3/L4 仍为 0。
- `docs/INDEX.md` 能进入治理入口。
- 不修改业务代码、不删除现有文件、不伪造任何状态。
- 主线口径：`PL-014` 作为交付工作包，`R1.0` 作为执行线；1:1 对外数字是否继续按 25% 待拍板。
