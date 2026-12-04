# ProtoLink Documentation Index

> **唯一文档入口。** 一个事实只放一份文件；新增文档必须先登记，能合并的不新建。
> 版本：`2.0`　维护责任：MainAgent（文档）　最后更新：2026-12-04
> 当前活动文档：15 份（含本索引）。历史审计、阶段快照、2.0 过渡文档只在 `dist/archive/` 与 Git 历史中追溯，不回迁工作树。

## 真值与状态（3 份）

- `STATUS.md`：**唯一状态入口**；版本、测试基线、分项进度、门禁、阻塞、下一步
- `BLUEPRINT.md`：**唯一蓝图入口**；目标、用户、非目标、架构、阶段门槛、封板条件、技术债、长期方向
- `HANDOFF.md`：跨对话交接；接手顺序、库存、数据边界、下一步；不复述数字

## 台账与治理（2 份）

- `seal/LEDGER.md`：**唯一模块台账**；16 模块、模块进度、证据索引、7 段链路台账
- `../governance/00-START-HERE.md`：**唯一治理入口**；标准 21 章映射、阶段、差距、风险、卫生规则、根审计快照

## AI 协议细节（1 份）

- `governance/AGENTS-DETAILS.md`：旧版 AGENTS 协议全文（V2.0-Core 压缩前的技术规则与命令），只作查阅，不是入口

## 验收与交付（5 份）

- `VALIDATION.md`：验证命令、门禁口径、通过标准、演示路径
- `RELEASE_CHECKLIST.md`：发布运行手册（产品打包直接读取）
- `SMOKE_CHECKLIST.md`：冒烟运行手册（产品打包直接读取）
- `NATIVE_INSTALLER_PLAN.md`：原生安装器与签名路线
- `NATIVE_INSTALLER_CUTOVER_POLICY.json`：安装器切换策略的机器可读真值

## 契约与边界（2 份）

- `EXTENSION_CONTRACT.md`：扩展边界、兼容策略、错误处理策略、导入导出与清单规范
- `ASSET-LICENSE-POLICY.md`：素材许可依据与第三方边界

## 计划与模拟（2 份）

- `R1.0-EXECUTION-PLAN.md`：R1.0 收口方案（**待批准草案**，不是任务书）
- `simulation-ledger.md`：模拟项台账（真机与模拟分列）

## 机器真值

- `../registry/project-manifest.json`：项目唯一身份、入口、依赖、接口
- `../registry/module-registry.json`：16 模块 ID 与页面/面板映射
- `../registry/agent-registry.json`：单 Agent 身份、职责、权限、输入输出
- `../registry/ui-registry.json`：16 页面 ID、版本、状态、截图、契约
- `../registry/component-registry.json`：13 个公共组件 ID 与代码位置
- `../registry/task-registry.json`：11 项任务、负责人、状态、依赖
- `../registry/change-registry.json`：3 项设计/契约/计量变更
- `../registry/automation-registry.json`：13 项业务自动化与治理门禁
- `../registry/ui-progress-registry.json`：16 页 × 9 阶段矩阵
- `../registry/release-registry.json`：发布候选、产物、签名与干净机证据
- `../manifests/asset-manifest.json`：172 项素材哈希、尺寸、引用、许可
- `../manifests/design-to-code-map.json`：16/16 页面设计与代码映射
- `../design/p8/prototype-coverage.json`：15 个产品页 × 20 项的唯一分母
- `../design/p8/PROTOTYPE-COVERAGE-SPEC.md`：20 项定义、等级与当前覆盖

## 设计与原型

- `../design/README.md`：canonical 设计入口与历史归档规则
- `../design/p8/SET-A-SPEC.md`：Set A token、布局、状态、页面/Tab
- `../design/p8/ALIGNMENT-PROTOCOL.md`：尺寸真值与验收口径
- `../design/p8/WORKFLOW_SET_A_1TO1.md`：UI 1:1 对齐 V2 工作流（当前执行入口）
- `../design/p8/contracts/README.md`：合同分层（normative 设计真值 / implementation 代码快照 / 根 legacy）
- `../design/p8/contracts/normative/`：规范合同与 JSON Schema；当前 `serial_studio.yaml` 已完成 normal/empty 声明
- `../design/p8/reference/`、`../design/p8/fixtures/`：真实视口 reference 与设计 fixture（含 SHA256）
- `../design/p8/verify/`：reference 提取、合同 lint、九维对齐 verifier、像素门

## 历史与归档

- 2026-12-02 收敛前归档：`../dist/archive/convergence-2026-12-02/`
- 2026-12-02 收口前归档：`../dist/archive/pre-hygiene-2026-12-02/`
- 历史文档不进入工作树；需要查阅时从归档或 Git 历史取，不复制回 `docs/`。
