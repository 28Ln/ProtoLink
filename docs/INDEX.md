# ProtoLink Documentation Index

> **唯一文档入口。** 当前活动文档只保留一套；历史审计、阶段快照、2.0 过渡文档已移出工作树，需要追溯时走 Git 历史或 `dist/archive/convergence-2026-12-02/`。
> 状态数字只认 `STATUS.md`；蓝图只认 `BLUEPRINT.md`；模块台账只认 `seal/LEDGER.md`。本文件只做目录，不复制进度数字。

## 真值入口（优先）

- `STATUS.md`：**唯一状态入口**；版本、测试基线、三维进度、未完成/阻塞
- `HANDOFF.md`：**跨对话 AI 交接**；接手顺序、库存、已修根问题、数据边界、下一步；数字快照不替代 `STATUS.md`
- `PROGRESS.md`：方向百分比与 16 模块真实进度（结构/像素分开）
- `TRACKING.html`：可视化进度追踪（只读视图）
- `BLUEPRINT.md`：**唯一蓝图入口**；1 运行时 + 3 闭环 + 4 层、7 段全链路、阶段门槛
- `seal/LEDGER.md`：**唯一模块台账/证据索引**；16 模块、全链路台账、P8 证据
- `CLEANUP-LEDGER.md`：仓库收口、历史归档与唯一性规则
- `AUDIT.md`：根完整性审计（当前时点根检查，不替代 STATUS）

## 治理入口（标准映射，不复制 21 份文档）

- `../governance/00-START-HERE.md`：**治理总入口**；标准章节 → 现有文档/注册表映射
- `../registry/project-manifest.json`：项目唯一身份、入口、依赖、接口
- `../registry/module-registry.json`：16 模块 ID 与页面/面板映射
- `../registry/ui-registry.json`：16 页面 ID、版本、状态、截图、契约（标准名 `prototype-manifest.json`）
- `../registry/component-registry.json`：13 个公共组件 ID 与代码位置
- `../registry/task-registry.json`：11 项真实批次（8 完成、3 进行中）、负责人、状态、依赖
- `../registry/change-registry.json`：设计/契约/计量变更 ID、影响页面、同步状态
- `../registry/automation-registry.json`：13 项业务自动化/治理门禁入口、触发、测试与证据
- `../registry/ui-progress-registry.json`：16 页 × W0–W8 进度矩阵（状态镜像）
- `../registry/release-registry.json`：发布候选、产物、签名与干净机证据（当前 NOT_READY）
- `../manifests/asset-manifest.json`：172 项素材哈希、尺寸、引用、许可状态（全部项目自有）
- `../manifests/design-to-code-map.json`：16/16 页面设计与代码映射
- `../design/p8/prototype-coverage.json`：15 个产品页 × 20 项的唯一分母
- `../design/p8/PROTOTYPE-COVERAGE-SPEC.md`：20 项定义、等级与当前覆盖
- `ASSET-LICENSE-POLICY.md`：素材许可依据与第三方边界
- `AUTOMATION-REGISTRY.md`：自动化注册表的人类可读视图（生成物）
- `UI-PROGRESS-MATRIX.md`：16 页 × 9 阶段矩阵（生成物）
- `VISUAL-REPAIR-QUEUE.md`：像素修复队列与差异图入口（生成物）
- `RELEASE-REGISTRY.md`：发布登记的人类可读视图（生成物）
- `../scripts/governance_check.py`：治理完整性 CLI；报告写入 `../dist/governance/`
- `../scripts/prototype_coverage.py`：严格覆盖计数；报告 `../dist/governance/prototype-coverage.json`

## 当前计划与执行

- `GOVERNANCE-GAP-ANALYSIS.md`：治理标准逐章差距、验收 A–H 与 P0–P4 优先级
- `GOVERNANCE-IMPLEMENTATION-PLAN.md`：治理实施阶段、P0–P4 结果与剩余产品级事项
- `R1.0-EXECUTION-PLAN.md`：R1.0 收口方案（**待批准草案**，不是任务书）
- `WORKFLOW_SET_A_1TO1.md`：Set A 1:1 执行顺序与阶段门槛
- `DEMO-SCRIPT.md`：演示路径与讲解口径
- `simulation-ledger.md`：模拟项台账（真机与模拟分列）

## 产品与架构

- `PROJECT_BRIEF.md`：产品目标、目标用户、范围与非目标
- `ARCHITECTURE.md`：入口、分层、状态、数据流、异常流、交付边界
- `ERROR_POLICY.md`：日志、异常、错误文案与证据约束
- `IMPORT_EXPORT.md`：导入导出与 manifest 规范
- `EXTENSION_CONTRACT.md`：扩展边界与插件契约
- `ROADMAP.md`：长期演进方向
- `RISK_REGISTER.md`：风险清单
- `../CHANGELOG.md`：阶段版本变更记录

## 设计与原型

- `../design/README.md`：canonical 设计入口与历史归档规则
- `../design/p8/SET-A-SPEC.md`：Set A token、布局、状态、页面/Tab
- `../design/p8/PROTOTYPE-COVERAGE-SPEC.md`：20 项覆盖定义与当前 60/300
- `../design/p8/prototype-coverage.json`：唯一 20 项分母
- `../design/p8/ALIGNMENT-PROTOCOL.md`：尺寸真值与验收口径
- `../design/p8/contracts/`：16 份页面契约

## 运行与交付

- `VALIDATION.md`：验证矩阵、阶段命令、通过标准
- `RELEASE_CHECKLIST.md`：发布运行手册
- `SMOKE_CHECKLIST.md`：冒烟运行手册
- `NATIVE_INSTALLER_PLAN.md`：原生安装器与签名路线计划
- `NATIVE_INSTALLER_CUTOVER_POLICY.json`：原生安装器 cutover policy 机器可读真值

## 历史与归档

- 2026-12-02 收敛前归档：`../dist/archive/convergence-2026-12-02/`
- 2026-12-02 收口前归档：`../dist/archive/pre-hygiene-2026-12-02/`
- 历史文档不再进入工作树；需要查阅时从归档或 Git 历史取，不复制回 `docs/`。
