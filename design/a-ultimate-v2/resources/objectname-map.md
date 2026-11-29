# ProtoLink A v2 · objectName / 组件映射

> 改造的第一原则：不重命名既有 objectName。  
> 本表左列是现有或必须保留的名字；右列是 v2 目标与风险。新增名字只用于页面级组件，工作流需在 `P2/P3` 中增量添加。

## 1. 既有壳层（不可改名）

| objectName | 现状 | v2 目标 | 风险 |
|---|---|---|---|
| `WindowSurface` | 圆角/阴影/深蓝 | `surface`、1px line、radius 3、无阴影 | 低；只换 QSS |
| `TitleBar` | 渐变/大圆角 | `top`、底边 1px、无渐变 | 低 |
| `TitleBarTitle` | 19px 粗体 | 15px/700、`text` | 低 |
| `TitleBarSubtitle` | 灰蓝 | 10px `muted` | 低 |
| `TitleBarContext` | 胶囊按钮感 | 10px mono、surface2、1px line、radius 2 | 中；不要做成按钮 |
| `WindowButton` / `WindowCloseButton` | 圆角描边 | 透明、仅左线；close hover 用 bad-soft | 中；不要高饱和红 |
| `SubtleButton` | 蓝灰底 | 24px 高、surface2、1px line、radius 2 | 低 |
| `Sidebar` | 14px 圆角/深色 | `side`、右边框 1px、无圆角 | 中；侧栏不是卡片 |
| `Panel` | 14px 圆角 | surface、1px line、radius 3 | 低 |
| `Hero` | 14px 圆角/发光 | surface、1px line、radius 3、不发光 | 低 |
| `PanelScrollArea` | 透传 | 透明、无边框 | 低 |
| `HeroTitle` | 17px | 22px/650、text | 低 |
| `HeroSubtitle` | 11px 灰蓝 | 11px muted、行高 1.5 | 低 |
| `ModuleTitle` | 18px | 15px/650 | 低 |
| `SectionTitle` | 14px | 12px/600 | 低 |
| `MetaLabel` | 灰蓝 | 10px dim；只用于非关键元信息 | 低 |
| `WorkspaceCard` | 12px 圆角 | surface、1px line、radius 3 | 低 |
| `WorkspaceEyebrow` | 大写/字距 | 9px mono、dim；QSS 不支持 letter-spacing | 低 |
| `WorkspaceTitle` | 16px | 13px/600 | 低 |
| `PathLabel` | 胶囊感 | input-bg、1px line、radius 2、mono 10px | 低 |
| `HeroBadge` | 蓝底胶囊 | 只给状态；accent-soft/accent/1px accent-line | 中 |
| `SidebarPill` | 蓝灰胶囊 | 9px mono、surface2、1px line | 低 |
| `ModuleList` | 10px 圆角/蓝块 | 32px 行高、左边 2px 选中线、无圆角 | 中 |
| `PanelStack` | 页面堆栈 | 保持名字；只动换页动画 | 中；不要重排 |
| `MainContentTabs` | 页签 | 38px、底边 2px 选中线、无圆角 | 中 |
| `MainContentSplitter` | 左右列 | handle 1px line | 低 |
| `PacketInspectorDock` | Dock | 无外框、顶边 1px；title 单独样式 | 中；Dock 不是卡片 |
| `PacketConsoleWidget` | Dock 内容 | 保持；与独立页共用模型 | 中 |
| `PacketConsoleTabs` | 分析/构建/重放 | 保持；换页签不重建数据 | 中 |
| `PacketConsoleInspectorTabs` | 详情 | 保持 | 低 |
| `PacketConsoleInspectorSplitter` | 详情 splitter | handle 1px | 低 |
| `PacketConsoleComposerSplitter` | composer | handle 1px | 低 |
| `QTabWidget::pane` | 12px 圆角 | 无圆角、1px line、surface | 低 |
| `QLineEdit` / `QComboBox` / `QSpinBox` | 10px 圆角 | 24px 高、input-bg、1px line、radius 2、mono 值 | 低 |
| `QPushButton` | 蓝底/10px | 24px 高、surface2、1px line；主操作 accent | 中；一页一个主操作 |
| `QTableView` | 默认白底 | surface、无网格、24px 行高、斑马纹 | 中；必须虚拟模型 |
| `QHeaderView::section` | 默认 | 25px、table-head、1px 底线、mono 8.5px | 低 |
| `QToolTip` | 系统 | surface3、1px line、radius 2 | 低 |
| `QScrollBar` | 默认宽 | 8px、line、无箭头 | 低 |
| `QListWidget::item` | 10px 圆角/蓝块 | 32px、左边 2px 选中线 | 中 |

## 2. 新增页面原语（增量，不改旧名）

| objectName | 用途 | 动态属性 | QSS |
|---|---|---|---|
| `PageHero` | 页面头部容器 | — | 180 行高、底边 1px |
| `PageEyebrow` | 组 / 模块 / 会话 | — | 9px mono dim |
| `PageTitle` | 页面 H1 | — | 26px/700 |
| `PageSubtitle` | 一句话说明 | — | 11px muted |
| `PageSession` | 会话上下文 | — | 9px mono dim |
| `ModuleStatusChip` | 模块状态 | `state=normal/empty/waiting/processing/fault` | 状态胶囊 |
| `PageTabs` | 页签容器 | — | 38px、底边 2px |
| `PageCard` | 页面卡片 | — | surface、1px、radius 3 |
| `PageCardHeader` | 卡片头 | — | surface2、34px |
| `PageCardTitle` | 卡片标题 | — | 12px/600 |
| `PageCardMeta` | 卡片右上元信息 | — | 9px mono dim |
| `MetricCard` | 指标卡 | `tone=accent/warn/bad` | 4 列指标 |
| `MetricKey` | 指标名 | — | 8.5px mono dim |
| `MetricValue` | 指标值 | `tone=accent/warn/bad` | 16px mono |
| `MetricSub` | 指标副文案 | — | 9.5px muted |
| `StateChip` | 状态胶囊 | `state=normal/empty/waiting/processing/fault` | 状态色 |
| `FaultCard` | 异常卡 | `severity=error/warn` | 左边 2px red |
| `FaultCode` | 故障码 | — | 10px mono red |
| `FaultOwner` | 责任方 | — | 10px mono muted |
| `FaultEvidence` | 证据摘要 | — | 10px mono text |
| `EmptyState` | 空态卡 | — | 17px 标题、11px lead |
| `ContextCard` | 右侧上下文 | — | surface 卡 |
| `EventRow` | 事件行 | `tone=ok/warn/bad` | 24px 行高 |
| `EventTime` / `EventText` | 事件两列 | — | 9px mono / 9.5px |
| `StreamConsole` | 终端/流 | — | hex-bg、mono 10 |
| `ScriptOutput` | 脚本输出 | — | 同 stream |
| `ComposerInput` | 发送输入 | — | input-bg、mono 10 |
| `PrimaryAction` | 页面唯一主操作 | — | accent 按钮 |
| `SecondaryAction` | 次操作 | — | surface2 按钮 |
| `PageProgress` | 处理进度 | — | 4px bar |
| `VirtualTable` | 虚拟表 | — | 24px 行高 |
| `DataHealth` | 长数据健康 | — | total/retained/mem |
| `HealthLabel` / `HealthValue` | 健康两列 | `tone=ok/warn/bad` | 8.5/10px mono |
| `FilterChip` | 过滤 chip | `active=true/false` | accent soft |
| `PageFooter` | 页底说明 | — | surface2、1px |
| `BufferLabel` / `RetentionLabel` | 缓冲/保留 | — | 9px mono dim |
| `CommandPalette` | 命令面板 | — | surface、line-strong |
| `PaletteInput` | 命令输入 | — | input-bg、mono 11 |
| `PaletteRow` | 命令行 | — | 透明、hover |
| `HelpDrawer` | 帮助抽屉 | — | surface、左边 1px |
| `TempHandoff` | 临时交接 | — | surface、line-strong |
| `Toast` | 轻提示 | `tone=ok/warn/bad` | surface3、mono 9.5 |
| `HealthPill` | 顶栏内存 | `tone=ok/warn/bad` | 25px |

## 3. 动态属性写法

Qt QSS 不支持 CSS 变量；使用动态属性 + `style().unpolish/polish`：

```python
chip.setProperty("state", "fault")
chip.style().unpolish(chip)
chip.style().polish(chip)
```

属性值必须是小写固定枚举，不要传中文或任意字符串。

## 4. 不允许改名

`WindowSurface`、`TitleBar`、`Sidebar`、`Panel`、`Hero`、`PanelStack`、`MainContentTabs`、`MainContentSplitter`、`PacketInspectorDock`、`PacketConsoleWidget`、`PacketConsoleTabs`、`PacketConsoleInspectorTabs`、`PacketConsoleInspectorSplitter`、`PacketConsoleComposerSplitter`。

这些名字被旧测试、面板代码与 QSS 同时引用；改名会让回滚失效。工作流 P2 只允许新增 `Page*` 名字，不允许替换旧名。

## 5. 迁移顺序

1. `P1` 只换颜色/字体/边框，不改 objectName。
2. `P2` 新增壳层页面原语，旧面板逐个包进 `PageHero`/`PageCard`。
3. `P3` 接入 `StateChip`/`FaultCard`/`EmptyState`，为每页接真实状态。
4. `P4` 接入 `VirtualTable`/`DataHealth`/暂停与保留。
5. `P5` 全页截图回归、125% DPI、打包。
