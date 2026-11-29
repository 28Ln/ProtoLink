# objectName 到 A 设计 token 的映射

> 这是改造时的「不丢功能」清单。  
> 左列是现有 `src/protolink/ui/theme.py` 与 `main_window.py` 已经在用的名字；不要重命名。  
> 右列是 A 的目标值；P1 只换值，P2 才动结构。

| 现有 objectName / selector | 现有问题 | A 目标 | 改造风险 |
|---|---|---|---|
| `QFrame#WindowSurface` | 18px 圆角、深蓝底、外框重 | `bg`、1px `line`、`radius 3`、无阴影 | 低；只改 QSS |
| `QFrame#TitleBar` | 渐变、18px 圆角 | `top`、底边 1px、无渐变、上方圆角 3 | 低；渐变必须删除 |
| `QLabel#TitleBarTitle` | 19px 粗体 | 15px/700、`text` | 低 |
| `QLabel#TitleBarSubtitle` | 9fb3c8 | 10px `muted` | 低 |
| `QLabel#TitleBarContext` | 10px 胶囊、蓝灰 | 10px mono、`surface-2`、1px line、radius 2 | 中；不要把面包屑做成按钮 |
| `QToolButton#WindowButton` | 10px 圆角、描边按钮 | 37×50、透明、仅左线、hover `surface-2` | 中；窗口按钮不能变成普通按钮 |
| `QToolButton#WindowCloseButton` | 同上 | 同上；hover 仅 `bad-soft`，不填满红 | 中；不要用高饱和红 |
| `QToolButton#SubtleButton` | 9px 圆角、蓝灰底 | 24px 高、`surface-2`、1px line、radius 2 | 低 |
| `QFrame#Sidebar` | 14px 圆角、`#16212c` | `side`、右边框 1px、无圆角 | 中；侧栏是壳层不是卡片 |
| `QFrame#Panel` | 14px 圆角卡片 | `surface`、1px line、radius 3 | 低 |
| `QFrame#Hero` | 14px 圆角、`#141d26` | `surface`、1px line、radius 3；不发光 | 低 |
| `QScrollArea#PanelScrollArea` | 背景透传 | 保持透明、无边框 | 低 |
| `QLabel#HeroTitle` | 17px | 22px/650、`text` | 低；模块标题层级 |
| `QLabel#HeroSubtitle` | 11px 灰蓝 | 11px `muted`、行高 1.5 | 低 |
| `QLabel#ModuleTitle` | 18px | 15px/650、`text` | 低 |
| `QLabel#SectionTitle` | 14px | 12px/600、`text` | 低 |
| `QLabel#MetaLabel` | 灰蓝 | 10px `dim`，只用于非关键元信息 | 低；关键值不能用 dim |
| `QFrame#WorkspaceCard` | 12px 圆角 | `surface`、1px line、radius 3 | 低 |
| `QLabel#WorkspaceEyebrow` | 大写、字距 | 9px mono、`dim`；去掉 `letter-spacing`（QSS 不支持） | 低；删除 `text-transform` |
| `QLabel#WorkspaceTitle` | 16px | 13px/600、`text` | 低 |
| `QLabel#PathLabel` | 10px 圆角输入观感 | `input-bg`、1px line、radius 2、mono 10px | 低 |
| `QLabel#HeroBadge` | 蓝底胶囊 | 只给状态用；`accent-soft` + `accent` + 1px `accent-line` | 中；不要把所有 badge 都做成黄色 |
| `QLabel#SidebarPill` | 蓝灰胶囊 | 9px mono、`surface-2`、1px line、radius 50% | 低 |
| `QDockWidget` / `PacketInspectorDock` | 14px 圆角卡片 | 无外框、顶边 1px；Dock 是工作台不是卡片 | 中；QDockWidget 的 title 样式要单独处理 |
| `QTabWidget::pane` | 12px 圆角 | 无圆角、1px line、`surface` | 低 |
| `QTabBar::tab` | 10px 圆角、块状 | 38px 高、底边 2px 选中线、无圆角 | 中；页签不能像按钮 |
| `QLineEdit` / `QComboBox` / `QSpinBox` | 10px 圆角 | 24px 高、`input-bg`、1px line、radius 2、mono 值 | 低；可编辑性优先 |
| `QPushButton` | 蓝底、10px 圆角 | 24px 高、`surface-2`、1px line；主操作 `accent` | 中；主操作只能一个 |
| `QListWidget::item` | 10px 圆角、选中蓝块 | 32px 行高、左边 2px 选中线、无圆角 | 中；选中不能填满 |
| `QToolTip` | 默认系统样式 | `surface-3`、1px line、`text`、radius 2 | 低 |
| `QScrollBar` | 默认宽 | 8px、`line`、无箭头 | 低；不要隐藏滚动条 |
| `QHeaderView::section` | 默认 | 25px、`table-head`、1px 底线、mono 8.5px | 低 |
| `QTableView` | 默认白底 | `surface`、无网格、行高 26px、斑马纹 `stripe` | 中；必须配合虚拟模型 |

## 新增状态原语（P3）

| 新 objectName | 用途 | 动态属性 |
|---|---|---|
| `StateChip` | 模块/对象状态胶囊 | `state=normal/empty/waiting/processing/fault` |
| `FaultCard` | 异常契约卡 | `severity=error/warn` |
| `FaultCode` | 等宽故障码 | — |
| `Toast` | 1.9s 轻提示 | `tone=ok/warn/bad` |
| `HelpDrawer` | 帮助抽屉 | — |
| `CommandPalette` | 命令面板 | — |
| `TempHandoff` | 临时交接弹窗 | — |
| `HealthPill` | MEM/队列健康 | `tone=ok/warn/bad` |
| `FilterChip` | Dock 过滤 chip | `active=true/false` |

## 不允许的改名

- `WindowSurface`、`TitleBar`、`Sidebar`、`Panel`、`Hero`、`PanelStack`、`MainContentTabs`、`MainContentSplitter`、`PacketInspectorDock`、`PacketConsoleWidget`、`PacketConsoleTabs`、`PacketConsoleInspectorTabs`、`PacketConsoleInspectorSplitter`、`PacketConsoleComposerSplitter`。
- 这些名字被旧测试、面板代码和 QSS 同时引用；改名会让回滚失效。
