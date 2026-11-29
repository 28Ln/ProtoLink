# ProtoLink · A v2 全工作面设计包

**这是设计包，不是已经改好的生产 UI。** 15 页布局、配色、文案、截图、QSS 和改造任务图都在这里；`src/protolink` 还没有按它改造。

- 设计包版本：`2.0.0` · 2026-11-28
- 设计方向：A「精密仪表」· PySide6 / Qt Widgets
- 参考窗口：1440×900 · 最小 1180×760 · 100/125/150% DPI
- 页面：15 个 · 双主题 · 30 张正常态截图 · 15 张实机对照 · 9 状态 · 8 浮层 · 4 响应式
- 工作流：31 任务，P0–P5，六阶段

## 先看哪两个文件

1. `A-设计系统-v2.html` — 现状、15 页矩阵、色板/布局/字体、五状态、长数据、资源清单、31 任务。
2. `A-全页面-终极版.html` — 可交互原型。支持：
   - `?page=dashboard` 等 15 个页面 id
   - `?theme=dark|light`
   - `?state=normal|empty|waiting|processing|error`
   - `?dock=collapsed|expanded`
   - `?overlay=cmdk|help|temp`
   - `?pause=1`

直接双击即可打开；不需要本地服务器。

## 当前真实状态

| 维度 | 状态 | 说明 |
|---|---|---|
| 实际功能页 | **14 / 15** | `packet_inspector` 没有独立页，导航回落 dashboard |
| A 级页面定稿 | **0 / 15** | 实机界面尚未按任何一页定稿 |
| v2 设计覆盖 | **15 / 15** | 15 页 × 暗/亮，截图与规范齐全 |
| 生产 Qt 改造 | **0 / 15** | 本轮只交付设计与资源；`src/protolink/ui/theme_qt.py` 仍是旧版 |
| 全量测试基线 | **388 passed** | 以实际执行结果为准；不要升级 PySide6 6.12 |
| smoke-check | **smoke-check-ok** | 现有代码基线，不代表 v2 已合入 |

### 15 个模块

`dashboard` · `serial_studio` · `modbus_rtu_lab` · `modbus_tcp_lab` · `mqtt_client` · `mqtt_server` · `tcp_client` · `tcp_server` · `udp_lab` · `packet_inspector` · `register_monitor` · `automation_rules` · `script_console` · `data_tools` · `network_tools`

### 设计覆盖 ≠ 细节全部已定

已定的：五个页面原型、报文分析台“独立页 + Dock 摘要”、默认暗色、1180 最小窗、动效口径、长数据策略。

尚未定的（非阻塞）：150% DPI 截图、字体子集/安装包资源、真实设备故障样本扩充、P4 性能数字在目标机复测。产品侧如果还要改页面信息架构，先改 `page-specs.md`，再动 Qt。

## 目录

```
design/a-ultimate-v2/
├─ A-设计系统-v2.html          # 设计系统 + 现状 + 页面矩阵
├─ A-全页面-终极版.html        # 15 页交互原型
├─ README.md
├─ resources/
│  ├─ design-tokens.json       # v2 token：布局/字体/双主题/状态/数据/动效/Qt
│  ├─ theme_qt.py              # QSS + QPalette 生成器（ThemeManager）
│  ├─ theme_dark.qss
│  ├─ theme_light.qss
│  ├─ page-specs.md            # 15 页逐页规范 + 验收
│  ├─ copy-deck.md             # 15 页四状态文案
│  ├─ qa-matrix.md             # 设计包/页面/状态/长数据/回归
│  ├─ objectname-map.md        # 既有 objectName 不改名 + 新增原语
│  ├─ motion.md                # 动效口径
│  ├─ workflow.yaml            # 31 任务，可直接执行
│  ├─ workflow-state.json      # 任务完成状态（初始为空）
│  └─ diagrams/                # 5 张 SVG：壳层/原型/状态机/数据/动效
├─ screenshots/
│  ├─ pages/                   # 30 张 15×2
│  ├─ actual/                  # 15 张实机对照（来自 docs/progress）
│  ├─ states/                  # 9 张
│  ├─ overlays/                # 8 张
│  ├─ responsive/              # 4 张
│  └─ design-doc/              # 设计文档分段 QA
├─ tools/                      # build / capture / check
├─ A-终极资源包-v2.zip
└─ asset-manifest.json
```

## 设计口径（改造时不要跑偏）

- **壳层**：侧栏 226 / 64、顶栏 50、页签 38、状态条 28、Dock 216 / 34、状态栏 25。
- **颜色**：石墨/黄铜暗色 + 暖纸亮色；1px 边框、2/3px 圆角、无阴影、无渐变、无 glow。
- **字体**：UI 用 Microsoft YaHei UI / Segoe UI；地址、帧长、RTT、寄存器用等宽数字。
- **页面**：五个原型（overview / request / terminal / matrix / inspector），不是 15 套复制。
- **状态**：normal / empty / waiting / processing / fault；故障必须给 `faultCode / owner / boundary / evidence / last success / recovery`。
- **长数据**：暂停只冻结视图，采集继续；50k 活帧只渲染视口；24h / 500MB 证据保留；1:10 降采样只影响显示；流式导出不丢原始字节。
- **动效**：fast 120 / base 160 / slow 220 / theme 180 / toast 1900；尊重 reduced-motion。
- **约束**：不重命名既有 `objectName`；PySide6 锁定 6.8.3；不重写 React/Tauri。

## 如何跑改造工作流

`resources/workflow.yaml` 是任务图，不是工期表。每个任务有：

- `reads`：动手前必须读的文件
- `writes`：允许改的文件（未写表示不改生产文件）
- `actions`：具体动作
- `exit_gate`：通过条件
- `rollback`：回滚方式

执行顺序按 `depends_on`。不要跳阶段；每个 `exit_gate` 通过后再进下一批。

```powershell
cd C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v2
C:\Users\Administrator\Desktop\ProtoLink\.venv\Scripts\python.exe tools\check_delivery.py
C:\Users\Administrator\Desktop\ProtoLink\.venv\Scripts\python.exe tools\workflow_next.py
```

`workflow_next.py` 会按依赖选出下一批可执行任务（初始只有 `P0-01`），完成后用 `--complete P0-01` 记账；`resources/workflow-state.json` 只记录任务完成状态，不记录工期。

先做 `P0-01`（冻结基线）、`P0-02`（审计 15 页注册）、`P0-03`（冻结设计决策）。  
然后 `P1-01` 把 `resources/theme_qt.py` 复制进 `src/protolink/ui/theme_qt.py`，`P1-02` 接 ThemeManager；**不要直接替换整棵控件树**。  
`P2` 只改壳层，`P3` 才逐页改内容；`P4` 才接长数据；`P5` 才截最终图与打包。

## 验收命令

```powershell
cd C:\Users\Administrator\Desktop\ProtoLink
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m protolink --smoke-check
```

当前基线 388 passed / smoke-check-ok；改造后必须保持不回归。P4 只有跑完 8h soak 和导出回读，才能说“长数据完成”。

## 已知缺口（不要写成已完成）

- `src/protolink/ui/theme_qt.py` 仍是旧版（22,044 B），设计包里的 v2 是 35,732 B。
- `packet_inspector` 生产页未注册；报文分析台目前只是设计与原型。
- FrameBuffer 24h/500MB 淘汰尚未接 inspector；加载更早、降采样、流式导出、8h soak 未完成。
- 真实 Qt 截图、150% DPI 截图、字体子集/安装包资源未验证。
- 旧包 `design/a-ultimate/` 是已验收基线，保留不覆盖。

## 生成与校验

```powershell
cd design\a-ultimate-v2
node tools\build_fullpage.js          # 重建原型
node tools\build_design_system.js     # 重建设计系统页
node tools\capture_pages.js           # 30 张页面截图（需 Chrome CDP 9223）
node tools\capture_states.js          # 状态/浮层/响应式
python tools\check_delivery.py        # 资源与任务图校验
```

批量截图需要 Chrome 调试端口 9223；它使用 ASCII 临时副本 `%TEMP%\protolink-v2-preview.html`，避免中文 `file://` 查询串在部分 Chrome 版本下失效。原型本身仍可直接打开。
