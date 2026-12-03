# WARN Waiver

- 项目：ProtoLink（`PRJ-PROTOLINK-001`）
- 日期：2026-12-03
- WARN 项：`root_clutter` → `dist/`
- 原因：`dist/` 是本机测试、门禁、截图与历史归档产物（当前约 765 MB），已在 `.gitignore` 内，不进版本库；不是本轮新增杂物。
- 不删理由：删掉会让 `docs/STATUS.md` 里引用的门禁证据、逐页截图、像素比对结果全部失效；`dist/` 瘦身单列为下一步，不在 V2.0-Core 范围。
- 接受人：owner（待确认）
- 复查时间：V2.0-Full 收口 / `dist/` 瘦身批次
- 备注：除本文件登记的 `dist/` 外，其他 WARN 已清零（`docs/STATUS.md` 为合法“指针+明细”，v2.0.1 已豁免）。
