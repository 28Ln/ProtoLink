# ProtoLink Extension Contract

Last updated: 2026-12-03
版本：`1.1`　维护责任：MainAgent（扩展契约）　最后更新：2026-12-03（补错误处理策略、导入导出与清单规范）

## 1. Purpose

本文定义 ProtoLink 的正式扩展契约，明确：

- 哪些边界允许扩展
- 插件可以声明哪些能力
- 插件如何被发现、校验、装载、启动、停止、卸载
- 插件如何接入 workspace / logs / exports / script host / UI
- 插件的安全边界、版本边界和向后兼容要求

本文是工程约束，不是概念说明。任何插件机制实现、插件接入、插件验收、插件发布都必须以本文为准。

## 2. Current state

ProtoLink 当前已经具备以下事实基础：

- 工作区内存在 `workspace/plugins/` 保留目录
- workspace 是配置、日志、脚本、抓包、导出的统一归属
- 运行日志采用 `workspace/logs/transport-events.jsonl`
- failure evidence 采用 `workspace/logs/runtime-failure-evidence.jsonl`
- 导出与交付产物必须带 manifest，并声明 `format_version`
- UI / application / core / transport 已形成分层

当前版本尚未提供“无限制第三方插件动态加载承诺”。在 `PL-015` 完成前，外部插件属于受控扩展，不是“任意 Python 包接入即受支持”的开放生态。

## 3. Design principles

### 3.1 Single source of truth
- 原始字节、结构化日志、workspace 产物是事实源。
- 插件不得绕过正式日志、导出、工作区结构建立平行事实源。

### 3.2 Stable boundary first
插件必须优先扩展以下稳定边界：
- transport boundary
- application service boundary
- import/export boundary
- module/panel boundary
- script host integration boundary

禁止直接通过 monkey patch 修改：
- 主窗口骨架
- 内建 service 私有字段
- EventBus 内部存储结构
- 运行时全局解释器行为

### 3.3 UI 不承担 I/O
插件 UI 只能消费 snapshot、service action 和受控事件，不能在 UI 线程直接执行阻塞 I/O。

### 3.4 Evidence first
插件运行失败必须留下：
- 用户可见错误
- 结构化日志
- 必要时 failure evidence

### 3.5 Workspace first
插件运行期状态、资产、脚本、导出必须归属当前 workspace，不允许默认写入仓库根目录或系统临时目录充当正式产物目录。

## 4. Extension surface classification

### Class A — Pure data / parser extensions
允许优先扩展：
- 协议解析器
- 数据转换器
- 导入导出编解码器
- 报文展示增强器

### Class B — Read-only operational extensions
允许后续评估：
- 只读诊断视图
- 报表导出
- workspace 资产分析

### Class C — Restricted runtime integrations
高风险，必须单独评审：
- transport adapter 扩展
- automation runtime hook
- script host extension
- UI owner surface injection

## 5. Plugin manifest requirements

任何未来插件都必须有显式 manifest。当前仓库已经落地的静态校验口径为：

- 路径：`workspace/plugins/<plugin-id>/manifest.json`
- `format_version`：`protolink-plugin-manifest-v1`
- `plugin_id`
- `display_name`
- `plugin_version`
- `extension_api_version`
- `capabilities`
- `entrypoint`
- `min_app_version`
- `max_app_version`（可选）

兼容说明：
- 当前静态校验暂时接受 legacy 字段 `api_version`、`min_protolink_version`、`max_protolink_version`
- legacy 字段不会触发阻断，但会进入 warning，后续应统一迁移到 canonical 字段

当前静态校验还会额外检查：
- `plugin_id` 必须与目录名一致
- 版本字符串必须为数字点分格式
- 当前 app version 必须满足 `min_app_version` / `max_app_version`
- 同一 workspace 内 `plugin_id` 不得重复

manifest 必须先通过静态校验，才允许进入后续发现/装载流程。当前版本已做到 discovery / validation / audit / descriptor listing / loading plan，并提供显式 Class A runtime loading CLI；仍不开放自动激活或任意动态加载。

## 5.1 Descriptor registry, loading plan, and controlled Class A runtime boundary

当前已经进入正式基线的边界是：

1. `workspace/plugins/<plugin-id>/manifest.json` 的发现
2. manifest 的静态结构校验与兼容性检查
3. invalid manifest 进入 `--release-preflight` 阻断
4. valid manifest 汇总为 extension descriptor registry
5. `uv run protolink --list-extension-descriptors` 作为受控列举入口
6. `uv run protolink --plan-extension-loading` 基于 `registry.json` 生成装载计划
7. `uv run protolink --load-enabled-extensions` 作为显式 Class A runtime loading 入口
8. `uv run protolink --release-preflight` 复用同一条 Class A runtime gate 作为正式交付门禁

这条边界当前的工程含义是：

- ProtoLink 已承认哪些插件候选存在、通过静态审计并被 `registry.json` 显式启用
- 只有 enabled 且 `effective_state=eligible_for_loading` 的 Class A 扩展，才会被显式导入并执行 `register()`
- Class B 当前仍停留在 `review_required`
- Class C 当前即使进入 `high_risk_enabled` 计划状态，也不会被该 runtime CLI 自动执行

当前版本仍然不承诺：

- 应用启动时自动加载外部扩展
- Class B / Class C runtime activation
- owner surface / UI / transport / automation 注入
- 不受控的第三方动态加载
- 把 `list-extension-descriptors`、`plan-extension-loading` 或 `load-enabled-extensions` 误解为“正式 SDK 已开放”

若要继续跨过这条边界，必须进入下一阶段的 runtime governance，而不是直接开放任意动态加载。

## 5.2 Current runtime register contract

当前 `--load-enabled-extensions` 只支持最小 runtime boundary：

- entrypoint 必须采用 `module:function` 形式
- `register()` 允许 0 个或 1 个位置参数
- 若为 1 个参数，则传入受控 `ExtensionLoadContext`
- `register()` 返回值必须为 mapping 或 `None`
- CLI 输出 `runtime_load_report`，包含 `attempted_count` / `loaded_count` / `failed_count` / `skipped_count`
- `release-preflight` 会复用同一 runtime gate，并在 `load_failed` 时写入 failure evidence
- 非 ready 情况下 CLI 返回非零退出码

## 6. Lifecycle

未来正式插件生命周期定义为：

1. `discovered`
2. `validated`
3. `loaded`
4. `started`
5. `degraded`
6. `stopped`
7. `unloaded`
8. `disabled`
9. `failed`

要求：
- `register()` 必须幂等
- `start()` 重复调用不得重复订阅或重复起线程
- `stop()` 必须可重入
- `stop()` 超时或异常必须进入 failure evidence

## 7. Workspace / logs / exports boundary

### Workspace
插件的正式数据只能写入：
- `workspace/plugins/<plugin-id>/`
- `workspace/logs/`
- `workspace/exports/`

### Logs
插件日志必须进入统一结构化日志：
- category 前缀：`plugin.<plugin_id>.*`
- metadata 必须包含 `plugin_id`
- 关键异常必须记录 failure evidence

### Exports
插件输出正式资产时必须：
- 写入 `workspace/exports/...`
- 生成 `manifest.json`
- 声明 `format_version`
- 不得伪造 ProtoLink 内建 manifest 版本

## 8. Script host boundary

插件与脚本宿主不是同一层能力。

约束：
- 插件只能通过正式 `ScriptHostService` 发起脚本执行
- 插件不能把当前 script host 误包装为不受信执行环境
- context 必须为小体积、可序列化对象
- 单次执行必须有 timeout
- 不允许将脚本作为插件主生命周期线程模型

## 9. UI integration boundary

插件不得直接修改主窗口内部结构。

未来若开放 UI 扩展，必须通过明确的 descriptor / registration contract，例如：
- panel descriptor
- action descriptor
- read-only status surface

在没有正式 descriptor contract 前，不允许插件直接插入任意 owner surface。

## 10. Transport and automation boundary

未来扩展如果要接入 transport / automation，必须满足：
- 明确 capability declaration
- 明确 session ownership model
- 明确 shutdown / cleanup responsibility
- 明确 failure evidence recording
- 有独立回归验证

## 11. Security boundary

当前阶段的安全结论是：
- 插件应被视为受信扩展
- ProtoLink 不承诺不受信插件沙箱

因此：
- 未经审查的第三方插件不得默认启用
- 生产交付默认应关闭外部插件自动加载
- 启用插件应是显式动作，并留下配置证据

## 12. Compatibility policy

每个插件必须同时声明：
- `extension_api_version`
- `min_app_version`
- `max_app_version`（可选）

任何不兼容插件必须：
- 在发现阶段被拒绝
- 给出明确错误文案
- 留下结构化失败证据

## 13. Immediate engineering consequence

当前已经实现的是“显式、受控、Class A-only”的最小 runtime loading boundary，并已接入 release-preflight 与 failure evidence。

正确的下一步不是开放任意动态加载，而是：
1. 保持 manifest / descriptor / loading plan 的单一事实源
2. 设计 Class B review workflow 的工程落点
3. 继续默认阻断 Class C runtime activation
4. 把 runtime state 继续纳入更清晰的 headless summary 与生命周期模型
5. 明确 `loaded / started / stopped / failed` 状态治理
6. 更后面才谈正式 SDK，而不是直接开放第三方动态导入

## 14. Next boundary after explicit Class A runtime loading

当前之后的下一条正式边界应当是 runtime governance，而不是更开放的动态加载，至少要求：

1. Class A runtime load 失败要留下结构化日志与 failure evidence
2. headless-summary 必须在不隐式执行插件代码的前提下，更清楚解释 runtime load state
3. Class B 需要显式 review / approval 机制
4. Class C 继续默认阻断，不因 `allow_high_risk_plugins=true` 就自动进入 runtime execution
5. 生命周期 `loaded / started / stopped / failed` 需要正式状态模型
6. 所有扩展仍必须遵守 workspace first、evidence first、UI 不承担 I/O

当前正式口径应为：

- 已支持 descriptor registry
- 已支持 loading plan
- 已支持显式 Class A runtime loading
- 未开放 Class B / Class C runtime activation
- 更未开放任意第三方动态加载

## 15. 错误处理策略

错误处理必须同时满足：不阻塞 UI、保留运行证据、给用户可执行反馈、进入统一日志与失败证据。

| 层 | 要求 |
|---|---|
| Transport | 产生结构化错误事件，带 transport / session / target 上下文，不直接操作 UI |
| Application | 把底层异常归一化为用户可见状态，维护 `last_error`，不吞掉应进统一日志的异常 |
| UI | 只显示归一化文案，不暴露原始 traceback；提示不替代结构化日志 |
| CLI | 用户态错误转统一用户错误与退出码，并进日志与失败证据 |

落地点：传输错误转结构化日志条目；服务快照暴露 `last_error`；工作区保留传输事件流；运行时与配置失败证据按行保存；CLI 使用统一退出码。

工程要求：新增传输、服务或 CLI 命令时，必须同时定义用户可见文案、日志类别、是否需要失败证据；关闭、清理、安装、卸载路径同样要留证。

## 16. 导入导出与清单规范

工作区目录是运行时事实源，`exports/` 只承担对外打包职责；所有导出与交付产物必须带清单，清单必须声明 `format_version`。

资产域：`capture` → 工作区 captures；`log` → 工作区 logs；`profile` → 工作区 profiles。导出目录形态为 `workspace/exports/<时间戳>-<类型>-<名称>/`，最小内容为一份清单加一个主载荷。

当前清单版本：`protolink-export-v1`、`protolink-release-bundle-v1`、`protolink-portable-package-v1`、`protolink-distribution-package-v1`、`protolink-installer-staging-v1`、`protolink-installer-package-v1`、`protolink-install-receipt-v1`。

工程要求：新增导出格式必须先定义清单版本与校验规则；文件名必须规范化；安装、卸载、校验必须形成闭环。

