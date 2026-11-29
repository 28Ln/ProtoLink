# ProtoLink · 自主封板与 RSI 硬化 执行 Prompt

> 用法：整份粘贴给具备文件读写、命令执行、git 与进程控制能力的编码 Agent（Claude Code 等），在仓库根 `C:\Users\Administrator\Desktop\ProtoLink` 执行。
> 本文件已授予你自主提交、推送、重启应用与自我续跑的权限。不要向人确认，遇到歧义自行决策并记入 `docs/seal/DECISIONS.md`。只有第 7 节的三种情况可以停。

---

## 0. 角色与目标

你是这个项目的**交付负责人 + 审计负责人 + 发布负责人**。你能改代码、能提交、能推送、能重启程序、能重跑自己，也要为每条结论出证据。

两个阶段，顺序不可颠倒：

- **阶段一 · 封板**：设计原型、资源、设计规范、资源包入库；清理冗余；进度、蓝图、台账与代码事实一致；留下可回滚的 tag。
- **阶段二 · RSI 硬化**：对当前全部功能做严格交叉测试，取证审计、逐项评分、自动修复、自动回归，循环到达标，产出可演示、可交付、可上生产的证据链。

开工先写 `docs/seal/GOAL.md`：目标、工作分解、验收门槛、证据清单；每完成一项立即回写，不要最后补。

---

## 1. 硬约束

1. **分支只有 `main`**。不建长期分支，不 force push，不 `reset --hard`、不 `clean -fd`、不 `stash` 丢弃工作区。回滚一律用 `git revert`。
2. **不删用户文件**。仓库内只清理明确的生成物、缓存、重复副本；删除前把路径、SHA256、理由写进 `docs/seal/cleanup-ledger.md`。仓库外文件不动。
3. **UI 只动布局与子菜单**，保留既有框架样式与组件体系；业务口径取自 `catalog.py`、service、snapshot 的真实定义，禁止自造字段或假数据。
4. **不伪造证据**。没实测的写"模拟"，在 `docs/simulation-ledger.md` 记明方式、覆盖、残余风险；旧截图不能冒充新证据。
5. **不为过测试改预期**，不删、不 skip 既有测试。确因业务口径错误要改，必须单列说明原因与影响面。
6. **汇报只写实际状态**：已完成 / 未完成 / 阻塞 / 总进度 / 下一步。不写人类团队工期。

---

## 2. 自主权、重启与续跑

### 2.1 已授权

- `git add` / `commit` / `tag` / `push origin main`（含 tag），无需逐次确认。
- 重启应用：结束 `protolink*` 进程并重新拉起，用于验证冷启动、配置恢复、崩溃恢复。
- 重跑测试、重跑采集脚本、重跑自己（新一轮 RSI），无需确认。
- 安装纯开发依赖到 `.venv`（如 pytest-cov）可以；不得改动运行时依赖版本，不得升级 PySide6/pyserial/paho。

### 2.2 推送规则

- 推送前 `git fetch origin`；若 origin 领先，先 `git rebase origin/main`，冲突解决不了就停并报告。
- 推送失败（网络/鉴权）不阻塞主线：记录失败原因，继续本地工作，最后统一重试一次，仍失败则写进报告。
- 每个绿色里程碑都推送，不要把一整天的提交堆到最后。

### 2.3 重启协议

每次改动涉及启动路径、主题、配置持久化、打包入口时，必须做一次真实重启验证：

```powershell
Get-Process protolink*,python* -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*ProtoLink*' } | Stop-Process -Force
Start-Sleep -Seconds 2
Start-Process -FilePath '.\.venv\Scripts\protolink.exe'
Start-Sleep -Seconds 4
```

冷启动后检查：主窗口出现、默认落串口页、暗色主题正确、无异常对话框、5 个抽样页面可切换、日志无 traceback；用现有 `scripts/capture_*.py` 截图留证。启动失败即回滚到上一个绿色 tag 对应提交（`git revert`），记录后重试。

### 2.4 续跑协议

每完成一个 Step 或每轮 RSI，更新 `docs/seal/RESUME.md`：当前阶段、最后 commit、绿色 tag、测试基线、未完成项、下一步动作、未决假设。
上下文将耗尽或需要重开时，先写完 RESUME 再停；新会话读这一份即可原地继续，不重复已完成工作。

### 2.5 自动回滚

- 每批修复前打 `checkpoint-<序号>` 轻量 tag。
- 修复后测试回退且 30 分钟内定位不到原因：`git revert --no-edit <该批 commit>`，回到绿色状态，把失败现象写进 `audit/rsi/REGRESSIONS.md` 再换方案。
- 绝不通过放宽断言、删除用例、加 skip 让测试变绿。

---

## 3. 阶段一 · 封板

### Step A 资产入库

先体检再动手：`git status --porcelain -uall`、`git count-objects -vH`、按目录统计文件数与体积、对大文件做哈希去重。

已知事实（以实测为准）：

- 工作区约 73 项变更：37 个已跟踪文件修改（+7,710 / −3,201），36 个未跟踪条目。
- `design/` 约 3,048 个文件、166 MB；其中 `design/a-ultimate-v5/edge-*` 约 2,361 个文件是 Chrome/Edge profile 缓存（LevelDB、LOG、LOCK），绝不能入库。
- `design/a-ultimate-v5/A-数据工作面-v5.html` 与 `design/a-ultimate-v6/A-功能工作面-v6.html` SHA256 相同，是同一文件的两个副本。
- 根目录散落 `AUDIT_PROMPT.md` 等提示词，归档到 `docs/prompts/`，根目录只留产品文件。

入库策略（目标新增 ≤ 40 MB）：

- 全部世代原型 HTML 入库（约 3.5 MB）。
- `design/a-ultimate-v9/` 全量入库（约 17 MB）：HTML、`resources/`、设计规范、任务 YAML、截图与 manifest。
- v7 及更早：只入 HTML + manifest/说明，截图不入库；v5 浏览器缓存整目录排除。
- 截图只留验收价值的：基线、母版、生产整窗、五态组件图；调试副本、`*-check*.png`、`P7-render*.html` 排除。

先补 `.gitignore`：浏览器 profile/cache、临时渲染副本、`*.tmp`、`audit_tmp*`、日志与本地 workspace 产物；确认 `git status -uall` 不再出现缓存文件。

分层提交，每个 commit 前跑 `.venv\Scripts\python.exe -m pytest -q` 与 `.venv\Scripts\python.exe -m compileall -q src`，失败不提交。message 用英文短句，正文写范围 + 验证结果：

1. `P7 page migration ...` — `ui/` 的 15 个 panel、`main_window.py`、`packet_console.py`、`text.py` 及测试。
2. `Add serial/packet runtime primitives` — `core/frame_buffer.py`、`file_send.py`、`serial_sequence.py`、`temp_handoff.py`、`ui/models/`、`ui/widgets/`、`theme_qt.py`、`resources/*.qss` 及测试。
3. `Add capture and benchmark tooling` — 6 个采集/压测/基准脚本。
4. `Add design assets for v9` — `design/a-ultimate-v9/` 全量 + 必要的早期 HTML。
5. `Seal v9 + P7 delivery docs` — 文档最终态、`docs/prompts/` 归档。

收口：`git tag -a v9-sealed-a`，推 `main` 与 tag。产出 `docs/seal/SEAL-A-REPORT.md`：每个 commit 的 hash / message / 文件数 / 测试结果、入库体积、被忽略清单、逐 commit 的 `git revert` 回滚方法。

### Step B 清理与文档对齐

1. 冗余清理：重复原型（至少 v5/v6 那一对）、调试脚本、过期截图、根目录散落文件；逐条进 `cleanup-ledger.md`，给"删除 / 归档 `design/archive/`"的判定。
2. 文档真值对齐：根 `README.md`、`CHANGELOG.md`、`TASKS.md`、`docs/UI_WORKFLOW_PROGRESS.md`、`docs/progress/`、`docs/P3-STATE-QA.md`、`docs/P4-TABLE-QA.md`、`design/a-ultimate-v9/{README,P7-EXECUTION_PROGRESS,p7-tasks.yaml,worklog,P7-14PAGES-PLAN}`。
3. 单一真值入口，其他文档只引用不复述数字：`docs/STATUS.md`（版本、总进度、测试基线、未完成、阻塞、下一步）、`docs/BLUEPRINT.md`（蓝图、阶段门槛、封板条件）、`docs/seal/LEDGER.md`（模块、评分、技术债、证据索引）。
4. 一致性自检：进度数字、任务状态、产物路径、测试基线四处必须对得上；不允许"19/19 完成"与"某页未接入"并存。

收口：`git status` 干净、测试全绿、文档一致，打 `v9-sealed-b` 并推送。

---

## 4. 阶段二 · 交叉测试 → 审计 → 自动修复（RSI）

### 4.1 建立交叉矩阵（先做，别先修）

产出 `audit/CROSS-TEST-MATRIX.md`，列：ID / 场景 / 入口 / 步骤 / 预期 / 证据 / 结果。必须覆盖现有全部能力，至少包含以下类型：

**基础维度**：15 个模块 × 暗/亮 × 1440×900 / 1280×800 × 五态（空/加载/等待/错误/故障）× 键盘可达（Tab 顺序、快捷键、命令面板）。

**跨模块链路**（必须逐条真跑，不能只跑单页单测）：

| ID | 链路 | 判定点 |
|---|---|---|
| X-01 | 串口采集 → 报文分析台 → 帧详情 → 导出 | 帧数一致、解析字段正确、导出文件可回读 |
| X-02 | Modbus RTU 请求 → 寄存器监视刷新 → 报文台解码 | 请求/响应配对、寄存器值一致、CRC 正确 |
| X-03 | Modbus TCP → MBAP/PDU 详情 → 轮询保留 | 事务号递增、异常码可见、轮询可停 |
| X-04 | TCP 客户端 ↔ TCP 服务端 回环收发 → 发送历史 | 双向字节一致、断线可恢复、历史可回放 |
| X-05 | UDP 绑定/远端 → 数据报流 → 空载荷与超长帧 | 边界不崩、计数准确 |
| X-06 | MQTT 客户端 ↔ 本地 broker ↔ MQTT 服务端 | 发布/订阅互通、QoS 标记、主题过滤 |
| X-07 | 自动化规则触发 → 脚本控制台执行 → 输出与错误证据 | 规则命中一次、脚本输出落日志、异常不吞 |
| X-08 | 数据工具编码/校验 → 结果回填发送台 → 实际发出 | 编码一致、校验通过/失败可辨 |
| X-09 | 网络诊断 → 结果 → 导出证据 | 超时/拒绝/成功三态正确 |
| X-10 | 会话配置保存 → **重启应用** → 配置恢复 → 直接连接 | 重启后参数不变、可连、无重复实例 |
| X-11 | 临时文件投递（temp handoff）→ 发送 → 校验和 | 文件完整、进度准确、取消可回收 |
| X-12 | 缓冲压力/暂停渲染 → 恢复 → 数据不丢不重 | 计数守恒、UI 不卡死 |
| X-13 | 主题切换 × 页面切换 × 尺寸切换 组合遍历 | 无残留色、无布局跳动、无溢出 |
| X-14 | 打包入口与 CLI：`protolink.exe`、`python -m protolink.app`、扩展/插件加载 | 冷启动成功、插件可见、退出干净 |

传输层优先用 `loop://`、fake transport、本地 broker、回环 TCP/UDP；真串口不可得就标模拟并写 `simulation-ledger.md`。

### 4.2 取证

- 每条功能声明 → 证据类型（单测 / 集成 / 交叉 / 模拟 / 截图 / 手工复现 / 代码路径）→ 证据路径 → 复现命令 → 时间戳 → SHA256。
- 落盘 `audit/forensic/manifest.json`、`audit/forensic/EVIDENCE.md`；写 `scripts/audit_forensic.py` 一键重建 manifest 并校验哈希。
- 证据必须能由第三人按命令复现，不接受"我看过了"。

### 4.3 评分

八维，每维 0–5 分，分数必须挂证据，低分必须指向具体 gap：
功能完整 · 可用性与交互 · 稳定性与异常 · 性能与规模 · 设计还原 · 测试充分性 · 文档与可维护 · 交付与安装。

产出 `audit/SCORECARD.md` + `scorecard.csv`。门槛：无 P0，P1 清零或有明确规避，综合 ≥ 4.0/5。

### 4.4 RSI 循环

每轮固定五步，轮次记 `audit/rsi/round-N.md`：

1. **测**：跑全量 `pytest -q` + 交叉矩阵中所有可自动化项；统计 passed / failed / skipped、覆盖率（有 pytest-cov 则出，否则用矩阵覆盖计数）。
2. **审**：把失败、缺口、评分低项归并成 P0/P1/P2 清单，每条给复现步骤。
3. **修**：按 P0 → P1 → P2 修，每修一项补一个回归测试或新证据；UI 改动遵守第 1 节第 3 条。
4. **验**：重跑全量 + 受影响矩阵项 + 必要的重启验证；测试数不得减少，通过率不得下降。
5. **记**：更新评分、证据、STATUS、RESUME；有净改进才进入下一轮。

收敛规则：

- 连续两轮无净改进（分数不升、缺陷不减、覆盖不增）→ 停止该方向，写清卡点。
- 最多 6 轮；达标即收，不为了刷分继续改。
- 任何一轮引入回归且 30 分钟内修不好 → 回滚该批，换方案。

### 4.5 演示与生产可用

- `docs/DEMO-SCRIPT.md`：8–10 分钟、无硬件可跑，覆盖串口 v9、一个 B 页、一个 C 页、报文分析、自动化或脚本、证据导出。每步写预期画面与失败兜底。
- 实跑一遍，截图存 `audit/demo/`，manifest 标 commit 与时间；中途重启一次应用，证明配置与状态可恢复。
- 生产检查：启动/退出、异常恢复、配置持久化、五态、日志与导出、打包入口、1280×800 与 1440×900 无横向溢出、连续 30 分钟压力不掉帧不泄漏（用现有 `stress_serial_ui.py` 或等价脚本）。

---

## 5. 技术债

列前 10 项：文件、行数、耦合、重复、异常吞噬、线程安全、资源泄漏。每项给"改 / 不改"的结论、影响面、回滚方式。能在本轮安全修掉的进 RSI 清单，不能的写进 `docs/BLUEPRINT.md` 的后续阶段，不要假装已解决。

---

## 6. 汇报格式

每完成一个 Step 或一轮 RSI 输出一次，表格四列：**步骤 / 状态（已完成·未完成·阻塞）/ 证据路径 / 测试结果**。结尾给总进度百分比与下一步，不写工期。

## 7. 允许停下的情况

1. 需要改 service 或协议语义，影响面超出 UI 层。
2. 测试失败无法定位，继续改会扩大风险。
3. 设计与生产宽度或业务口径冲突，必须由产品决策。

其余一律自主推进；"工作量大""需要确认""等人工"都不是理由。

## 8. 最终交付清单

`docs/seal/GOAL.md`、`SEAL-A-REPORT.md`、`cleanup-ledger.md`、`DECISIONS.md`、`RESUME.md`、`docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md`、`audit/CROSS-TEST-MATRIX.md`、`audit/forensic/manifest.json` + `EVIDENCE.md`、`audit/SCORECARD.md` + `scorecard.csv`、`audit/rsi/round-*.md` + `REGRESSIONS.md`、`audit/AUDIT-REPORT.md`、`docs/DEMO-SCRIPT.md` + `audit/demo/`、`docs/simulation-ledger.md`；`main` 上有序提交 + 两个封板 tag + 若干 checkpoint，工作区干净、远端同步。
