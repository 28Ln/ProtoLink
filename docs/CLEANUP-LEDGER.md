# 仓库收口与清理台账

> 日期：2026-12-02
> 基线：`1db1554 P8 Set A baseline`；本地标签 `pre-hygiene-2026-12-02`
> 原则：工作树只保留唯一 canonical；历史版本可追溯，但不再作为入口。

## 1. 保留的 canonical

| 类型 | 路径 | 说明 |
|---|---|---|
| 交互原型 | `design/p8/set-a/index.html` | 唯一原型入口，16 页 |
| 设计规范 | `design/p8/SET-A-SPEC.md` | token、布局、状态、页面/Tab、浮层 |
| 对齐协议 | `design/p8/ALIGNMENT-PROTOCOL.md` | 尺寸真值、验收口径 |
| 页面契约 | `design/p8/contracts/` | 16 份 YAML + index |
| 参考截图 | `design/p8/set-a/shots/` | 145 张；`manifest.json` 唯一索引 |
| 生产资产 | `src/protolink/ui/assets/set-a/` | CSS、tokens、pages、icons、logo、waveform |
| 生产主题 | `src/protolink/resources/theme_{dark,light}.qss` | 由 `theme_qt.py` 生成 |
| 门禁输出 | `dist/verify/` | pages/states/pixel/geometry/waveform |
| 布局证据 | `dist/gui-audit/set-a-final-hygiene3/` | 4 视口 × 16 模块，72/72 clean |

## 2. 移出的历史版本

全部移到 `dist/archive/pre-hygiene-2026-12-02/`：

| 原路径 | 归档名 | 原因 |
|---|---|---|
| `design/a-ultimate` ~ `a-ultimate-v9` | `design__a-ultimate*` | 9 个旧设计世代，与 Set A 冲突 |
| `design/archive` | `design__archive` | 历史设计归档 |
| `design/ui-variants` | `design__ui-variants` | 早期变体，不再作为入口 |
| `design/p8/set-a/set-b.html`、`set-c.html`、`set-d.html` | `design-p8/set-a/` | B/C/D 换肤稿，canonical 只留 Set A |
| `design/p8/index.html`、`preview-hub.png` 等 | `design-p8/` | 四套总览/旧 P8 入口 |
| `docs/audit/evidence` | `audit-gui-evidence/` | 约 317MB、501 文件的旧证据 |
| 根 `audit/` 证据目录 | `audit-seal-evidence/` | demo/forensic/matrix/rsi 大文件归档 |
| 历史状态文档 | `docs/` | CURRENT_STATE / PROJECT_STATUS / HANDOFF 等 |
| 旧截图/审计脚本 | `scripts/` | capture_p7_*、capture_cross_matrix、audit_forensic 等 |

## 3. 根目录收口

| 项 | 结果 |
|---|---|
| 根 `audit/` | 已删除；5 份报告移到 `docs/audit/seal/` |
| `docs/audit/` | 只留 `GUI-AUDIT.md`、`_SCHEMA.md`、`sections/`、`seal/` |
| `design/` | 只留 `p8/` |
| `dist/verify/` | 当前门禁输出；旧大图在 `dist/verify-archive/` |
| 根目录 | 不再放临时截图、旧 prompt、旧报告 |

## 4. 路径修复

| 文件 | 修复 |
|---|---|
| `design/p8/verify/render_proto_states.py` | `ROOT=parents[3]`，输出到 `dist/verify/proto-states`，不再写进 `design/p8/dist` |
| `design/p8/verify/audit_pages.py` | 输出 `dist/verify/pages` |
| `audit_states.py` | 输出 `dist/verify/states` |
| `audit_pixel_diff.py` / `audit_pixel_states.py` | 输入 `dist/verify`，输出 `dist/verify/pixel` |
| `audit_geometry.py` | 输入 `dist/verify/pages`，输出 `dist/verify/geometry`；壳层目标改为实际响应式契约 |
| `audit_waveform.py` | 输出 `dist/verify/waveform` |
| `scripts/report_set_a_gates.py` | 读 `dist/verify`、`dist/gui-audit/set-a-final-hygiene3`、`dist/pytest-hygiene-final.log` |

## 5. 唯一性规则

1. 设计只认 `design/p8/set-a`；旧世代只通过 Git 标签和 `dist/archive` 追溯。
2. 截图只认 `design/p8/set-a/shots/manifest.json` 和 `dist/verify` 当前输出；不再维护第二套数量。
3. 主题只认 `theme_qt.py` 生成的两份 QSS；不再手改 QSS 色值。
4. 状态/进度只认 `docs/STATUS.md` 与 `docs/PROGRESS.md`；旧 61% 口径已废弃。
5. 归档不进 Git 跟踪；需要时从 `dist/archive` 取，不复制回工作树。

## 6. 未完成

- 工作树清理改动尚未提交；按主题分批提交。
- 145 张原型截图是否继续入 Git，尚未拍板；当前保留。
- 旧审计报告内的路径引用未逐条重写；报告本身已移到 `docs/audit/seal/`，以文件位置为准。
