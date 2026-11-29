# ProtoLink A · 精密仪表 · 终极设计包

> 版本 1.0.0 · 2026-11-28 · 面向现有 PySide6 6.8 / Qt Widgets 桌面应用  
> 目标：把 A 方向变成可直接改造的生产设计包，而不是概念图。

## 先看什么

1. `A-终极版.html` — 最终交互原型：双主题、五状态、长数据 Dock、暂停/跟随、命令面板、临时交接、帮助抽屉、增强动画。
2. `A-设计系统-终极.html` — 完整规范：诊断、token、布局、状态机、数据管线、Qt 映射、动效、文案、验收、评分与蓝图。
3. `resources/workflow.yaml` — 25 个任务的分阶段改造图；`workflow.md` 是人读版。
4. `resources/theme_qt.py` — 生成两套 QSS + ThemeManager；不改现有 objectName。
5. `screenshots/` — 亮暗 × 五状态、尺寸、浮层、长数据暂停的 QA 截图。

## 快速开始

```powershell
# 生成两套 QSS（不需要 PySide6）
python resources\theme_qt.py --out resources

# 校验 token 与 workflow
python -c "import json; json.load(open('resources/design-tokens.json', encoding='utf-8'))"
python -c "import yaml; yaml.safe_load(open('resources/workflow.yaml', encoding='utf-8'))"
```

接入 Qt 时：

```python
from protolink.ui.theme_qt import ThemeManager
theme = ThemeManager(app, theme="dark")
theme.apply()      # 暗色默认；theme.toggle() 切亮色
```

## 目录

```
A-终极版.html
A-设计系统-终极.html
resources/
  design-tokens.json
  theme_qt.py
  theme_dark.qss
  theme_light.qss
  workflow.yaml
  workflow.md
  copy-deck.md
  qa-matrix.md
  motion.md
  objectname-map.md
  diagrams/shell-wireframe.svg
  diagrams/state-machine.svg
  diagrams/data-pipeline.svg
screenshots/
```

## 关键约束（不要违反）

- 保留现有 objectName：`WindowSurface`、`TitleBar`、`Sidebar`、`Panel`、`Hero`、`PanelStack`、`MainContentTabs`、`MainContentSplitter`、`PacketInspectorDock` 等。
- 一个 token 映射，两套主题；不要手写两份 QSS。
- 2px/3px 圆角、1px 线、无阴影；胶囊只给状态。
- 状态是对象生命周期：normal / empty / waiting / processing / fault。
- 异常必须有 fault code、owner、boundary、evidence、last success、recovery。
- 长数据用环形缓冲 + 虚拟表 + 背压；暂停视图不暂停采集。
- 不做通用匿名文件传输；只做本机、脱敏、24h 的临时交接。
- P4/P5 的真实基准未做；不要把设计包完成写成代码上线。

## 当前实际进度

- 已完成：设计包、交互原型、设计系统、token、QSS 生成器、三张 SVG、亮暗五状态截图、尺寸/浮层/暂停截图、workflow/QA/copy。
- 已完成：P0 基线 373 passed；P1 双主题 `ThemeManager` 接入生产 `app.py`；P2 壳层骨架（50px 顶栏、226px 侧栏、64px Hero、25px 状态栏、216px Dock）并生成 Qt 实机截图。
- 已完成：P3 `StateChip`/`StateView`/`FaultCard`/`Toast`/`HelpDrawer`/`CommandPalette`/临时交接；FaultCard 已接 Modbus TCP 真实 `last_error`，临时交接默认脱敏、原始载荷默认关闭；全量 **378 passed**。
- 已完成：P4-01 `FrameBuffer` 50,000 帧 / 24h / 500MB 核心缓冲，184k 合成注入测试通过；生产 `PacketInspectorState` 窗口提升到 50,000，但尚未接入 24h/500MB 淘汰。
- 已完成（门槛）：P4-02 `PacketTableModel` + `PacketFilterProxy`（自建映射）+ `QTableView` 虚拟表；50k 追加 p95 1.8 ms、代理过滤级别 5.72 ms / 文本 9.04 ms；全量 **388 passed**。
- 已开始：P4-03 暂停视图/后台累计/回到最新已落地；加载更早 5,000 条尚未接入，依赖证据落盘。
- 未完成：P4 整窗首帧过滤 18–20 ms、加载更早、降采样、流式导出、184k UI 基准、8h soak；P5 125% DPI 实机、安装包回归、默认主题决策。
- 阻塞：P4 加载更早缺少原始证据落盘接口；完整 8h soak 需要真实长时间数据源。
- 评分口径：设计包 8.6/10；当前 UI 4.8/10；项目整体 7.1/10。三个分数不要混用。
- 代码进度详细记录：`../../docs/UI_WORKFLOW_PROGRESS.md`；P3 状态截图清单：`../../docs/P3-STATE-QA.md`；P4 性能与残余项：`../../docs/P4-TABLE-QA.md`；当前全量 **388 passed**。

## 已知限制

- HTML 原型只示意 4–8 行可见数据；真实 Qt 必须虚拟化。
- 临时交接原型不生成真实文件；生产需要加密、脱敏规则、失效策略。
- 设计系统页中的 SVG 为深色蓝图；亮色页面中保持深色底是刻意选择，不是遗漏。
