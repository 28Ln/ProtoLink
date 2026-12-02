# ProtoLink Design Canonical

本目录只保留**最终可追溯设计基线**，不再承载历史版本目录。

## 唯一基线

| 类型 | 路径 | 说明 |
|---|---|---|
| 交互原型 | `design/p8/set-a/index.html` | Set A 16 页、48 Tab、6 状态、暗/亮、四视口 |
| 原型说明 | `design/p8/set-a/README.md` | 页面清单、边界、运行方式 |
| 页面契约 | `design/p8/contracts/*.yaml` | 16 页状态/Tab 契约 |
| 设计规格 | `design/p8/SET-A-SPEC.md` | Set A 结构/样式规格 |
| 覆盖分母 | `design/p8/prototype-coverage.json` | 15 个产品页 × 20 项；`event_waveform` 单独审计 |
| 覆盖说明 | `design/p8/PROTOTYPE-COVERAGE-SPEC.md` | 20 项定义、等级、当前 60/300 |
| 对齐协议 | `design/p8/ALIGNMENT-PROTOCOL.md` | 几何/颜色/结构/像素门定义 |
| 参考截图 | `design/p8/set-a/shots/` | 145 张，manifest 为唯一索引 |
| 生产资产 | `src/protolink/ui/assets/set-a/` | CSS、tokens、pages、icons、logo、waveform |

## 已归档版本

`a-ultimate` ~ `a-ultimate-v9`、`ui-variants`、Set B/C/D 换肤稿、旧 P7 截图脚本均已移出仓库工作树，保存在：

- Git 标签：`pre-hygiene-2026-12-02`
- 本地忽略归档：`dist/archive/pre-hygiene-2026-12-02/`

需要追溯旧版本时使用上述标签或本地归档，不要在仓库内重新生成多版本目录。

## 验证产物策略

- 设计资产、原型、契约、规格、参考截图：进入 Git。
- 生产截图、像素 diff、状态矩阵、临时 browser profile：输出到 `dist/verify/`，不进入 Git。
- 门禁摘要：`dist/verify/set-a-gates.json`；文档摘要：`docs/STATUS.md` §2、`docs/VALIDATION.md`。
- 2026-12-02 收敛前的历史审计与阶段快照：`dist/archive/convergence-2026-12-02/`，只读追溯。
