# 阶段一 · 封板报告（SEAL-A）

> **历史封板报告（2026-11-30，tag `v9-sealed-a`）。**
> 其中 `design/a-ultimate*` 已在 2026-12-02 收口轮移出工作树；当前 canonical 设计是 `design/p8/set-a`。
> 当前真值：`docs/STATUS.md`、`docs/PROGRESS.md`。

> 生成时间：2026-11-30。封板 tag：`v9-sealed-a`。
> 真值入口：`docs/STATUS.md` / `docs/BLUEPRINT.md` / `docs/seal/LEDGER.md`。

## 1. 封板结论

阶段一（封板）**已完成**：

- 仓库干净：`git status` 无未跟踪噪声（旧世代截图由 `.gitignore` 覆盖，磁盘保留）。
- 全量测试 **464 passed, 0 failed, 0 skipped**；`compileall -q src` 通过。
- 三入口文档建立且一致；四处口径（进度数字 / 任务状态 / 产物路径 / 测试基线）自检通过。
- 打 tag `v9-sealed-a`。

## 2. 本轮提交清单

基线 `298269c`（本轮起始 HEAD）→ 封板：

| commit | 内容 |
|---|---|
| `7aceeca` | Seal step A: repo hygiene and goallog — 去重 v6、归档调试脚本、prompt 归 docs/prompts、旧截图 ignore、GOAL + cleanup-ledger |
| `52cdbc2` | Seal step B: single-source docs truth — 建立 STATUS/BLUEPRINT/LEDGER、同步 README/CHANGELOG/v9/P7、历史快照标注、DECISIONS |
| （tag） | `v9-sealed-a` |

本轮 diff：28 files changed, +494 / −2958（净删 2464 行，主要是删除重复 v6 HTML 与移动而非新增）。

> 起点领先 `origin/main` 的 7 个历史提交（`7cd1a51`…`298269c`）随封板一并推送。

## 3. 入库体积

| 指标 | 值 |
|---|---|
| `git count-objects -vH` | count 503 / size **20.85 MiB** / in-pack 1363 / size-pack 661.77 KiB |
| 本轮新增内容 | < 1 MB（仅文档；无新增大二进制） |
| 单文件最大 | v9 设计稿 `ProtoLink-v9-串口终极版.html` ≈ 360 KB；无 >50 MB 文件 |
| 是否满足门槛（新增 ≤40MB、单文件 <50MB） | **满足** |

## 4. 忽略清单（`.gitignore`，磁盘保留）

以下路径被排除出封板库，但磁盘文件不删：

```
design/a-ultimate/screenshots/
design/a-ultimate-v2/screenshots/
design/a-ultimate-v3/screenshots/
design/a-ultimate-v4/screenshots/
design/a-ultimate-v5/shot-*.png
design/a-ultimate-v5/shots-v5/
design/a-ultimate-v7/shots/*.png        # 保留 shots/manifest.json 入库
design/a-ultimate-v7/after-*/           # 保留各 gui-layout-audit.json 入库
design/a-ultimate-v7/baseline-before/screenshots/
design/ui-variants/preview/
```
（另有既有 `design/**/edge-*`、`design/**/*.zip`、`node_modules` 等缓存规则）

## 5. 逐 commit 的 revert 方法

全部按 `git revert` 逆序回滚（不 reset、不 clean）：

| 想撤销 | 命令 | 效果 |
|---|---|---|
| Step B 文档 | `git revert --no-edit 52cdbc2` | 恢复旧 README/CHANGELOG/v9/P7，删除 STATUS/BLUEPRINT/LEDGER/DECISIONS |
| Step A 卫生 | `git revert --no-edit 7aceeca` | 恢复 v6 HTML、还原脚本与 prompt 位置、还原 .gitignore |
| 撤销封板 tag | `git tag -d v9-sealed-a`（本地）/ `git push origin :refs/tags/v9-sealed-a`（远端） | 删除 tag |
| 整体回到封板前 | `git revert --no-edit 7aceeca 52cdbc2` 或 `git revert --no-edit 298269c..HEAD` | 按提交逆序抵消 |

> 单文件快速恢复：`git checkout 298269c -- <path>` 可取回任意被移动/删除的文件（如 v6 HTML、被归档脚本）。

## 6. 交付物核对

| 交付物 | 状态 |
|---|---|
| `docs/seal/GOAL.md` | ✅ |
| `docs/seal/cleanup-ledger.md` | ✅ |
| `docs/seal/DECISIONS.md` | ✅ |
| `docs/STATUS.md` | ✅ |
| `docs/BLUEPRINT.md` | ✅ |
| `docs/seal/LEDGER.md` | ✅ |
| `docs/seal/SEAL-A-REPORT.md`（本文件） | ✅ |
| `docs/seal/RESUME.md` | ✅ |
| tag `v9-sealed-a` | 见下节 |

## 7. 推送状态

见 `docs/seal/RESUME.md` 末节"推送记录"。网络失败只记录、不阻塞阶段二。
