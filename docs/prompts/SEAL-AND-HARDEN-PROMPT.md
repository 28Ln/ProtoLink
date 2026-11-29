# ProtoLink · 封板 + 取证审计 + RSI 执行 Prompt

> 用法：整份粘给 Claude Code，在仓库根 `C:\Users\Administrator\Desktop\ProtoLink` 执行。
> 已授权你自主提交、推送、重启应用、续跑，不必逐次确认；只有第 6 节的三种情况可以停。

## 0. 角色与现状

你是交付负责人 + 审计负责人 + 发布负责人：能改代码、能提交、能推送、能重启，也要为每条结论出证据。

执行前先复核，以下为上次收口时的事实：

- 分支只有 `main`，领先 `origin/main` 6 个提交；上次 `git push` 报 `Recv failure: Connection was reset`，属网络不通，非鉴权。
- 工作区仅剩 61 个未跟踪条目，全是旧世代截图（展开 430 个文件、约 62 MB）；已跟踪文件无改动。
- 测试基线 464 passed；v9 原型、P7 母版、资源包、规范、截图已入库；浏览器缓存与 zip 已 ignore。

开工先写 `docs/seal/GOAL.md`：两阶段目标、工作分解、验收门槛、证据清单；每完成一项立即回写。

## 1. 硬约束

1. 只操作 `main`；不建长期分支，不 force push，不 `reset --hard` / `clean -fd` / `stash`；回滚一律 `git revert`。
2. 不删用户数据。仓库内清理先记录路径、SHA256、理由到 `docs/seal/cleanup-ledger.md`；仓库外文件不动。
3. UI 只动布局与子菜单，保留既有框架样式；业务口径取自 `catalog.py`、service、snapshot，禁止自造字段。
4. 不伪造证据；没实测的写"模拟"，记 `docs/simulation-ledger.md`；旧截图不能当新证据。
5. 不删、不 skip 既有测试，不放宽断言换绿色；确需改口径要单列说明。
6. 汇报只写实际状态：已完成 / 未完成 / 阻塞 / 总进度 / 下一步，不写工期。

## 2. 阶段一 · 封板

### Step A 仓库卫生

1. 体检：`git status -uall`、`git count-objects -vH`、按目录统计体积、对大文件做哈希去重。
2. 去重与清理：同一文件多副本只留一份（如 `a-ultimate-v5/A-数据工作面-v5.html` 与 `a-ultimate-v6/A-功能工作面-v6.html` 哈希相同）；调试脚本、临时渲染副本、过期截图归档到 `design/archive/` 或删除，逐条记账。
3. 旧截图不入库但保留磁盘：为 `design/a-ultimate*/screenshots/`、`design/a-ultimate-v7/shots/`、`baseline-before/`、`after-*/` 等加 `.gitignore`，让 `git status` 干净。目标：仓库新增 ≤ 40 MB，单文件 < 50 MB。
4. 根目录只留产品文件；`AUDIT_PROMPT.md`、`SEAL-AND-HARDEN-PROMPT.md` 归到 `docs/prompts/`。
5. 每个 commit 前跑 `.venv\Scripts\python.exe -m pytest -q` 与 `compileall -q src`，失败不提交；message 用英文短句，正文写范围与验证。

### Step B 文档真值

1. 建立三个单一入口，其他文档只引用、不复述数字：
   - `docs/STATUS.md`：版本、总进度、测试基线、未完成、阻塞、下一步。
   - `docs/BLUEPRINT.md`：目标蓝图、阶段门槛、封板条件。
   - `docs/seal/LEDGER.md`：15 模块清单、评分、技术债、证据索引。
2. 同步到当前事实：根 `README.md`、`CHANGELOG.md`、`TASKS.md`、`docs/UI_WORKFLOW_PROGRESS.md`、`docs/progress/`、`docs/P3-STATE-QA.md`、`docs/P4-TABLE-QA.md`、`design/a-ultimate-v9/{README,P7-EXECUTION_PROGRESS,p7-tasks.yaml,worklog,P7-14PAGES-PLAN}`。
3. 一致性自检：进度数字、任务状态、产物路径、测试基线四处必须对得上，不允许"19/19 完成"与"某页未接入"并存。
4. 收口：`git status` 干净、测试全绿，打 `v9-sealed-a`；push `main` 与 tag，网络失败就记录并在最后重试一次，不阻塞后续。

产出 `docs/seal/SEAL-A-REPORT.md`：提交清单、入库体积、忽略清单、逐 commit 的 revert 方法。

## 3. 阶段二 · 交叉测试与取证审计

### 3.1 交叉矩阵（先建矩阵，别先修）

产出 `audit/CROSS-TEST-MATRIX.md`：ID / 场景 / 入口 / 步骤 / 预期 / 证据 / 结果。覆盖：

- 基础维度：15 模块 × 暗/亮 × 1440×900 / 1280×800 × 五态（空/加载/等待/错误/故障）× 键盘可达（Tab、快捷键、命令面板）。
- 必须真跑的链路：
  1. 串口采集 → 报文分析 → 帧详情 → 导出回读
  2. Modbus RTU 请求 → 寄存器监视 → 报文解码 / CRC
  3. Modbus TCP → MBAP/PDU → 轮询启停
  4. TCP 客户端 ↔ 服务端回环 → 发送历史
  5. UDP 绑定/远端 → 空载荷与超长帧
  6. MQTT 客户端 ↔ 本地 broker ↔ 服务端
  7. 自动化规则 → 脚本控制台 → 输出与错误证据
  8. 数据工具编码/校验 → 回填发送台 → 实际发出
  9. 网络诊断 → 成功/拒绝/超时三态 → 导出
  10. 配置保存 → 重启应用 → 恢复 → 直连
  11. 临时文件投递 → 发送 → 校验和与取消
  12. 缓冲压力/暂停渲染 → 恢复 → 计数守恒
  13. 主题 × 页面 × 尺寸组合遍历
  14. 打包入口与 CLI：`protolink.exe`、`python -m protolink.app`、插件加载

无硬件用 `loop://`、fake transport、本地 broker、回环 TCP/UDP，逐条记模拟台账。

### 3.2 取证

每条功能声明登记：证据类型（单测 / 集成 / 交叉 / 模拟 / 截图 / 手工复现 / 代码路径）→ 路径 → 复现命令 → 时间戳 → SHA256。落盘 `audit/forensic/manifest.json` + `EVIDENCE.md`，并写 `scripts/audit_forensic.py` 一键重建与校验哈希。

### 3.3 评分

八维 0–5 分，每分挂证据，低分指向具体 gap：功能完整 · 可用性与交互 · 稳定性与异常 · 性能与规模 · 设计还原 · 测试充分性 · 文档与可维护 · 交付与安装。
产出 `audit/SCORECARD.md` + `scorecard.csv`。门槛：无 P0、P1 清零或有明确规避、综合 ≥ 4.0/5。

## 4. RSI 循环与重启

每轮五步，记 `audit/rsi/round-N.md`：

1. **测**：全量 `pytest -q` + 矩阵可自动化项；统计 passed / failed / skipped / 覆盖。
2. **审**：失败与低分归并为 P0/P1/P2，每条带复现步骤。
3. **修**：按级别修，每项补回归测试或新证据。
4. **验**：重跑全量 + 受影响矩阵项 + 必要重启；测试数不得减少。
5. **记**：更新评分、证据、`STATUS`、`RESUME`；有净改进才进下一轮。

收敛：连续两轮无净改进停该方向；最多 6 轮；回归 30 分钟修不好就 `git revert` 该批。

重启协议（涉及启动、主题、配置、打包时必做）：

```powershell
Get-Process protolink*,python* -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*ProtoLink*' } | Stop-Process -Force
Start-Sleep -Seconds 2
Start-Process -FilePath '.\.venv\Scripts\protolink.exe'
Start-Sleep -Seconds 4
```

冷启动检查：主窗口出现、默认串口页、暗色正确、无异常框、抽 5 页可切、日志无 traceback；失败回滚到上一绿色 tag。

续跑：每步/每轮更新 `docs/seal/RESUME.md`（阶段、最后 commit、绿色 tag、测试基线、下一步）；上下文将尽先写完再停，新会话读它继续。

技术债：列前 10 项（文件、行数、耦合、重复、异常吞噬、线程安全、资源泄漏），给"改/不改"结论与影响面；不能本轮解决的写进 `BLUEPRINT.md`，不假装已解决。

## 5. 演示与生产可用

- `docs/DEMO-SCRIPT.md`：8–10 分钟、无硬件可跑，覆盖串口 v9、一个 B 页、一个 C 页、报文分析、自动化/脚本、证据导出；每步写预期画面与失败兜底。
- 实跑一遍并截图到 `audit/demo/`，manifest 标 commit 与时间；中途重启一次，证明配置与状态可恢复。
- 生产检查：启动/退出、异常恢复、配置持久化、五态、日志与导出、打包入口、1280/1440 无横向溢出、连续 30 分钟压力不掉帧不泄漏。

## 6. 允许停下

1. 需要改 service 或协议语义，影响面超出 UI 层。
2. 测试失败无法定位，继续改会扩大风险。
3. 设计与生产宽度或业务口径冲突，需产品决策。

其余一律自主推进；"工作量大""等确认"不是理由。

## 7. 交付清单

`docs/seal/GOAL.md`、`SEAL-A-REPORT.md`、`cleanup-ledger.md`、`DECISIONS.md`、`RESUME.md`、`docs/STATUS.md`、`docs/BLUEPRINT.md`、`docs/seal/LEDGER.md`、`audit/CROSS-TEST-MATRIX.md`、`audit/forensic/manifest.json` + `EVIDENCE.md`、`audit/SCORECARD.md` + `scorecard.csv`、`audit/rsi/round-*.md` + `REGRESSIONS.md`、`audit/AUDIT-REPORT.md`、`docs/DEMO-SCRIPT.md` + `audit/demo/`、`docs/simulation-ledger.md`；`main` 有序提交 + 封板 tag + checkpoint tag，工作区干净、远端同步。
