# ProtoLink Blueprint

> **单一蓝图入口。** 目标蓝图、阶段门槛、封板条件、技术债归口都在本文件。
> 数字口径统一引用 `docs/STATUS.md`，本文件不复述测试数等易变数字。
> 最后更新：2026-11-30

## 1. 目标蓝图

ProtoLink = 面向 Windows 本地场景的工业通信 / 协议调试 / 自动化工作台，目标是一套可长期维护的桌面工程基线，而非多个调试工具的拼装。

交付形态分三层：

1. **核心运行**：15 个功能模块（见 `docs/seal/LEDGER.md`），统一 workspace / settings / logs / export / packaging。
2. **UI 工作台**：v9 串口页为深度基线，其余 14 页统一迁移到 A/B/C/D 四套母版；暗/亮 × 1440/1280 × 五态。
3. **交付与安装**：bundled-runtime 便携/分发包 → 原生安装器（MSI + 签名）演进路线（`PL-014`）。

## 2. 阶段门槛（Gate）

### G1 · 核心工程基线（已达成）
- 全量 pytest 全绿，`compileall` 通过。
- release-staging / fresh-install / smoke / headless 链路可执行。
- 结论：`PL-012`、`PL-013` 已闭。

### G2 · UI 生产改造（已达成）
- 串口 v9 18/18（含 1 模拟），P7 14 页 19/19，全产品 15/15 有独立页面。
- 暗/亮 × 1440/1280 无横向溢出；五态可见。
- 证据：`design/a-ultimate-v9/` 下 5 类截图 manifest（见 LEDGER 证据索引）。
- P8 逐页原型 15/15（`design/p8/set-a/`），5 状态、5 浮层、双主题、双尺寸；B/C/D 三套视觉方向各 15 页换肤。**结构 1:1 已交，像素级几何门未过**。

### G3 · 原生安装器（部分达成）
- scaffold / toolchain / MSI build / signature verify CLI 就绪。
- **未达**：正式代码签名 + 时间戳 + 审批的受控发布 lane（依赖企业证书）。
- 封板不以此阻塞；记录为已知未完成项。

### G4 · 封板（本轮目标）
见第 3 节封板条件。

## 3. 封板条件（Definition of Sealed）

全部满足即视为封板 `v9-sealed-a`：

1. `git status` 干净（仅 `.gitignore` 覆盖项不显示）。
2. 全量测试全绿，测试数 ≥ 464，未通过 skip 换绿色。
3. 新增内容 ≤ 40 MB，单文件 < 50 MB。
4. `docs/STATUS.md` / `docs/BLUEPRINT.md` / `docs/seal/LEDGER.md` 三入口一致。
5. 进度数字 / 任务状态 / 产物路径 / 测试基线 四处一致。
6. tag `v9-sealed-a` 存在；`main` 与 tag 已推送（网络失败时记录并最后重试）。

## 4. 阶段二审计门槛

1. 交叉矩阵覆盖 15 模块 × 暗/亮 × 1440/1280 × 五态 × 键盘可达 + 14 条真跑链路。
2. 每条功能声明有证据（类型/路径/命令/时间戳/SHA256）；模拟项入 `docs/simulation-ledger.md`。
3. 八维评分每分挂证据；无 P0，P1 清零或明确规避，综合 ≥ 4.0/5。
4. `scripts/audit_forensic.py` 一键重建并校验哈希通过。
5. 演示脚本无硬件可跑 8–10 分钟，实跑截图 + 中途重启恢复。

## 5. 技术债台账（前 10 项，改/不改结论）

> 以当前代码实测（`src/protolink/**` 行数、耦合、重复、异常处理、线程、资源）为准。
> 结论三类：**本轮修** / **下轮修（记入本节）** / **不改（说明理由）**。

| # | 位置 | 问题 | 影响面 | 结论 |
|---|------|------|--------|------|
| 1 | `core/packaging.py`（2659 行） | 单文件过大，构建/校验/签名混合 | 交付脚本，不在 UI 热路径 | 不改（本轮）；下轮拆分 |
| 2 | `ui/theme_qt.py`（1828 行） | 单一主题生成源过大，QSS 字符串集中 | 全 UI 样式，改动风险高 | 不改；拆分为 token/QSS/组件三段记下轮 |
| 3 | `app.py`（1736 行） | 入口 + CLI 子命令 + 启动编排集中 | CLI/启动 | 不改；CLI 已稳定 |
| 4 | `ui/main_window.py`（1499 行） | 主窗装配 + dashboard 组装混合 | 主界面 | 不改；本轮按 UI 约束只动布局 |
| 5 | `ui/serial_panel.py`（1333 行） | 串口页逻辑与视图混合 | 串口页 | 不改；v9 已验收，重构超范围 |
| 6 | `ui/widgets/tx_console.py`（866 行） | 发送台组件偏大 | 传输页共用 | 不改；有单测覆盖 |
| 7 | `ui/widgets/p7_primitives.py`（827 行） | 8 个原语集中一文件 | 14 页共用 | 不改；内聚可接受 |
| 8 | `core/extensions.py`（786 行） | 扩展装载/校验集中 | 扩展边界 | 不改；Class A 门禁已测 |
| 9 | 多处 service | 异常吞噬风险需审计 | 应用服务层 | **本轮审计**（阶段二取证覆盖） |
| 10 | 多处 UI | 离屏测试对线程/定时器敏感，偶发 flake 历史 | 测试稳定性 | 本轮观察；全绿即记录 |

> 说明：以上为体量与耦合初判；阶段二 §3.2 取证与 RSI 会针对异常吞噬、资源泄漏、线程安全做实测，结论回写本节。

## 6. 长期方向

- 原生安装器签名发布 lane（待证书）。
- 扩展 Class B review workflow / Class C 执行边界。
- HIL 与长稳回归。
- 详细路线：`docs/ROADMAP.md`、`docs/NATIVE_INSTALLER_PLAN.md`、`docs/LONG_TERM_ENGINEERING_PLAN.md`。
