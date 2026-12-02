# ProtoLink Status

> **单一状态入口。** 其他文档只引用本文件，不复述版本、进度、测试基线数字。
> 最后更新：2026-12-02（仓库收口轮：清理、Set A 生产接入、门禁重跑）
> 维护者：交付负责人（本文件为唯一真值；任何冲突以本文件为准并回改其他文档）

## 1. 版本与基线

| 项 | 值 |
|---|---|
| 产品版本 | `0.2.5`（`pyproject.toml` / `src/protolink/__init__.py`） |
| Python | 3.11–3.13（本机 3.13.18，`.venv`） |
| UI | PySide6 6.8.3 |
| 分支 | `main` |
| 收口前基线 | `1db1554 P8 Set A baseline: assets, gate fixes, dashboard structure`；标签 `pre-hygiene-2026-12-02` |
| 本轮收口批次 | `cd86051` 清理旧设计/审计 → `288e50c` 生产接入 Set A → `1c15a43` 文档/台账/追踪 |
| 测试基线 | **542 passed, 1 skipped, 0 failed**（2026-12-02 清理后全量复跑，185.73s；跳过项为环境依赖，不是失败） |
| 测试命令 | `.\.venv\Scripts\python.exe -m pytest -q` |
| 编译门禁 | `.\.venv\Scripts\python.exe -m compileall -q src` → OK |
| 布局门禁 | 4 视口 × 16 模块 = **72/72 clean，0 error**（1440/1280/1180/1920） |

## 2. 总进度（按轨道，不虚构单一百分比）

### 2.1 三维总进度（对外汇报口径）

| 维度 | 进度 | 评分 | 口径与证据 |
|---|---:|---:|---|
| 原型完整度 | **100%** | **10.0/10** | 16/16 页；145 张 canonical 截图；236/236 布局断言；119/119 交互断言；6 状态、弹框/抽屉/侧边栏/下拉/扩展/动画/异常在原型层全覆盖 |
| 全链路功能 | **91%** | **9.1/10** | 7 段链路、14/14 真跑链路 PASS、16/16 生产页注册、48/48 页内 Tab；页级状态 96/96；真机硬件与 50k/100k 规模未验 |
| 1:1 生产还原 | **25%** | **2.5/10** | 门禁口径：W0 5 + W1 10 + W3 10 = 25%；W2 组件状态矩阵未完成，W4 Dashboard 像素门 0/6，W5 其余 15 页未重建，W6 loading/error 业务可达性 0/16；逐页像素门 **0/16**（mean SSIM **0.21158**，MAE **11.933**） |

> 全链路加权：链路 45%×100 + 页面 25%×100 + 状态 15%×100 + 硬件/规模 15%×40 = **91.0% → 91%**。
> 1:1 只按 W0–W8 门禁计，未过门禁的 W2/W4/W5/W6 不计分，因此当前为 **25%**。结构覆盖、状态覆盖、几何门不等于像素 1:1，不得混写。
> 原型 10 分是“设计交付物完整度”，不是生产实现分。

### 2.2 本轮门禁真值（2026-12-02）

| 门禁 | 结果 | 入口 |
|---|---|---|
| 全量测试 | **542 passed, 1 skipped, 0 failed**，185.73s | `dist/pytest-hygiene-final.log` |
| 编译 | `compileall` OK | 本机 `.venv` |
| 四视口布局 | **72/72 clean**；侧栏 200/182/176/220，右栏 300/278/238/360；导航滚动 0 | `dist/gui-audit/set-a-final-hygiene3/gui-layout-audit.json` |
| 16 页生产矩阵 | **96/96**，0 失败、0 页面级横向溢出 | `dist/verify/pages/`、`audit_pages.py` |
| 96 页级状态 | **96/96**，0 失败 | `dist/verify/states/`、`audit_states.py` |
| 壳层几何门 | **96/96 PASS**，unique_shells=3 | `dist/verify/geometry/summary.json` |
| 波形生产验证 | **36/36 PASS** | `dist/verify/waveform/`、`audit_waveform.py` |
| 正常态像素 | 96/96 对，**0 通过**；mean SSIM **0.21158**，MAE **11.933** | `dist/verify/pixel/summary.json` |
| 同状态像素 | 96/96 对，**0 通过**；mean SSIM **0.23853**，MAE **10.884**；非 normal 0/80 | `dist/verify/pixel/state_summary.json` |
| 原型同状态截图 | 96/96 张 | `dist/verify/proto-states/`、`render_proto_states.py` |

> 像素门阈值：单页 SSIM ≥ 0.90、MAE ≤ 8.0。当前 0/16 页通过，Dashboard SSIM 0.16749、MAE 13.96。原因仍是生产空数据与原型演示数据不是同一 fixture，且 15 页布局未逐页重建；不得用几何门或结构覆盖替代。

## 3. W0–W8 门禁

| 阶段 | 权重 | 状态 | 证据 |
|---|---:|---|---|
| W0 基线/布局 | 5 | passed | 4 视口布局门 clean |
| W1 token | 10 | passed | 24 项 token，0 mismatch；双主题 QSS 由 token 生成 |
| W2 组件状态矩阵 | 15 | partial | 组件画廊 2 张；17 组件状态矩阵未实现 |
| W3 壳层 | 10 | passed | 侧栏/右栏/导航滚动四视口通过 |
| W4 Dashboard 像素 | 15 | failed | 0/6；SSIM 0.16749 < 0.90 |
| W5 其余 15 页 | 30 | not_started | 15 页未逐页重建；像素门 0/16 |
| W6 状态可达性 | 10 | partial | 状态端点 96/96；loading/error 业务可达 0/16 |
| W7 证据 | 3 | partial | 布局/token/像素证据已生成；浮层与状态矩阵证据未闭环 |
| W8 最终验收 | 2 | blocked | W4/W5/W6 未完成，不能宣称 W8 通过 |

## 4. canonical 结构（唯一版本）

| 类型 | 唯一入口 |
|---|---|
| 设计原型 | `design/p8/set-a/index.html` |
| 设计规范 | `design/p8/SET-A-SPEC.md`、`ALIGNMENT-PROTOCOL.md` |
| 页面契约 | `design/p8/contracts/`（16 份 YAML） |
| 原型截图 | `design/p8/set-a/shots/`（145 张，`manifest.json` 唯一索引） |
| 生产资产 | `src/protolink/ui/assets/set-a/`（`set-a.css`、`tokens.json`、`pages.json`、`icons.json`、`logo-pl.svg`） |
| 生产主题 | `src/protolink/resources/theme_{dark,light}.qss`，由 `theme_qt.py` 从 token 生成 |
| 生产页面 | `src/protolink/ui/main_window.py` + 16 个 panel；页头文案由 `pages.json` 覆盖 |
| 门禁证据 | `dist/verify/`；布局证据 `dist/gui-audit/set-a-final-hygiene3/` |
| 历史版本 | Git 标签 `pre-hygiene-2026-12-02`；本地归档 `dist/archive/pre-hygiene-2026-12-02/` |

> 历史旧设计目录 `design/a-ultimate*`、`ui-variants`、`archive`、Set B/C/D 换肤稿已移出工作树；仓库内不再保留第二套设计入口。

## 5. 未完成与阻塞

| 级别 | 项 | 状态 |
|---|---|---|
| P0 | 像素级 1:1 | **未完成**：0/16 页；生产 fixture 与原型演示数据不一致 |
| P0 | W5 其余 15 页逐页重建 | **未开始**：当前只完成壳层、主题、页头、导航和 Dashboard 结构 |
| P0 | W2 17 组件状态矩阵 | 部分：只有 2 张组件画廊 |
| P0 | W6 loading/error 业务可达性 | 0/16；状态面可见不等于业务路径可触发 |
| P1 | 1180 右栏 238 vs 原型 246 | **已记录偏差**：246 会让 mqtt/tcp/udp 5 页出现 8px 横向滚动，生产取 238 |
| P1 | 原生安装器正式签名/时间戳 | 未完成；需企业证书与审批，代码链已就绪 |
| P1 | 设置界面产品定义 | 未完成；原型中的设置弹框仍是提案 |
| P2 | P4-03「加载更早 5,000 条」 | 阻塞：依赖原始证据落盘 |
| P2 | HIL / 长稳 / 50k / 100k | 未开始；当前为模拟/soak |

## 6. 下一步

1. 先补统一 fixture：生产与原型使用同一组会话/报文/波形数据，再谈像素分；否则像素门永远不可比。
2. 按 W5 逐页重建 15 页主区/右栏/表格密度；每页只认 `design/p8/contracts/*.yaml` 与 `pages.json`。
3. 补 W2 17 组件 × 6 状态矩阵、W6 loading/error 业务可达路径。
4. 保持 542 全绿、四视口布局门 clean；每批提交只包含一个主题，禁止混入归档/截图大文件。
5. 像素门通过后再开 W8；未通过前不得写“1:1 完成”。

## 7. 相关入口

- 目标与 WBS：`docs/seal/GOAL.md`
- 蓝图与门槛：`docs/BLUEPRINT.md`
- 模块台账与证据索引：`docs/seal/LEDGER.md`
- 进度与模块百分比：`docs/PROGRESS.md`
- 可视化追踪：`docs/TRACKING.html`
- 清理台账：`docs/CLEANUP-LEDGER.md`
- 审计报告（阶段二）：`docs/audit/seal/AUDIT-REPORT.md`
