# 续跑入口 · Resume

> 新会话读本文件即可继续。最后更新：2026-11-30。

## 当前状态

| 项 | 值 |
|---|---|
| 阶段 | 阶段一（封板）收口 → 进入阶段二（取证审计） |
| 分支 | `main` |
| 最后 commit | `52cdbc2` Seal step B（封板后阶段二会继续叠加） |
| 绿色 tag | `v9-sealed-a`（封板点） |
| 测试基线 | **464 passed, 0 failed, 0 skipped** |
| 编译 | `compileall -q src` OK |
| 工作区 | 干净（旧世代截图由 `.gitignore` 覆盖） |

## 关键文件

- 目标/WBS：`docs/seal/GOAL.md`
- 状态真值：`docs/STATUS.md`
- 蓝图/门槛/技术债：`docs/BLUEPRINT.md`
- 模块台账/证据索引：`docs/seal/LEDGER.md`
- 清理台账：`docs/seal/cleanup-ledger.md`
- 决策记录：`docs/seal/DECISIONS.md`
- 封板报告：`docs/seal/SEAL-A-REPORT.md`

## 环境

- Python：`.\.venv\Scripts\python.exe`（3.13.18）
- 测试：`.\.venv\Scripts\python.exe -m pytest -q`
- 编译：`.\.venv\Scripts\python.exe -m compileall -q src`
- 生产入口：`.\.venv\Scripts\python.exe -m protolink.app` 或 `.\.venv\Scripts\protolink.exe`
- 主题：`PROTOLINK_THEME=dark|light`；减少动效 `PROTOLINK_REDUCED_MOTION=1`

## 下一步（阶段二）

1. 建 `audit/CROSS-TEST-MATRIX.md`（先建矩阵，别先修）。
2. 14 条链路真跑（无硬件用 loop://、fake transport、本地 broker、回环 TCP/UDP），模拟项记账。
3. 取证 `audit/forensic/manifest.json` + `EVIDENCE.md` + `scripts/audit_forensic.py`。
4. 八维评分 `audit/SCORECARD.md` + `scorecard.csv`。
5. RSI 每轮 `audit/rsi/round-N.md`；技术债实测回写 BLUEPRINT §5。
6. 演示 `docs/DEMO-SCRIPT.md` + `audit/demo/` 实跑截图 + 重启恢复。
7. `audit/AUDIT-REPORT.md` 收口 + checkpoint tag。

## 允许停下

1. 需要改 service/协议语义，超出 UI 层。
2. 测试失败无法定位。
3. 设计与生产宽度/业务口径冲突需产品决策。

## 推送记录

- 2026-11-30：`git push origin main` → `032de55..adce551 main -> main`（成功，网络已恢复）。
- 2026-11-30：`git push origin v9-sealed-a` → `[new tag] v9-sealed-a`（成功）。
- 同步后 `git status -sb` = `## main...origin/main`（无 ahead/behind）。
