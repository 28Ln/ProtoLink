# ProtoLink 素材许可政策

> 适用范围：`manifests/asset-manifest.json` 中登记的全部素材。
> 日期：2026-12-02
> 版本：`1.0`　维护责任：MainAgent（素材与许可）　最后更新：2026-12-02
> 原则：项目自有就写项目自有，第三方就写第三方；没有证据的，继续标 `UNSPECIFIED`，不拿默认值掩盖。

## 1. 项目许可声明

`pyproject.toml` 声明：

```toml
license = { text = "Proprietary" }
```

因此，仓库内生成的原型、截图、页面契约、样式、设计 token、Logo、页面数据、图标映射和运行时主题，按 **Proprietary（项目自有、专有）** 登记。

这表示：

- 这些素材由 ProtoLink 项目生成或维护，不是第三方开源素材。
- 未经项目所有者书面授权，不对外再分发。
- “Proprietary”是权利状态，不是对外授权许可；不把它写成 MIT、Apache 等开源许可。

## 2. 当前素材边界

| 类别 | 数量 | 来源 | 许可 |
|---|---:|---|---|
| 原型截图 | 145 | 本项目 Set A 原型渲染 | Proprietary |
| 页面契约 | 16 | 本项目设计/代码生成器 | Proprietary |
| 原型、规范、样式、token、页面数据、图标映射、Logo、主题 | 11 | 本项目仓库 | Proprietary |
| 第三方图片 / 字体文件 / 图标包 | 0 | 未引入 | 不适用 |

界面图标是 Unicode 字符，由系统字体渲染；仓库没有分发字体文件，也没有引入第三方图标包。若后续引入外部字体、图片或图标，必须在新素材入库前登记 `license`、`source`、`third_party=true` 和 `license_evidence`。

## 3. 检查规则

`scripts/governance_check.py` 按以下规则检查：

1. 每项素材必须有 `license`。
2. `license` 为空或 `UNSPECIFIED` 时，检查器给 WARN，不自动变绿。
3. 每项素材必须有 `license_basis` 和 `license_evidence`；证据文件必须存在。
4. `third_party=true` 的素材必须单独列出，不能混进项目自有素材。
5. 新增外部素材没有许可证据时，不得标记为 `VERIFIED`。

## 4. 变更记录

- 2026-12-02：建立政策；172 项仓库自有素材从 `UNSPECIFIED` 改为 `Proprietary`，依据 `pyproject.toml`；第三方素材仍为 0。
