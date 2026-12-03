# ProtoLink Risk Register

Last updated: 2026-12-03

## 风险清单

### R-001 Bundled Runtime 体积仍偏大
- Level: High
- Category: Delivery
- Trigger: 发布包继续扩张或引入更多环境级依赖
- Impact: 交付体积、下载成本、安装时间、维护成本上升
- Current control: 已完成第一轮 package slimming，并具备 verify/install 回归
- Evidence: 当前 portable / installer 包仍以 bundled runtime 为核心
- Next action: 在 `PL-014` 中把原生安装器路线作为下一阶段目标
- Residual risk: Medium

### R-002 尚未具备原生签名安装器
- Level: Medium
- Category: Delivery
- Trigger: 对外正式发布或企业内部分发要求提高
- Impact: 安装信任度、系统兼容性、交付口径受限
- Current control: 现有 installer package 可安装、可验证、可卸载
- Evidence: 当前交付能力仍是 bundled-runtime clean-machine runnable delivery
- Next action: 在 `PL-014` 中推进 native installer / signing 路线
- Residual risk: Medium

### R-003 脚本能力不是不受信沙箱
- Level: High
- Category: Security / Runtime Boundary
- Trigger: 将脚本能力误用为通用扩展执行环境
- Impact: 安全边界被误判，导致风险承诺过度
- Current control: 仅支持受控脚本宿主，文档明确非目标
- Evidence: 当前仅做受控 builtins 与超时，不提供系统级隔离
- Next action: 在 handoff、README、架构文档中持续明确边界
- Residual risk: Medium

### R-004 关闭 / 清理路径的异常证据仍需继续扩展
- Level: Medium
- Category: Observability
- Trigger: 资源释放、关闭、卸载路径出现异常
- Impact: 问题复盘与交付诊断困难
- Current control: 已有 runtime/config failure evidence 基线；release-preflight 已拦截记录到的 service close failures
- Evidence: 关键 session service 的 shutdown / close 失败已进入统一 evidence，但安装/卸载与更多清理路径仍需继续覆盖
- Next action: 在后续主线中继续扩展交付链与清理路径 evidence
- Residual risk: Medium

### R-005 插件 / 扩展接入边界仍未进入运行时装载阶段
- Level: Medium
- Category: Extensibility
- Trigger: 新增协议、插件或外部扩展需求进入主线
- Impact: 扩展实现分叉，维护成本上升
- Current control: 已具备正式 `EXTENSION_CONTRACT` 文档、workspace/plugins manifest discovery、静态校验、descriptor listing、loading plan、显式 Class A runtime loading CLI 与 preflight runtime gate
- Evidence: 当前已进入 Class A 显式受控装载阶段，并已纳入 release-preflight / failure evidence；但 Class B / Class C runtime activation、自动激活、生命周期治理与 SDK 化仍未完成
- Next action: 在 `PL-015` 中推进 runtime governance、Class B review workflow、lifecycle model 与扩展生命周期治理
- Residual risk: Medium

### R-006 历史文档回潮形成第二真值
- Level: High
- Category: Governance
- Trigger: 旧审计、阶段快照、2.0 过渡文档被重新当作当前入口
- Impact: 主线、原型分母、1:1 数字再次分叉，对外口径不可复核
- Current control: `docs/INDEX.md` 只保留活动文档；历史文档归档到 `dist/archive/convergence-2026-12-02/`；治理检查 43 项 PASS；根完整性审计 22 项 PASS
- Evidence: 2026-12-02 收敛批次；`docs/STATUS.md` 为唯一状态入口，`governance/00-START-HERE.md` 为唯一治理入口
- Next action: 新文档必须先登记到 `docs/INDEX.md`；不得复制 `STATUS` 的进度数字
- Residual risk: Low
