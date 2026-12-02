# ProtoLink Documentation Index

## 真值入口（优先）

- `STATUS.md`：**唯一状态入口**；版本、测试基线、三维进度、未完成/阻塞
- `PROGRESS.md`：方向百分比与 16 模块真实进度（结构/像素分开）
- `TRACKING.html`：可视化进度追踪
- `BLUEPRINT.md`：**唯一蓝图入口**；1 运行时 + 3 闭环 + 4 层、7 段全链路、Gate
- `seal/LEDGER.md`：**唯一模块台账/证据索引**；16 模块、全链路台账、P8 证据
- `SET_A_GATE_REPORT.md`：W0–W8 门禁报告
- `CLEANUP-LEDGER.md`：仓库收口与清理台账

## 产品

- `PROJECT_FLOW_2_0.md`：2.0 全链路流程与运行/交付入口
- `FEATURES_2_0.md`：2.0 功能说明
- `ISSUE_REGISTER_2_0.md`：2.0 问题台账
- `DEPENDENCY_AUDIT_2_0.md`：2.0 依赖与兼容性审计
- `PROJECT_BRIEF.md`：产品目标、目标用户、范围与非目标
- `ROADMAP.md`：长期演进方向
- `../CHANGELOG.md`：阶段版本变更记录

## 设计

- `../design/README.md`：canonical 设计入口与历史归档规则
- `../design/p8/SET-A-SPEC.md`：Set A token、布局、状态、页面/Tab
- `../design/p8/ALIGNMENT-PROTOCOL.md`：尺寸真值与验收口径
- `../design/p8/contracts/`：16 份页面契约

## 架构与规范

- `ARCHITECTURE.md`：入口、分层、状态、数据流、异常流、交付边界
- `ERROR_POLICY.md`：日志、异常、错误文案与证据约束
- `IMPORT_EXPORT.md`：导入导出与 manifest 规范
- `EXTENSION_CONTRACT.md`：扩展边界与插件契约

## 状态与任务

- `LONG_TERM_ENGINEERING_PLAN.md`：长期架构、配置、异常、存储、GUI 与演进规划
- `audit/GUI-AUDIT.md`：GUI 审计总报告
- `audit/sections/`：审计分路
- `audit/seal/`：阶段二审计报告、评分卡、交叉矩阵

## 运行与交付

- `VALIDATION.md`：验证矩阵、门禁命令、通过标准
- `RELEASE_CHECKLIST.md`：发布运行手册
- `SMOKE_CHECKLIST.md`：冒烟运行手册
- `NATIVE_INSTALLER_PLAN.md`：原生安装器与签名路线计划
- `NATIVE_INSTALLER_CUTOVER_POLICY.json`：原生安装器 cutover policy 机器可读真值

## 风险与交接

- `RISK_REGISTER.md`：风险清单
- `PROJECT_FLOW_2_0.md`：接手入口与全链路流程

## 归档

- 历史文档（CURRENT_STATE / PROJECT_STATUS / MAINLINE_STATUS / HANDOFF 等）已移到
  `../dist/archive/pre-hygiene-2026-12-02/docs/`；不再作为当前入口。
