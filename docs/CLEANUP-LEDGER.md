# 仓库收口与清理台账

> **时点记录（2026-12-02）**；其中旧样式口径已于 2026-12-03 被 P2b 取代。当前口径以 `docs/STATUS.md` §7 为准，本文件保留归档决策证据，不再作为主题实现说明。

> 日期：2026-12-02（最终收敛）
> 基线：`main` 与 `origin/main` 同步；收敛前本地备份见 `dist/archive/convergence-2026-12-02/pre-convergence-tracked.patch`
> 原则：工作树只保留唯一 canonical 与活动文档；历史版本可追溯，但不再作为入口。

## 1. 保留的 canonical

| 类型 | 路径 | 说明 |
|---|---|---|
| 交互原型 | `design/p8/set-a/index.html` | 唯一原型入口，16 页 |
| 设计规范 | `design/p8/SET-A-SPEC.md` | token、布局、状态、页面/Tab、浮层 |
| 对齐协议 | `design/p8/ALIGNMENT-PROTOCOL.md` | 尺寸真值、验收口径 |
| 严格覆盖分母 | `design/p8/prototype-coverage.json` | 15 个产品页 × 20 项；`event_waveform` 单独 |
| 页面契约 | `design/p8/contracts/` | 16 份 YAML + index |
| 参考截图 | `design/p8/set-a/shots/` | 145 张；`manifest.json` 唯一索引 |
| 生产资产 | `src/protolink/ui/assets/set-a/` | CSS、tokens、pages、icons、logo、waveform |
| 生产主题 | `src/protolink/resources/theme_{dark,light}.qss` | 由 `theme_qt.py` 的 Palette 生成（2026-12-03 起 36 字段 token 单源，见 `docs/STATUS.md` §7） |
| 门禁输出 | `dist/verify/` | pages/states/pixel/geometry/waveform |
| 布局证据 | `dist/gui-audit/set-a-final-hygiene3/` | 4 视口 × 16 模块，72/72 clean |

## 2. 2026-12-02 最终收敛归档

全部移到 `dist/archive/convergence-2026-12-02/`，不再进入 `docs/` 活动入口：

| 原路径 | 归档位置 | 原因 |
|---|---|---|
| `docs/audit/` | `docs/audit/` | 历史 GUI/阶段二审计与评分卡 |
| `docs/PROJECT-AUDIT-2026-12-02.md` | `docs/` | 旧盘点快照；当前审计改为 `docs/AUDIT.md` |
| `docs/seal/GOAL.md`、`RESUME.md`、`SEAL-A-REPORT.md`、`DECISIONS.md`、`cleanup-ledger.md` | `docs/seal/` | 封板期快照与旧清理台账 |
| `docs/P3-STATE-QA.md`、`docs/P4-TABLE-QA.md` | `docs/` | P3/P4 阶段验收快照 |
| `docs/SET_A_GATE_REPORT.md` | `docs/` | 旧门禁报告 |
| `docs/FEATURES_2_0.md`、`PROJECT_FLOW_2_0.md`、`ISSUE_REGISTER_2_0.md`、`DEPENDENCY_AUDIT_2_0.md` | `docs/` | 2.0 过渡文档 |
| `docs/LONG_TERM_ENGINEERING_PLAN.md` | `docs/` | 引用已归档任务表，转为历史 |
| `docs/ProtoLink-项目体检-2026-11-28.xlsx` | `docs/` | 旧体检表 |
| `scripts/extract_set_a_assets.py`、`render_set_a_component_gallery.py`、`verify_set_a_tokens.py` | `scripts/` | 无引用的一次性脚本；`stress_serial_ui.py` 仍被测试引用，保留 |

## 3. 唯一性规则

1. 设计只认 `design/p8/set-a`；旧世代只通过 Git 标签和 `dist/archive` 追溯。
2. 截图只认 `design/p8/set-a/shots/manifest.json` 和 `dist/verify` 当前输出；不再维护第二套数量。
3. 主题只认 `tokens.json` 的 36 个 Palette 字段与 `theme_qt.py` 生成的两份 QSS；72/72 检查通过，改 tokens 必须跑 `verify_theme_tokens.py`。
4. 状态/进度只认 `docs/STATUS.md` 与 `docs/PROGRESS.md`；旧百分比和旧基线口径已废弃。
5. 文档只认 `docs/INDEX.md` 列出的活动集合；新增文档必须先登记，不得复制 `STATUS` 的进度数字。
6. 归档不进 Git 跟踪；需要时从 `dist/archive` 或 Git 历史取，不复制回工作树。

## 4. 分支与提交

- 分支：只有 `main`，与 `origin/main` 同一提交；无额外分支需要合并。
- 收敛前未提交改动：已备份为 `dist/archive/convergence-2026-12-02/pre-convergence-tracked.patch`。
- 收敛批次：按“治理收敛 + 历史清理”一个主题提交，提交后推送 `main`。

## 5. 未完成

- P2b–P4 已形成提交；当前工作树由每轮根审计要求保持干净。
- 145 张原型截图是否继续入 Git，尚未拍板；当前保留。
- P2b 样式变量单源、P2c 素材重复/字体图标、P3 视觉回归、P4 发布与签名已完成结构性治理；统一演示数据、像素门、正式签名仍开放。
