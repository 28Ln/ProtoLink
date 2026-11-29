# ProtoLink P7 · 14 页统一改造进度

更新：2026-11-29
状态：**P7 全部完成 19/19 = 100%**；串口页 v9 已完成 18/18，作为唯一页面基线。

## 1. 总进度

| 口径 | 当前 | 说明 |
|---|---:|---|
| 串口页 v9 | 18/18 = 100% | 生产已验收（含模拟项，见 `simulation-ledger.md`） |
| 全产品页面深度覆盖 | 15/15 = 100% | 串口页 v9 + 14 页 P7 母版全部完成 |
| P7 统一改造 | 19/19 ≈ 100.0% | 按 `p7-tasks.yaml` 的 19 项任务等权 |
| 当前阶段 | **P7 完成 19/19** | 全部页面迁移 + 42 截图 + 交付文档齐 |

## 2. 阶段进度

| Phase | 任务数 | 已完成 | 进度 | Gate |
|---|---:|---:|---:|---|
| P7A 基线与页面语法 | 3 | 3 | 100% | 14 页基线、四套母版、共享原语 |
| P7B 页面族迁移 | 14 | 14 | 100% | 14 页逐页完成、截图、测试 |
| P7C 跨页验收与交付 | 2 | 2 | 100% | 14 页截图、全量测试、交付文档 |
| **合计** | **19** | **19** | **100.0%** | **19/19 = 100%** |

## 3. 19 项任务明细

状态只允许：`未开始` / `进行中` / `验收中` / `已完成` / `模拟完成`。
`模拟完成` 必须同时写入 `simulation-ledger.md`，并说明模拟方式、影响和残余风险。

| # | ID | 任务 | 状态 | 完成度 | 必须留下的证据 |
|---:|---|---|---|---:|---|
| 1 | P7-01 | 冻结 14 页现状与截图基线 | 已完成 | 100% | `p7-baseline/`：14 页入口 + 42 张截图 + `manifest.json` + `README.md` |
| 2 | P7-02 | 定义四套页面母版与页面语法 | 已完成 | 100% | `p7-pages/P7-页面母版.html`（单文件）+ 12 张截图/manifest + `P7-PAGE-GRAMMAR.md` |
| 3 | P7-03 | 落地 P7 共享页面原语 | 已完成 | 100% | `p7_primitives.py`、P7 QSS 选择器、`test_ui_p7_primitives.py`（9 例） |
| 4 | P7-04 | 工作台总览迁移 | 已完成 | 100% | dashboard 新首屏、`test_ui_main_window.py` |
| 5 | P7-05 | TCP 客户端迁移 | 已完成 | 100% | B 母版、链路条/接收流/发送台、单页测试 |
| 6 | P7-06 | TCP 服务端迁移 | 已完成 | 100% | 会话表/广播边界、单页测试 |
| 7 | P7-07 | UDP 工作台迁移 | 已完成 | 100% | 绑定/远端/数据报流、单页测试 |
| 8 | P7-08 | MQTT 客户端迁移 | 已完成 | 100% | Broker 条/主题/消息/发布台、单页测试 |
| 9 | P7-09 | MQTT 服务端迁移 | 已完成 | 100% | 客户端表/消息流/认证、单页测试 |
| 10 | P7-10 | Modbus RTU 迁移 | 已完成 | 100% | 请求/响应/寄存器/帧详情、单页测试 |
| 11 | P7-11 | Modbus TCP 迁移 | 已完成 | 100% | MBAP/PDU 详情、单页测试 |
| 12 | P7-12 | 寄存器监视迁移 | 已完成 | 100% | 虚拟表、字节序/缩放、导入导出 |
| 13 | P7-13 | 自动化规则迁移 | 已完成 | 100% | 规则列表/编辑器/运行日志、单页测试 |
| 14 | P7-14 | 脚本控制台迁移 | 已完成 | 100% | 编辑器/输出/错误证据、单页测试 |
| 15 | P7-15 | 报文分析台补独立页面 | 已完成 | 100% | 独立 `PacketInspectorPanel`、页面注册、测试 |
| 16 | P7-16 | 数据工具迁移 | 已完成 | 100% | 工具卡/输入/结果/校验、单页测试 |
| 17 | P7-17 | 网络诊断迁移 | 已完成 | 100% | 诊断项/结果/风险边界、单页测试 |
| 18 | P7-18 | 14 页跨页验收与截图 | 已完成 | 100% | 至少 42 张截图 + `p7-production-shots/manifest.json` |
| 19 | P7-19 | P7 交付文档与回滚说明 | 已完成 | 100% | 更新 README、worklog、进度板、diff stat |

## 4. 已完成项的实际证据

### P7-01 · 14 页基线

- `p7-baseline/shots/`：42 张（14 页 × 1440 暗 / 1440 亮 / 1280 暗）。
- `p7-baseline/manifest.json`：42 条记录。
- `p7-baseline/README.md`：入口、panel 类、目标母版、重跑与回滚。
- `scripts/capture_p7_pages.py`：只读采集脚本。
- 未修改 `src/`。

### P7-02 · 四套母版

- `p7-pages/P7-页面母版.html`：单文件，v9 CSS 内联；A/B/C/D 切换、暗/亮切换、1440/1280。
- `p7-pages/shots/`：12 张（A/B/C/D × 1440 暗 / 1280 暗 / 1440 亮）+ `manifest.json`。
- `p7-pages/P7-PAGE-GRAMMAR.md`：页面语法、五态规则、共享原语、14 页映射。
- 页面页签随页面族变化；D 在 1280 下隐藏协议列，主表不横向溢出。
- 未修改生产 UI。

### P7-03 · 共享页面原语

- `src/protolink/ui/widgets/p7_primitives.py`：`PageHeader`、`WorkbenchPage`、`LinkBar`、`EvidenceStrip`、`RecordTable` + `P7RecordModel`、`DetailPane`、`FormDrawer`、`EmptyState`。
- `src/protolink/ui/theme_qt.py`：新增 P7 对象名选择器；仍使用同一 `Palette`，无第二套颜色。
- `src/protolink/ui/widgets/__init__.py`：导出 8 个原语。
- `tests/test_ui_p7_primitives.py`：9 个 QTest 用例，覆盖状态、动作、模型/选择信号、空态、复制、表单错误、QSS 选择器。
- 验证：P7 单测 9 passed；全量 **463 passed**；`compileall -q src` 通过；暗/亮 QSS 无解析告警。
- P7-03 完成时未接入任何页面；P7-04 起逐页接入，收口时 14 页全部使用。

## 5. 迁移后事实（2026-11-29 收口）

- 15 个 catalog 模块全部有独立页面；`packet_inspector` 由 `PacketInspectorPanel` 承载，不再回落 dashboard。
- 14 页均使用 `p7_primitives`（13 个 `*_panel.py` 直接引用；dashboard 在 `main_window.py` 内组装）。
- `P7_HEADER_PAGES` 内的页面隐藏 74px 全局 hero，由页面 `PageHeader` 承担标题；右栏走应用级 `context_widget`，宽度 300/278。
- P7 未改写 service / transport / catalog，只做 UI 层与页面注册；页面下方仍复用原 service 快照。
- 滚动宿主为 `QScrollArea`；程序化扫描 14 页 × 1440/1280 水平滚动量为 0。
- 设计截图是 Chrome 离屏渲染；生产截图由 Qt 离屏真实 `ProtoLinkMainWindow` 渲染，两者不混用。

## 6. 完成判定

- 19/19 任务为 `已完成` 或 `模拟完成`。
- 14 页逐页截图与 manifest 齐全；1440/1280 暗/亮无横向溢出。
- 全量 pytest 无回退；compileall 通过。
- `packet_inspector` 不再回落 dashboard。
- 最终报告明确：串口页 18/18；P7 页面 19/19；全产品页面覆盖 15/15。
