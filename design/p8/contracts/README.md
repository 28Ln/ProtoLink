# 页面合同目录分层（V2）

从 2026-12-04 起，合同分两类，不能混用：

| 目录 | 性质 | 作用 |
|---|---|---|
| `normative/` | 设计真值 | 从 `design/p8/set-a/index.html`、`SET-A-SPEC.md`、reference 手写；验收只看这里 |
| `dist/verify/contracts/implementation/` | 实现快照 | 由 `build_contracts.py` 从当前 `src/protolink` 生成；只描述代码现状，不通过验收 |

本目录根下现有的 16 份 `*.yaml` 是 V1 遗留快照，保留用于追溯，**不再由生成器覆盖，也不作为验收依据**。新页面合同默认写 `normative/<page>.yaml`。

## 命令

```powershell
# 从设计意图提取 reference / fixture
.\.venv\Scripts\python.exe design\p8\verify\extract_set_a_reference.py --page serial_studio --state normal --theme dark

# 校验规范合同
.\.venv\Scripts\python.exe design\p8\verify\check_contracts.py

# 生成实现快照（不用于验收）
.\.venv\Scripts\python.exe design\p8\contracts\build_contracts.py
```

## 底线

- 规范合同不得出现 `generated_at`、`source_commit` 这类生产代码溯源字段。
- 规范合同不得写裸 hex；颜色/字号/间距只引用 token 或角色名。
- 每个 region 必须有 `prototype_node`，并标明 `implemented` / `partial` / `product_gap`。
- 没有 reference 与 fixture 的状态，只能标 `todo`，不能宣称已对齐。
