# GUI 审计条目规范（三路共用，不得改动格式）

本文件由总控编写，A/B/C 三路子审计必须严格按此格式产出条目，便于机械合并。

## 0. 铁律

1. **只审计，不改 UI**。不得修改 `src/`、`design/` 下任何文件；不得 git commit / checkout / restore。
2. **禁止拿分数当证据**。`docs/STATUS.md`、`docs/BLUEPRINT*.md`、页面契约里的 "原型 100%"、"1:1 25%"、"96/96"、"geometry gate pass" 一律不得作为"已对齐"的依据，也不得作为缺陷证据。只认像素与代码。
3. **每条缺陷必须有可复核证据**，三选一或组合：
   - 截图绝对/仓库相对路径 + 裁剪区域 `x,y,w,h`（若全图即全图）；
   - `file.py:LINE` + 关键代码片段（≤3 行）；
   - 实测坐标/尺寸数值（来自 JSON 快照、widget.geometry()、或像素测量）。
4. **必须区分两种"空"**：
   - `[布局错]` 即使塞入真实数据也依然错（空是因为容器被撑开/没有最小高度/对齐锚点错）；
   - `[空态]` 布局本身正确，仅因无数据而无内容（不算缺陷，或降为 P2 并注明"需数据态复核"）。
   判断不了的写 `[待定]` 并说明需要什么数据才能判定。
5. 不许写"整体感觉乱""建议整体重构"这类不可复核的话。每条必须能指到一个具体像素、一个具体控件、一行具体代码。

## 1. 严重度定义

| 级别 | 判定标准 |
|---|---|
| **P0** | 首屏默认视口可见；破坏信息层级或可读性；或跨 ≥3 个页面普遍存在。例：内容区大面积空洞、标题/导航被裁切、主内容与右栏错位、主控件尺寸荒谬。 |
| **P1** | 单页面 / 单视口 / 单状态下的明显错位、溢出、裁切、层级或焦点错乱，损害可用性但未到全站崩坏。 |
| **P2** | 间距节奏不一致、基线不齐、像素级瑕疵、可读但不对齐。 |

## 2. 单条缺陷模板（必须逐字段填写，缺字段视为无效条目）

```
### [P?][A-visual|B-state|C-code]-NN 短标题（≤20字，描述现象不描述结论）
- **页面 / 视口 / 主题**：dashboard / 1440x900 / dark
- **证据**：
  - 截图：design/p8/verify/pages/dashboard-dark-1440x900.png（区域 x=220,y=60,w=880,h=350）
  - 代码：src/protolink/ui/widgets/p7_primitives.py:412
  - 实测：KPI 卡实测高 300px，内含单行数字
- **期望**：卡片高度随内容收紧（≈96–112px），数字与标签同区块左对齐，纵向留白由页面滚动而非卡片拉伸吸收
- **实际**：卡片被拉伸至 300px 高，数字"0"垂直居中悬在卡片正中，标签贴顶，卡内 80% 为空洞
- **性质**：[布局错] / [空态] / [待定]
- **根因**：QVBoxLayout 无 addStretch 收口 + 卡片 sizePolicy=Expanding，父级 Stretch 全部落到卡片上（见代码行）
- **最小修复方向**：卡片改 Preferred/Fixed 高度策略；在图表容器与页尾之间补 addStretch(1)；不动视觉 token
- **置信度**：高 / 中 / 低（说明复核方式）
- **关联页**：同源问题还出现在 xxx、yyy
```

## 3. 分路产出

| 路 | 负责 | 输出文件 | 证据目录 |
|---|---|---|---|
| A | 视觉对齐（真实 GUI 3 视口 × 2 主题 × 16 页，对照 Set A 原型） | `docs/audit/sections/A-visual.md` | `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/A/` |
| B | 状态与交互（16 页 × 6 状态、弹框/抽屉/下拉、焦点/键盘/切页残留） | `docs/audit/sections/B-state.md` | `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/B/` |
| C | 代码根因（main_window.py、p7_primitives.py、theme_qt.py、各 panel） | `docs/audit/sections/C-code.md` | `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/` |

交付物必须包含：**A/B/C 三路自审结束后，各自在本文件末尾追加"结论摘要"小节**（5 条以内要点 + 各自最严重的 3 条编号），供总控合并。

## 4. 视口与页面清单

- 视口：1180x760、1280x800、1440x900，另加 1920x1080（最大化/拉伸，此前未覆盖）
- 主题：dark、light
- 16 页 key：dashboard（工作台总览）、serial（串口工作台）、tcp_client、tcp_server、udp_lab、mqtt_client、mqtt_server、modbus_rtu_lab、modbus_tcp_lab、register_monitor、automation_rules、script_console、packet_inspector（报文分析台）、event_waveform（事件波形）、data_tools、network_tools
