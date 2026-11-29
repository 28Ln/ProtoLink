# ProtoLink A · 改造工作流（人读版）

> 目标：把 A「精密仪表」从设计包落到现有 PySide6 应用，且不丢现有功能。  
> 机器可读任务图：`workflow.yaml`。本文件只解释怎么跑、怎么停、怎么验收。

## 0. 先看结论

- 这不是「换肤」：P1–P2 换 token 与壳层，P3 加状态原语，P4 才动数据模型。  
- **不要重命名现有控件**。`theme.py` 与 `main_window.py` 的 objectName 是现有业务与测试的锚点。  
- **不要另起 React/Tauri**。当前栈是 PySide6 6.8 + Qt Widgets；重写会把串口/线程/Dock/测试一起重写。  
- 设计包评分 8.6/10，当前 UI 4.8/10，项目整体 7.1/10。三个分不要混用。  
- 本轮已完成设计资产，**未完成** Qt 接入、真实 184k 基准与 8h soak。

## 1. 目录与输入

```
design/a-ultimate/
├─ A-终极版.html                  # 交互原型（双主题/五状态/长数据/动画/帮助）
├─ A-设计系统-终极.html            # 规范页（token/布局/状态/管线/Qt 映射/验收）
├─ resources/
│  ├─ design-tokens.json          # 机器可读 token
│  ├─ theme_qt.py                 # QSS 生成器 + ThemeManager
│  ├─ theme_dark.qss              # 生成产物
│  ├─ theme_light.qss             # 生成产物
│  ├─ workflow.yaml               # 25 个任务的分阶段任务图
│  ├─ workflow.md                 # 本文件
│  ├─ copy-deck.md                # 文案与反例
│  ├─ qa-matrix.md                # 验收矩阵
│  ├─ motion.md                   # Qt 动效配方
│  ├─ objectname-map.md           # objectName 映射与风险
│  └─ diagrams/                   # 壳层 / 状态机 / 数据管线 SVG
└─ screenshots/                   # 亮暗 × 五状态 × 尺寸 QA
```

## 2. 运行顺序

### P0 基线冻结（只读）

```powershell
cd C:\Users\Administrator\Desktop\ProtoLink
python -m pytest -q
```

记录实际 passed 数（当前基线 373）。把 `src/protolink/ui/theme.py`、`main_window.py`、`packet_console.py` 的 objectName 清单抄进 `docs/` 或 `design/qa/`。  
出口：测试不下降；改动前截图归档。

### P1 Token 接入

```powershell
python design\a-ultimate\resources\theme_qt.py --out design\a-ultimate\resources
```

把 `theme_qt.py` 复制到 `src/protolink/ui/theme_qt.py`。在启动入口：

```python
from protolink.ui.theme_qt import ThemeManager
theme = ThemeManager(app, theme="dark")
theme.apply()
```

旧的 `APP_STYLESHEET` 保留为回滚开关。  
出口：QSS 无 parse warning；亮暗切换不崩；pytest 不回归。

### P2 壳层重排

按顺序：顶栏 → 侧栏/模块头 → 页签/状态栏/工作区 → Dock。  
约束：侧栏 226（<1240 收 64）；顶栏 50；页签 38；状态栏 25；Dock 216/34；工作区 1.6fr/.88fr。  
出口：1180×760、1440×900、1680×1050 三档不破；发送/断开/帮助入口不丢。

### P3 状态原语

- `QLabel#StateChip`：动态属性 `state=normal|empty|waiting|processing|fault`。  
- `QFrame#FaultCard`：faultCode / owner / boundary / evidence / lastSuccess / recovery。  
- 空/等待/处理视图：文案按 `copy-deck.md`；空状态禁止假数据。  
- Toast / 帮助抽屉 / 命令入口：命令面板是加速器，不是唯一入口。  
- 临时交接：本机、脱敏、24h、凭据永不进入；不做通用匿名文件传输。

出口：10 张状态截图；异常字段齐全；空状态无假数据。

### P4 长数据与长运行

- 50,000 帧 / 24h / 500MB 环形缓冲；覆盖最旧，原始证据写盘。  
- `QAbstractTableModel` + `QSortFilterProxyModel`；只渲染视口，不建 184k 个 item。  
- 暂停视图不暂停采集；回到最新合并增量；加载更早 5,000 条。  
- 80% 预警，90% 强制降采样 1:10；只影响显示，不影响证据/导出。  
- 导出 JSONL/CSV 流式分块。

出口：追加 ≤4ms、过滤 ≤16ms、8h 内存波动 <15%、无 OOM/未响应。

### P5 验收与交付

- 亮/暗 × 五状态 × 1440；1280/1366/1680/125% DPI。  
- `python -m pytest -q`；安装包 smoke。  
- 默认主题决策：建议暗色默认，亮色可切。  
- 文档写实际进度，不把“设计完成”写成“代码上线”。

## 3. 每个阶段的停止条件

| 阶段 | 一旦出现什么就停 |
|---|---|
| P1 | QSS warning / 控件消失 / 测试下降 |
| P2 | 1180 或 1366 出现横向滚动 / 主操作被遮 |
| P3 | 异常只变色、无 owner/boundary/证据 |
| P4 | 184k 注入 OOM / 8h 内存持续上涨 / 暂停后空洞 |
| P5 | 125% DPI 文字裁切 / 安装包缺资源 |

## 4. 回滚

- P1：启动入口切回 `APP_STYLESHEET`。
- P2：feature flag 切回旧壳层。
- P3：状态原语独立文件，可单独移除。
- P4：虚拟表/环形缓冲/导出各自 feature flag，默认关闭直到基准通过。

## 5. 实际进度口径

汇报只写：**已完成 / 未完成 / 阻塞 / 总进度 / 目标蓝图**。不要按人类团队工期估算。

当前：

- 已完成：设计包、原型、设计系统、token、QSS 生成器、三张 SVG、亮暗五状态截图、尺寸截图、命令/临时/帮助/暂停截图、workflow/QA/copy。
- 未完成：Qt 接入、真实 184k 基准、8h soak、125% DPI 实机、安装包回归。
- 阻塞：无外部阻塞；P4/P5 需要真实数据与机器时间。
- 总进度：设计资产 ~100%；Qt 改造 0%；验收 0%。
