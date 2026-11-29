# ProtoLink A v2 · 动效规范

> 统一口径：本文件替代旧 `design/a-ultimate/resources/motion.md` 与旧 token 中互相冲突的 120–220 / 160/220/320。  
> 动效只解释状态变化，不做装饰；所有数值以本文件为准。

## 1. 时长 token

| token | 值 | 用途 |
|---|---:|---|
| `instant` | 90 ms | 焦点、按键反馈、选中行 |
| `fast` | 120 ms | 页签切换、按钮 hover、单行高亮 |
| `base` | 160 ms | 页面切换、状态卡入场、浮层入场 |
| `slow` | 220 ms | Dock 展开/收起、帮助抽屉 |
| `theme` | 180 ms | 双主题背景/边框过渡 |
| `overlay` | 160 ms | 命令面板/弹窗 fade + scale |
| `toast` | 1900 ms | 轻提示停留（进入 120 / 退出 160） |

> 旧方案里的 `160 / 220 / 320` 不再作为三档通用时长；`320` 仅允许用于大面板（本方案不使用）。`120–220` 作为范围保留，但逐项按上表执行。

## 2. 缓动

- 入场：`cubic-bezier(.2,.8,.4,1)`，位移最多 2–3px。
- 标准：`cubic-bezier(.2,.7,.2,1)`。
- 退出：`ease-in`，不做回弹。

## 3. 允许的动效

1. **页面切换**：160 ms fade + 2px translate；只作用于 `#pageMount`，不重排侧栏/Dock。
2. **状态卡入场**：160 ms fade + 3px translate；空/等待/处理中/故障四种状态共用。
3. **浮层**：160 ms fade + `scale(.98→1)`；命令面板、帮助抽屉、临时交接。
4. **Dock 折叠**：220 ms 高度过渡；内容立即隐藏，不做逐行收缩。
5. **Toast**：120 ms 进入 / 160 ms 退出，停留 1.9 s。
6. **单行高亮**：120 ms 背景淡入；只给新到帧/选中帧，不循环。
7. **主题切换**：180 ms 背景/边框过渡；颜色立即切换，不闪白。

## 4. 禁止的动效

- 表格逐行循环动画、逐帧数字滚动。
- 假进度条、无限 glow、渐变呼吸。
- 全屏缩放、超过 4px 的位移。
- 用动画掩盖失败：故障必须立即出现静态 FaultCard，不得先播动画再报错。
- 长数据页面在暂停时继续做行入场动画；暂停时视图应完全静止。

## 5. 减少动态（reduced motion）

必须尊重系统 `prefers-reduced-motion` / Qt `QStyleHints`：

- 页面切换、状态卡、浮层：时长设为 0–1 ms。
- 保留静态状态图标、颜色之外的文字/边框差异。
- Toast 仍可显示，但无滑入滑出。
- 不播放 pulse；不能仅靠闪烁表达“实时”。

## 6. Qt 实现映射

| 场景 | 实现 | 约束 |
|---|---|---|
| 页面切换 | `QGraphicsOpacityEffect` + `QPropertyAnimation(opacity)` | 只动 page stack，不动 sidebar |
| 状态卡 | `QPropertyAnimation(pos)` 2–3px + opacity | 同一时刻仅一个状态卡 |
| 浮层 | `QGraphicsOpacityEffect` + `QPropertyAnimation(geometry)` | 结束后恢复真实 geometry |
| Dock | `QPropertyAnimation(maximumHeight)` | 220 ms；折叠后内容 `hide()` |
| 单行高亮 | delegate 内 `QVariantAnimation` | 120 ms；同一行不重复触发 |
| Toast | `QTimer` + opacity | 1900 ms 后退出；不抢焦点 |

## 7. 验收

- 在 60 Hz 与 125% DPI 下无可感知卡顿；单次动画不触发整表重排。
- 暂停长数据时，无任何自动滚动或行入场。
- 关闭动效后，所有状态仍能被文字、图标、边框区分。
- 动效期间焦点不丢失；Esc 可关闭所有浮层。
