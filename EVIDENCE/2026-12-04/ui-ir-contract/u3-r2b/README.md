# U3b — serial_studio 壳层改造（跨主内容全宽顶部区）

日期：2026-12-05（U3b 执行）
基线：`30c19b2`（U3-r2 收口）
纵切：`serial_studio × normal × dark × 1440×900`
任务卡：`TASKS/TASK-0003-ui-ir-contract.md`

## 一句话

把页头 / 页签 / 链路条从左侧 splitter 的 908px 内提出，做成跨主内容 1240px 的顶部区，右栏从 link_bar 下方开始；九维 bounds 从 0/8、max 656.75px 收敛到 **5/8、max 118.5px**，截图不退化。

## 改了什么（壳层，只动 serial_studio 路径）

1. `SerialStudioPanel` 新增 `page_chrome` 列（页头 + 真实 tab bar + 链路条），与 `body_column`、`evidence_strip` 分开；`mount_page_chrome()` / `unmount_page_chrome()` / `mount_evidence_strip()` / `unmount_evidence_strip()` 由宿主调用。
2. `ProtoLinkMainWindow` 新增 `page_chrome_host`（splitter 上方）与 `page_evidence_host`（splitter 下方），只在 `serial_studio` 挂载；其它页行为不变。
3. `PageTabs(external_bar=True)`：页签 region 改用真实 `QTabBar`（`P7PageTabBar`，34px，非拉伸），与 `QTabWidget` 双向同步；页签仍切换真实页面控件，不是高亮条。
4. 壳层几何对齐 reference：titlebar 38px、sidebar 通高、body/content 间距 0、content 行 12/10/12/8、`.content` 主/栏 gap 10、WindowSurface 无边框、QMainWindow separator 0、serial 页隐藏 24px 状态栏（reference 无状态栏，底部是 32px dock）。
5. `EvidenceStrip` 固定 26px；`PageHeader` 外边距 16/12/16/10 且最小 88px。
6. hosted 模式内部高度按 reference：工具栏 39、表格 300、发送台 224、历史卡 198；compact 视口仍走 198 合同。

## 语义修正（不是改阈值）

- `tabs` region：`object_name` 从整个 `P7PageTabWidget` 改为真实 tab bar `P7PageTabBar`。旧映射把 691px 的页面主体当成页签条，是语义错误。
- `send_history` region：`object_name` 从内层 `SerialSendHistoryTable` 改为卡片 `SerialSendHistoryCard`，与 reference 的 `card-2` 同层级。
- verifier `_page_roots()`：只扩大“到哪里找控件”，加入 `page_chrome_host` / `page_evidence_host` 两个宿主；阈值、reference、fixture 未改。

## 九维结果（本轮）

| 维度 | 结果 | 说明 |
|---|---|---|
| structure | **7/7 PASS** | missing=[]、product_gap=[] |
| bounds | 5/8，max **118.5px** | 页头/页签/链路条/证据条 ≤2px；rail 2px |
| type | fail | line-height proxy，U3-04 跟进 |
| color | fail | palette Window 未接 token |
| icons | fail | 未接图标断言 |
| states | fail | set_state 端点，非业务可达 |
| interactions | fail | 未逐动作断言 |
| a11y | fail | 只验最小点击区 |
| screenshot | SSIM **0.24304** / MAE **13.072** | 基线 0.23877 / 13.297，不回退 |

> gate 仍 `fail`：这是预期的红色基线，除 structure/bounds/截图外六维仍红。不宣称 1:1。

## 逐区 bounds（px）

| region | 实际 | reference | Δ |
|---|---|---|---|
| page_header | 200,38,1240,88 | 200,38,1240,88.25 | 0.25 |
| tabs | 200,126,1240,34 | 200,126.25,1240,34.25 | 0.25 |
| link_bar | 200,160,1240,30 | 200,160.5,1240,30 | 0.5 |
| evidence_strip | 200,842,1240,26 | 200,842,1240,26 | 0.0 |
| rail | 1129,201,298,632 | 1128,200.5,300,633.5 | 2.0 |
| receive_table | 213,240,904,300 | 212,200.5,906,358.5 | 58.5 |
| send_console | 213,438,904,224 | 213,419.25,904,138.75 | 85.25 |
| send_history | 213,635,904,198 | 212,567,906,197.75 | 68.0 |

## 门禁

- 定向测试：42 passed / 1 skipped（`tests/test_ui_serial_panel.py`、`test_ui_main_window.py`、`test_ui_page_tabs.py`）
- 全量：**580 passed / 1 skipped**（单进程 `pytest tests/`）
- `check_core.py --json`：19 PASS / 1 WARN / 0 FAIL（WARN 为根目录 `dist/`，既有）
- 合同 lint：PASS（8 region / 8 state / 7 action）

## 已知限制 / 未做

- 全量测试的逐文件入口 `scripts/run_full_test_suite.py` 在 `test_ui_script_console_panel.py` 退出时报 Windows 堆损坏（0xC0000374）；该现象在**基线 30c19b2 同样复现**，不是本轮引入。单进程全量 580/1 通过。
- 发送台仍 224px（reference 138.75）：reference 把发送条嵌在收发卡内部，而生产是独立控件；本轮不做控件合并，记入剩余差异。
- 表格 300px（reference 179px）同理，属于控件内部结构差异，不是壳层问题。
- 像素仍 0/16；U3 未过，不进入 U4，不铺 16 页。

## 复跑

```powershell
.\.venv\Scripts\python.exe design\p8\verify\verify_page_alignment.py --page serial_studio --state normal --theme dark --width 1440 --height 900
```
预期仍退出 1（六维红），structure/bounds/截图三项见上表。
