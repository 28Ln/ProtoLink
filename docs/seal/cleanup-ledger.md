# 仓库清理台账 · Cleanup Ledger

> **历史清理台账（2026-11-30）。**
> 本轮（2026-12-02）的收口、归档与唯一性规则见 `docs/CLEANUP-LEDGER.md`；文中 `design/a-ultimate*` 已整体移到 `dist/archive/pre-hygiene-2026-12-02/`。

> 所有仓库内清理动作逐条记账：路径 / SHA256 / 理由 / 处置 / 可逆性。
> 仓库外文件不动。`design/archive/` 用于保留可追溯的归档副本；`删除` 仅用于"与保留路径逐字节相同"的重复副本或纯生成缓存。

## 0. 体检结论（2026-11-30）

| 指标 | 值 |
|---|---|
| 分支 | `main`（领先 `origin/main` 7 提交） |
| 已跟踪改动 | 0 |
| 未跟踪条目 | 430（429 张旧世代 PNG + `docs/seal/GOAL.md`），展开 62.2 MB |
| `git count-objects -vH` | count 468 / size 20.80 MiB / in-pack 1363 / size-pack 661.77 KiB |
| 工作区总体积（排除 .git/.venv） | ~181 MB，其中 `design/` 171 MB |
| 已跟踪 design 文件 | 286 个 |
| >20MB 单文件 | 无 |
| >50MB 单文件 | 无 |

### 各 design 目录体积

| 目录 | 体积 |
|---|---|
| a-ultimate-v5 | 70M（含 ignored `edge-*` 浏览器缓存） |
| a-ultimate-v7 | 28M |
| a-ultimate-v2 | 25M |
| a-ultimate | 19M |
| a-ultimate-v9 | 18M |
| ui-variants | 7.4M |
| a-ultimate-v4 | 2.7M |
| a-ultimate-v3 | 2.4M |
| a-ultimate-v8 | 2.0M |
| a-ultimate-v6 | 476K |

### 哈希去重扫描（已跟踪文件 >50KB）

唯一重复对：

- `design/a-ultimate-v5/A-数据工作面-v5.html` = `design/a-ultimate-v6/A-功能工作面-v6.html`
- SHA256 `fae0689a04d3e6d3c4ed3cade6818bd3db1375c2f94c55b52fe750f7d0885870`，各 298530 B，逐字节相同。

其余已跟踪文件无重复。

## 1. 去重

| 路径 | SHA256 | 理由 | 处置 | 可逆性 |
|---|---|---|---|---|
| `design/a-ultimate-v6/A-功能工作面-v6.html` | `fae0689a04d3e6d3c4ed3cade6818bd3db1375c2f94c55b52fe750f7d0885870` | 与 `design/a-ultimate-v5/A-数据工作面-v5.html` 逐字节相同（v6 直接复制 v5 文件），只保留 v5 一份 | `git rm`（保留 v5 副本即可完整恢复） | 从 v5 路径重命名/复制即可恢复；亦可用 `git revert` 恢复本删除 |

> v5 副本保留：`design/a-ultimate-v5/A-数据工作面-v5.html`（同 SHA256）。

## 2. 调试脚本归档（移到 `design/archive/`，不删除）

| 原路径 | SHA256 | 理由 | 归档目标 |
|---|---|---|---|
| `design/a-ultimate-v2/tools/cdp_probe.js` | `df6baf79cf323d15bc5ffb6939258581f9c77bb1807190ee52bbe076932b8144` | 一次性 CDP 探针，非交付工具 | `design/archive/a-ultimate-v2/tools/cdp_probe.js` |
| `design/a-ultimate-v2/tools/cdp_probe2.js` | `f9df452e548ac5e2e60c9607b8b693cfa41fdd702d2c2296f6164d6c38b09419` | 同上 | `design/archive/a-ultimate-v2/tools/cdp_probe2.js` |
| `design/a-ultimate-v2/tools/cdp_errors.js` | `a5d2f3e39c34e026410bd13130a7ed03061375d247d6f2c3c2d9b10c36497793` | 一次性错误抓取 | `design/archive/a-ultimate-v2/tools/cdp_errors.js` |
| `design/a-ultimate-v2/tools/fix_theme_cli.py` | `96cab45714ed8e2d793916ab737f91582bbf34702f388b2da82bfc236fac24c1` | 一次性修补脚本 | `design/archive/a-ultimate-v2/tools/fix_theme_cli.py` |
| `design/a-ultimate-v2/tools/fix_workflow_paths.py` | `a43561aab10c69c814ede2414037ffc5f18d909c283ee32f0a6465e69c941d10` | 一次性路径修补 | `design/archive/a-ultimate-v2/tools/fix_workflow_paths.py` |
| `design/a-ultimate-v2/tools/patch_theme.py` | `946d8945475a2e0372c584f8a83115fddf8301b336e0b03bc5c879c3d20cdf78` | 一次性主题补丁 | `design/archive/a-ultimate-v2/tools/patch_theme.py` |
| `design/a-ultimate-v7/shot-serial-test.js` | `b92af69da10b5523ad796bd71070684a2f1122332fb686b64f864de6dbdc240f` | 一次性截图试验 | `design/archive/a-ultimate-v7/shot-serial-test.js` |
| `design/a-ultimate-v7/shot-v7-test.js` | `0d0db8e31b2e3cb92cca36f1cac14f04a4534e764abb1886e12c5d9e5fa72959` | 一次性截图试验 | `design/archive/a-ultimate-v7/shot-v7-test.js` |
| `design/a-ultimate-v7/topbar-test.js` | `8e9241649fd2cacc65d070d8939326054b2c02a397a79a510d5eb03bcdefba71` | 一次性顶栏试验 | `design/archive/a-ultimate-v7/topbar-test.js` |

> 归档 = 移动，内容不变，历史与 SHA256 可校验。交付与构建不依赖这些脚本。

## 3. 根目录 prompt 归置到 `docs/prompts/`

| 原路径 | SHA256 | 理由 | 新路径 |
|---|---|---|---|
| `AUDIT_PROMPT.md` | `14173a308eaef19b98dbeff8bf18126a002954637d7379e14a03f099699b416e` | 非产品文件，根目录只留产品文件 | `docs/prompts/AUDIT_PROMPT.md` |
| `SEAL-AND-HARDEN-PROMPT.md` | `23cf11871a5a7320354f086d24a6d586025609f99e7c0d17066b77c956e16aab` | 同上 | `docs/prompts/SEAL-AND-HARDEN-PROMPT.md` |
| `SYS_PROMPT.md` | `ef93b3ca7ff2bd6616ed51ad9a72e70f34389b2646f164da34248ef2c1e61fe5` | agent 提示词，非产品文件 | `docs/prompts/SYS_PROMPT.md` |

## 4. 旧截图与缓存不入库（保留磁盘，`.gitignore`）

以下路径加入 `.gitignore`，使 `git status` 干净，但**磁盘文件保留**（不删、不移动）：

- `design/a-ultimate/screenshots/`
- `design/a-ultimate-v2/screenshots/`
- `design/a-ultimate-v3/screenshots/`
- `design/a-ultimate-v4/screenshots/`
- `design/a-ultimate-v5/shot-*.png`
- `design/a-ultimate-v5/shots-v5/`
- `design/a-ultimate-v7/shots/*.png`（保留 `shots/manifest.json` 入库）
- `design/a-ultimate-v7/after-*/`（保留各 `gui-layout-audit.json` 入库）
- `design/a-ultimate-v7/baseline-before/screenshots/`
- `design/ui-variants/preview/`

> 说明：v9 的生产/设计截图（`a-ultimate-v9/p7-production-shots`、`p7-baseline`、`p7-pages/shots`、`production-shots`、`shots`、`baseline`）已经是封板证据，**保持入库**，不 ignore。

## 5. 未处置（记录但不改）

| 项 | 理由 |
|---|---|
| `design/**/edge-*`、`design/**/*.zip`、`node_modules` | 已在 `.gitignore`，属浏览器缓存/打包中间产物，磁盘保留 |
| `docs/progress/pages/*.png`（16 个已跟踪） | 属进度文档配套图，小体量，保留 |
| `design/a-ultimate-v9/**` 全部已跟踪截图 | 封板证据，保留入库 |

## 6. 目标校验

- 仓库新增（本轮 commit 新增内容）≤ 40 MB。
- 单文件 < 50 MB（无 >20MB 文件）。
- 清理后 `git status` 仅显示本轮有意的新增/修改。
