# C 路 · 代码根因审计

> **历史审计分路（HEAD `29f8b7c`，2026-12-01）。**
> `docs/audit/evidence/` 已归档到 `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/`；当前验证证据在 `dist/verify/`。
> 当前真值：`docs/STATUS.md`、`docs/SET_A_GATE_REPORT.md`。

- **范围**：`src/protolink/ui/main_window.py`、`widgets/p7_primitives.py`、`theme_qt.py`、`widgets/` 其余原语、各 panel、`scripts/audit_gui_layout.py`、归档脚本 `dist/archive/pre-hygiene-2026-12-02/scripts/capture_*.py`、`design/p8/contracts/`。
- **方法**：静态扫描（正则全量清单，见 `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/*.tsv`）+ 离屏 `widget.geometry()` dump（`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/geometry_dump_offscreen.json`，offscreen 平台，未触碰实时窗口）+ 既有采集 JSON 反查。
- **证据目录**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/`（`scan_layout.py`、`dump_geometry_offscreen.py`、`hardcoded_sizes.tsv`、`spacing_values.tsv`、`stretch_policy.tsv`、`alignment.tsv`、`qss_literals.tsv`、`histogram.md`、`gate_audit_map.md`、`theme_coverage.md`）。
- **口径说明**：本路不引用 `STATUS.md`/`BLUEPRINT*` 的分数作为"已对齐"证据；设计意图对照 `design/p8/set-a/` 原型 CSS。

---

## 一、缺陷清单

### [P0][C-code]-01 Dashboard 四张 KPI 卡被纵向拉成约 253–336px，卡内 80% 空洞
- **页面 / 视口 / 主题**：dashboard / 1180x760、1440x900、1920x1080 / dark、light
- **证据**：
  - 代码：`src/protolink/ui/main_window.py:707` `cell = QFrame()`；`:710` `cl = QVBoxLayout(cell)`；`:727` `metric_layout.addWidget(cell, 1)`；`:730` `self.dashboard_tabs.add_tab("总览", self.dashboard_metric_row, stretch=0)`
  - 代码：`src/protolink/ui/widgets/p7_primitives.py:891` `self.main_layout = QVBoxLayout(self.main)`；`:892` `setContentsMargins(0,0,0,0)`；`:893` `setSpacing(10)`——main_layout 末尾无 `addStretch(1)`
  - 代码：`src/protolink/ui/widgets/p7_primitives.py:829` 页内 `QVBoxLayout`；`:838-844` `add_tab` 仅 `layout.addWidget(widget, stretch)`，页内布局末尾同样无收口 stretch
  - 实测：`geometry_dump_offscreen.json`（1440x900）四张卡 `h=336`，`sizeHint h=42`，sizePolicy `Preferred/Preferred`；`dist/verify/pages/dashboard-dark-1180x760.json` 记录 MetricCell `h=253`、卡内 Label `h=118`
- **期望**：卡片高度随内容收紧（约 96–112px），标签在上、数值在下，纵向剩余空白由页面尾部 `addStretch(1)` 吸收，不进入卡片。
- **实际**：卡片被拉到 253–336px 高，数字"0"在卡内垂直居中悬停，标签贴顶，卡内大部分为空白；卡片下方到页尾另有大段空洞。
- **性质**：[布局错]（塞入真实数据也不会消失，是容器被撑开）
- **根因**：纵向布局链全程缺尾部 stretch；MetricCell 及其内部 QLabel 均未改 sizePolicy，默认 `Preferred/Preferred` 在 Qt 盒布局中会吸收剩余高度，于是链路上每一级 Preferred 容器都跟着膨胀。QSS `QFrame#MetricCell`（theme_qt.py:323-328）只给边框底色，未限高。
- **最小修复方向**：卡片纵向策略改 `Preferred/Fixed` 或设上限高度；`WorkbenchPage.main_layout` 与 `PageTabs` 页内布局尾部补 `addStretch(1)`；不改视觉 token。
- **置信度**：高（离屏实测几何 + 既有采集 JSON 双向印证；原型 `.metric` 亦为内容高度，无 min-height，见 `design/p8/set-a/index.html`）
- **关联页**：同构链条见 C-code-02；其余含 KPI/指标行的页面需按同一模式复核。

### [P1][C-code]-02 页面主区普遍缺尾部收口 stretch，剩余高度全压给首个 Preferred 子件
- **页面 / 视口 / 主题**：全部 16 页 / 各视口 / dark、light
- **证据**：
  - 代码：`src/protolink/ui/widgets/p7_primitives.py:891-893`（main_layout 无尾 stretch）；`:897-899`（side_layout 无尾 stretch）
  - 代表：`src/protolink/ui/tcp_client_panel.py:117` `self.page = WorkbenchPage()`；`:135` `add_main(self.link_bar, 0)`；`:179` `add_main(self.form, 0)`；`:182` `add_main(self.tabs, 1)`——main_layout 内无尾 stretch
  - 清单：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/stretch_policy.tsv`（addStretch 53 处、setStretchFactor 6 处、setSizePolicy 14 处）
- **期望**：内容按 sizeHint 排列，尾部空白由一个显式 `addStretch(1)` 收口；Expanding 策略只给真正需要填满的表格/编辑器。
- **实际**：固定高度卡片（控制台、历史表）之上、之下的 Preferred 链把剩余纵向空间逐层吃掉，页面下半出现空洞；与 C-code-01 同源。
- **性质**：[布局错]
- **根因**：基类 `WorkbenchPage` 未在 main/side 布局尾部留收口；各 panel 把唯一 stretch=1 交给列表/表格，卡片行以默认 Preferred 参与分配。
- **最小修复方向**：基类布局尾部补 stretch；卡片/条带类容器显式设高度策略，避免继承默认 Preferred 被拉高。
- **置信度**：中–高（链条代码可查；各页空洞程度需 B 路状态渲染复核）
- **关联页**：mqtt_client/mqtt_server/tcp_server/udp/modbus_rtu/modbus_tcp 面板同构。

### [P1][C-code]-03 标题栏品牌文字 "ProtoLink" 被横向裁切
- **页面 / 视口 / 主题**：工作台总览 / 全部视口 / dark、light
- **证据**：
  - 代码：`src/protolink/ui/main_window.py:206` `layout.setContentsMargins(0, 0, 0, 0)`；`:210` `brand_layout.setContentsMargins(14, 0, 0, 0)`；`:213-214` `title_label = QLabel("ProtoLink")`，未设省略策略、未设 wordWrap
  - 代码：`src/protolink/ui/theme_qt.py:160-164` `#TitleBarTitle` 仅 14px/700，无 padding、无负 margin
  - 实测：`geometry_dump_offscreen.json` 1440x900 `title_label` geometry `w=52`，sizeHint `w=52`（offscreen 字体度量偏窄）；真机 YaHei Bold 14px 横向 advance 大于 52 时文字被裁
- **期望**：标题宽度按 sizeHint 放宽；空间不足时 `Qt.TextElideMode.ElideRight` 省略，不截首字符。
- **实际**：品牌名首字符在窄环境下被切掉（用户目视仅余 "otoLink"）。
- **性质**：[待定]——代码侧未见负 margin 或固定窄宽；左缘被切这一具体方向需 A 路截图裁剪区域复核；可确定的是标签无省略兜底、宽度策略偏紧。
- **根因**：标题栏主 layout 外边距归零后，品牌区只给 14px 左内边距；QLabel 默认不省略，可用宽度不足时直接裁切。
- **最小修复方向**：`title_label` 设 `ElideRight`；品牌区给最小宽度；复核 14px Bold 在目标字体下的 advance。
- **置信度**：中
- **关联页**：无（标题栏为全局组件）。

### [P1][C-code]-04 右上状态簇 LINK/MEM 标签被挤压截断
- **页面 / 视口 / 主题**：全局标题栏 / ≤1366 宽视口 / dark、light
- **证据**：
  - 代码：`src/protolink/ui/main_window.py:229-232` `link_status = QLabel("LINK —")`、`mem_status = QLabel("MEM —")`；`:237-248` 紧随主题按钮、动效按钮、窗控按钮，整组无省略、无下限宽度
  - 代码：`src/protolink/ui/theme_qt.py:201-207` `#TopStatus/#TopStatusWarn` `padding: 0 10px`，无 min-width
  - 实测：`geometry_dump_offscreen.json` 1440x900 `link_status w=42`、`mem_status w=43`，advance 紧贴可用宽；窄视口下继续压缩即裁字
- **期望**：状态标签先保自身可读（省略或下限宽），按钮集群在标签之后再收缩。
- **实际**：窄视口下 "LINK…/MEM…" 被裁；标签无 elision 兜底。
- **性质**：[布局错]
- **根因**：HBox 从左到右依次排布，QLabel 宽度随 contentsRect 收缩时不省略；缺少 `minimumWidth` 或 `ElideRight`。
- **最小修复方向**：标签设省略 + 下限宽度；集群压缩优先级写进布局策略。
- **置信度**：中–高（offscreen 宽度已贴边；真机裁切方向需截图复核）
- **关联页**：无。

### [P1][C-code]-05 侧栏底部导航项被视口下沿挤压，出现内部滚动条
- **页面 / 视口 / 主题**：全局侧栏 / 1180x760 及更低高度视口 / dark、light
- **证据**：
  - 代码：`src/protolink/ui/main_window.py:531-535` `sidebar_layout.addWidget(title/subtitle/workspace_card/module_header/module_list, 1)`，list 之后无 `addStretch`；`:479` 边距 10、`:480` spacing 6
  - 代码：`src/protolink/ui/main_window.py:163-167` 分组首行 sizeHint `height + 19`；`:169-184` 眉行绘制后条目矩形下移 19px
  - 实测：`geometry_dump_offscreen.json` 1180x760 `viewport_h=431`，16 项；offscreen `vbar_max=0`（字体度量偏紧），真机 YaHei 度量偏松时底部"报文分析台/数据工具"被裁并出垂直滚动条
- **期望**：侧栏在空间不足时整体可滚，或压缩上方 workspace 卡高度；导航条目完整可见、不被下沿切。
- **实际**：侧栏内只有 QListWidget 自身滚动；16 项 + 5 个分组头额外高度，低视口下末尾两项不可见。
- **性质**：[布局错]
- **根因**：侧栏纵向空间分配无保底；导航列表独占 stretch=1，上方卡片高度未设上限；条目高度由 delegate + QSS padding 推算，未做视口高度自适应。
- **最小修复方向**：workspace 卡设最大高度；侧栏容器整体包 QScrollArea；复核条目行高在 760 高视口下的预算。
- **置信度**：中（offscreen 未复现滚动，真机度量差异需 B 路渲染复核）
- **关联页**：无（全局侧栏）。

### [P2][C-code]-06 导航眉文与条目文左缘相差 1px，对齐口径未统一
- **页面 / 视口 / 主题**：全局侧栏 / 各视口 / dark、light
- **证据**：
  - 代码：`src/protolink/ui/main_window.py:174` 眉行 `option.rect.adjusted(11, 2, -8, ...)`（眉文 x=11）
  - 代码：`src/protolink/ui/theme_qt.py:640` `::item { padding: 5px 8px 5px 10px }`（条目文 x=10）
  - 全量对齐调用：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/alignment.tsv`（23 处；导航项上未使用 `AlignRight/AlignCenter`）
- **期望**：眉文、条目文、选中态指示线左缘对齐到同一 x。
- **实际**：眉文比条目文右移 1px；用户感知的"整体右偏、左右不齐"在代码层未发现 AlignRight 类误用，除该 1px 外其余需逐条目文本左缘 x 测量。
- **性质**：[待定]——1px 错位可定；更大范围的右偏观感需 A 路截图量 `visualItemRect` 与文本左缘。
- **根因**：delegate 手绘眉行用绝对偏移 11，QSS 条目 padding 用 10，两处各写各的。
- **最小修复方向**：统一左侧内边距常量（delegate 与 QSS 同源）。
- **置信度**：中
- **关联页**：无。

### [P2][C-code]-07 状态栏写死 24px 高，字体行高余量不足，底部文字有裁切风险
- **页面 / 视口 / 主题**：全局状态栏 / 各视口 / dark、light
- **证据**：
  - 代码：`src/protolink/ui/main_window.py:1347` `status.setFixedHeight(24)`
  - 代码：`src/protolink/ui/theme_qt.py:237` 状态栏 9.5px mono；`:248` 标签 `padding: 0 8px`
  - 实测：`geometry_dump_offscreen.json` 1440x900 status 固定高 24，标签 `h=19`、`fm_h=14`、`y=3`，offscreen 不裁
- **期望**：状态栏高度 = fontMetrics 行高 + 上下内边距，按度量自适应；保证文字上下不贴边。
- **实际**：offscreen 余量充足；真机高 DPI/字体度量偏松时，行高接近 18px 即可能贴住或越过下沿（用户目视底部文字被切）。
- **性质**：[待定]——offscreen 无法复现裁切，需真机/B 路复核；可确定的是高度写死、未按字体度量计算。
- **根因**：`setFixedHeight(24)` 覆盖了 QStatusBar 的 sizeHint 高度；未留字号/度量浮动余量。
- **最小修复方向**：改为 `setMinimumHeight` 或按 `fontMetrics().height() + 上下 padding` 计算；去掉写死值。
- **置信度**：低–中
- **关联页**：无。

### [P2][C-code]-08 控制台/历史表写死固定高度，视口间争抢空间
- **页面 / 视口 / 主题**：tcp_client/tcp_server/udp/mqtt/modbus/tx_console 等 / 各视口
- **证据**：
  - 有害代表：`src/protolink/ui/tcp_client_panel.py:217` `console.setFixedHeight(190)`；`tcp_server_panel.py:255` `180`；`udp_panel.py:197` `180`；`mqtt_client_panel.py:276` / `mqtt_server_panel.py:227` `170`
  - 表格固定高：`modbus_rtu_panel.py:242` / `modbus_tcp_panel.py:251` `history_table 88`；`tcp_client_panel.py:208` `96`；`tcp_server_panel.py:185` `96`；`tx_console.py:685` `seq_table 132`
  - 全量：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/hardcoded_sizes.tsv`（71 处尺寸调用；setFixedHeight 16、setFixedWidth 26）
- **期望**：主收发区 Expanding 吃剩余空间；次要条带用 sizeHint/上限高度，不在小视口压垮主视图。
- **实际**：固定高度条带与 Expanding 主视图争抢纵向预算；大视口下固定区偏矮、小视口下挤压表格。
- **性质**：[布局错]（个别为可接受特例，见下）
- **根因**：面板内用固定高替代弹性策略；固定值未按视口档位调整。
- **最小修复方向**：条带高度改 `MaximumExpanding` 或 `setMaximumHeight`；主视图保留 Expanding。
- **置信度**：中
- **可接受特例**：对话框 `resize(500,320)`（temp_handoff_dialog.py:37）、状态点 `setFixedSize(6,6)`（p7_primitives.py:162）、标题栏 38（main_window.py:204）、hero 74（main_window.py:546）属外壳常量，不列入缺陷。
- **关联页**：见上各面板。

### [P2][C-code]-09 间距未走 4/8/12/16 模数，3/5/7/10/11/13 并存
- **页面 / 视口 / 主题**：全站 / 各视口
- **证据**：
  - 频次直方图：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/histogram.md`。非模数取值：10×109、6×58、3×32、2×13、7×9、1×7、5×7、9×7、14×7、11×4、18×4；模数内：8×98、12×77、4×36、16×16；0×564（flush 边缘，可接受）
  - 代表：`src/protolink/ui/fault_card.py:40` `setSpacing(5)`；`serial_primitives.py:95` `setContentsMargins(8, 4, 6, 4)`；`main_window.py:721` `value_row.setSpacing(3)`；`p7_primitives.py` 多处 spacing 1/3
- **期望**：外边距/间距收敛到 4/8/12/16 模数；半间距只用于行内元素。
- **实际**：10px 是出现最多的非模数取值（109 次），6px、3px 次之；节奏缺乏统一网格。
- **性质**：[布局错]（系统性节奏问题，不逐行罗列流水账）
- **根因**：无间距 token 表，各布局手写字面量；QSS padding 与代码 margins 各写一套。
- **最小修复方向**：抽出间距常量（4/8/12/16），面板与 QSS 共用；本路不逐条改。
- **置信度**：高（频次来自全量扫描）
- **关联页**：全部。

### [P2][C-code]-10 QCheckBox 在主题表中无任何选择器，回落平台默认外观
- **页面 / 视口 / 主题**：serial_panel、tx_console、temp_handoff_dialog / 各视口 / dark、light
- **证据**：
  - 使用点：`serial_panel.py:122`、`:124`、`:126`；`tx_console.py:790`；`temp_handoff_dialog.py:52`、`:54`
  - 核实：`theme_qt.py` 全文无 `QCheckBox` 选择器（对照 `dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/theme_coverage.md` 第 2 节）
- **期望**：勾选框指示器、文字色、hover/checked 态走主题 token，dark/light 一致。
- **实际**：勾选框使用平台默认绘制，与自绘面板的边框/底色体系脱节。
- **性质**：[布局错]（主题覆盖缺失）
- **根因**：主题表只覆盖按钮/输入/表格/滚动条，遗漏复选框类型。
- **最小修复方向**：在 theme_qt 补 `QCheckBox` 指示器与文字规则。
- **置信度**：高
- **关联页**：无其他类型遗漏（QRadioButton/QGroupBox 未使用）。

### [P2][C-code]-11 字号出现 17 档，1px 步进字号并存
- **页面 / 视口 / 主题**：全站 / 各视口
- **证据**：`dist/archive/pre-hygiene-2026-12-02/audit-gui-evidence/C/qss_literals.tsv`、`theme_coverage.md` 第 4 节。档位：8.5 / 9 / 9.5 / 10 / 10.5 / 11 / 11.5 / 12 / 13 / 14 / 15 / 16 / 17 / 18 / 19 / 20 / 21 共 17 档。
- **期望**：字号收敛到 ≤6 档（eyebrow / body / body-strong / title / numeric / display）。
- **实际**：9、9.5、10、10.5、11、11.5 半档步进并存，层级无法一眼区分。
- **性质**：[布局错]（设计节奏问题）
- **根因**：各 objectName 规则单独写 font-size，未引用字号阶梯常量。
- **最小修复方向**：定义字号阶梯 token，规则只引用档位名。
- **置信度**：高
- **关联页**：全部。

### [P2][C-code]-12 窗控按钮固定 32×44，超出 38px 标题栏纵向边界
- **页面 / 视口 / 主题**：全局标题栏 / 各视口
- **证据**：
  - 代码：`src/protolink/ui/main_window.py:304` `button.setFixedSize(32, 44)`；`:204` 标题栏 `setFixedHeight(38)`
  - 实测：`geometry_dump_offscreen.json` 1440x900 `close_button h=44, y=0`，垂直方向溢出标题栏 6px
- **期望**：按钮高度 ≤ 标题栏内可用高，垂直居中。
- **实际**：按钮纵向 44px > 标题栏 38px；QSS `#WindowButton` 另设 `padding: 0 12px`（theme_qt.py:190），与固定尺寸叠加。
- **性质**：[布局错]
- **根因**：按钮固定尺寸按旧标题栏高度写，标题栏改 38 后未同步。
- **最小修复方向**：按钮高度跟随标题栏（去掉固定高，留固定宽）。
- **置信度**：中–高
- **关联页**：无。

### [待定][C-code]-13 侧栏左下来源不明的小方块控件
- **页面 / 视口 / 主题**：全局侧栏底部 / 低视口 / dark
- **证据**：
  - 代码：`src/protolink/ui/main_window.py:472-536` `_build_sidebar` 只挂载 title、subtitle、workspace_card、module_header、module_list，未向侧栏再 addWidget 任何浮动控件
  - 候选 1：`main_window.py:520-524` `module_count` 胶囊（`#SidebarPill`），位于"全部模块"行右侧
  - 候选 2：`main_window.py:535` 导航列表的垂直滚动条（溢出时出现）
- **期望**：定位到具体 objectName 与父容器。
- **实际**：代码侧未发现侧栏内额外控件；目视小方块归属待 A/B 路按截图坐标反查。
- **性质**：[待定]——需要截图裁剪区域坐标反查 widget 树。
- **根因**：未定。
- **最小修复方向**：B 路 dump 时记录侧栏内全部子件 objectName/geometry，逐项排除。
- **置信度**：低
- **关联页**：无。

---

## 二、门禁为何能放行烂界面（第 8 类根因，最关键）

### 2.1 门禁实际断言了什么（逐条对应代码行）

`scripts/audit_gui_layout.py`：

1. **外层容器高度/宽度阈值**（`_collect_window_metrics`，413-459）
   - `panel_stack_height < 220` → error（435-442）
   - dock 高 > `max(140, 24% 窗高)` → warn（443-450）
   - 窗宽 ≤1366 且右栏可见 → warn（451-458）
2. **滚动条溢出**（`_collect_overflow_summary`，489-535）：水平滚动 maximum > 0 → error（498-508）；垂直滚动只计数不报错。
3. **文字/Tab 压力**：QLabel advance > 宽 +12（289-300）、换行高不足 +4（272-287）、Tab 宽 +6（332-343）→ 均为 warn。
4. **视口过短**：viewport 高 <180 → warn（528-535）。

### 2.2 门禁没断言什么（漏掉的检查维度）

| 维度 | 现状 | 对应缺陷编号 |
|---|---|---|
| 同级卡片高度一致性（高度极差） | 无任何比较代码；`_widget_descriptor` 记录了 geometry 与 sizeHint（243-252）但从不比对 | C-code-01 |
| 页面纵向空白占比（内容下方空洞） | 无空白面积/占比计算 | C-code-01、02 |
| 同级元素基线、文本左缘 x 极差 | 无坐标离散度统计 | C-code-06 |
| 实际几何 vs sizeHint 的膨胀比 | 字段已采集，未做阈值判定 | C-code-01 |
| 字号档位数量 | 无枚举去重 | C-code-11 |
| 卡片/条带 sizePolicy 是否被误撑 | 不读 sizePolicy 做判定 | C-code-01、02 |
| 内容区内部对齐（标签-值、行距节奏） | 不进入断言 | C-code-09 |
| 1920x1080 视口 | 全采集/门禁脚本均无（见 2.3） | — |
| 真机 DPI / 字体度量 | 强制 offscreen（134-140），不模拟设备像素比 | C-code-05、07 |
| light 主题在本门内遍历 | 162 行固定 dark；light 仅 cross_matrix 采集且只测滚动 | C-code-10 |
| 模块覆盖 | 默认仅 8/16 模块（20-29），需 `--all-modules` 才全量 | — |

### 2.3 视口覆盖盲区（已逐脚本核实）

- `audit_gui_layout.py:14-19`：1180x760 / 1366x768 / 1480x920 / 1680x1050。
- `capture_p7_pages.py:56-60`：1440x900 / 1280x800。
- `capture_cross_matrix.py:39-44`：1440x900 / 1280x800。
- 契约 `dashboard.yaml sizes`：1440x900 / 1280x800 / 1180x760。
- **1920x1080 在所有生产采集与门禁配置中缺席**；Set A 原型 `audit_layout.py:37` 虽定义 1920，但只跑 HTML 原型，未传导到 Qt 侧。

### 2.4 机制解释：门能通过而界面是烂的

1. **断言对象是外壳矩形，不是内容区**。门只量 sidebar/titlebar/rail/dock/splitter 的外框和滚动条状态；KPI 卡高度、卡片内空洞、导航对齐、文字裁切这类"内容区内部"问题没有任何阈值比较。
2. **严重度不阻断退出码**。`main()`（832-845）恒返回 0；error 级问题也不改变进程退出码；`_summarize_results`（701-755）只计数、不设失败门槛。
3. **容忍带宽偏松**：文字宽 +12、高 +4、按钮 +8、Tab +6，余量内裁切不报；offscreen 字体度量偏紧，真机裁切不可复现。
4. **采集产物自证循环**：`dist/verify/pages/*.json` 本身记录了带缺陷的几何（如 MetricCell h=253），但聚合时只比对 shell 五元组（sidebar 192 / titlebar 38 / rail 300 / dock 32 / splitter [906,300]），缺陷几何被序列化后无人判读。
5. **"96/96"口径被混用**：96 = 16 模块 × 3 视口 × 2 主题；`verify_canonical_truth.py:98-99` 只校验 STATUS.md 文本含 "96/96" 字样，不重算几何。它证明的是"外壳矩形与参考值相符"，被表述成了"界面已对齐"。
6. **既有审计实证**：`dist/gui-audit/audit-2026-11-30/gui-layout-audit.json` 中 dashboard 唯一 issue 是 `P7EmptyTitle` 高度文字压力（空态标题 13 vs 20px），336px 卡片膨胀未被记为任何 issue；summary `clean=32, warn=8, error=0`。

### 2.5 门禁补丁规格（可直接起草）

新增断言（按优先级）：

1. **同级卡片高度极差**：同一 HBox/Grid 内同类卡片 `max(height) - min(height) ≤ 2px`；卡片实际高度 ≤ `sizeHint.height() + 8px`（防 Preferred 链膨胀）。
2. **页面纵向空白占比**：可见主区内，最末内容下沿到页尾的空白高度 / 视口高 ≤ 25%；超出即 warn/error。
3. **导航项左缘对齐**：同一 `QListWidget` 内所有条目文本左边界 x 极差 ≤ 1px；分组眉文与条目文左缘对齐。
4. **字号档位**：全样式表 `font-size` 去重后档位 ≤ 6，超出 warn。
5. **视口覆盖**：采集与门禁必须包含 1920x1080；矩阵为 3 视口（1180/1440/1920）× 2 主题 × 16 模块。
6. **文字裁切硬断言**：QLabel 非 wrap 时 `horizontalAdvance(text) > contentsRect.width()` 直接 error（去掉 +12 容忍）；按钮同理去掉 +8。
7. **策略审计**：遍历可见 QFrame/QLabel，对纵向 `Preferred` 且父布局无尾 stretch 的容器上报"潜在膨胀容器"清单。
8. **主题覆盖矩阵**：实例化控件类型 ∩ 无 QSS 选择器类型 = 空集（当前命中 QCheckBox，见 C-code-10）。
9. **退出码挂钩**：任一 error 级 issue 必须使进程退出码非 0；warn 计入 summary 但不阻断。
10. **真实度量复核通道**：保留离屏门的同时，增加真机/高 DPI 采样一次，核对状态栏行高、侧栏条目总高。

---

## 三、结论摘要

1. KPI 卡 300px 空洞不是空态，是布局链缺尾部 stretch + 卡片默认 Preferred 策略被纵向撑开；offscreen 实测卡高 336px（sizeHint 42px），既有采集 JSON 记录 253px。
2. 间距/固定高度/字号三类批量问题已出全量清单与频次表：间距非模数取值 257 次、硬编码尺寸 71 处、字号 17 档；多数为系统性节奏问题，未逐行列流水账。
3. 标题栏品牌名裁切、右上状态簇挤压、侧栏底部裁切、状态栏贴边四项中，代码侧可确定的是"无省略兜底 + 宽度/高度写死"；左缘裁切与真机底部裁切offscreen 不可复现，标注 [待定]，需 A/B 路截图坐标复核。
4. 门禁只量外壳矩形与滚动条/文字压力，未对内容区卡片一致性、纵向空白占比、基线对齐、字号档位做任何断言；退出码恒为 0，warn/error 不阻断；1920x1080 全链路缺席。
5. "96/96"是外壳矩形与参考值相符的计数，不含内容对齐判定；现有采集 JSON 里缺陷几何被序列化但无人判读。

**最严重 3 条**：C-code-01（KPI 卡空洞，P0）、C-code-02（主区缺收口 stretch，系统性 P1）、2.4 节门禁机制（外壳矩形断言 + 退出码不阻断，导致缺陷全量漏网）。
