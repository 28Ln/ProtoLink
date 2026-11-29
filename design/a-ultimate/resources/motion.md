# 动效规范 · Qt 落地版

> 原则：动画只解释状态变化，不装饰数据。  
> 所有时长 120–220ms；一次只动一个层级；不对每一行数据做动画。  
> 系统开启「减少动画」时，全部降为 0ms 或仅保留 1px 位移。

## 1. 运动 token

| Token | 时长 | 曲线 | 用途 |
|---|---|---|---|
| `motion.instant` | 0ms | — | 减少动画模式 |
| `motion.fast` | 120ms | `OutCubic` | hover、按钮、选中 |
| `motion.base` | 160ms | `OutCubic` | 五状态淡入、Toast 进出 |
| `motion.slow` | 220ms | `OutCubic` | Dock 折叠、帮助抽屉 |
| `motion.toastHold` | 1900ms | — | Toast 停留，不含进出 |
| `motion.theme` | 180ms | `InOutQuad` | 主题切换的遮罩淡出，不逐控件动画 |

## 2. Qt 实现配方

### 2.1 状态切换：3px 淡入

```python
effect = QGraphicsOpacityEffect(widget)
widget.setGraphicsEffect(effect)

anim = QPropertyAnimation(effect, b"opacity", widget)
anim.setDuration(160)
anim.setStartValue(0.0)
anim.setEndValue(1.0)
anim.setEasingCurve(QEasingCurve.OutCubic)

pos = QPropertyAnimation(widget, b"pos", widget)
pos.setDuration(160)
pos.setStartValue(widget.pos() + QPoint(0, 3))
pos.setEndValue(widget.pos())
pos.setEasingCurve(QEasingCurve.OutCubic)

group = QParallelAnimationGroup(widget)
group.addAnimation(anim)
group.addAnimation(pos)
group.finished.connect(lambda: widget.setGraphicsEffect(None))
group.start(QAbstractAnimation.DeleteWhenStopped)
```

注意：`QGraphicsOpacityEffect` 只用于状态卡、Toast、浮层内容；不要挂到 `QTableView` 或整页，避免重绘和文字发虚。

### 2.2 Dock 折叠：216 → 34

```python
anim = QPropertyAnimation(dock, b"maximumHeight", dock)
anim.setDuration(220)
anim.setStartValue(dock.maximumHeight())
anim.setEndValue(34 if collapsing else 216)
anim.setEasingCurve(QEasingCurve.OutCubic)
anim.start(QAbstractAnimation.DeleteWhenStopped)
```

约束：

- 折叠只隐藏表格和过滤条，保留标题、暂停状态、`+N`、回到最新。
- 动画期间禁用表格滚动条重算；`finished` 后再 `adjustSize()`。
- 宽 ≤1360 或高 ≤780 自动折叠；用户手动展开后，本次会话不再自动折叠。

### 2.3 Toast：1.9s，不抢焦点

```python
toast.setAttribute(Qt.WA_TransparentForMouseEvents, True)
toast.setFocusPolicy(Qt.NoFocus)
toast.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint)
toast.show()

anim = QPropertyAnimation(toast, b"windowOpacity", toast)
anim.setDuration(160)
anim.setStartValue(0.0)
anim.setEndValue(1.0)
anim.start(QAbstractAnimation.DeleteWhenStopped)

QTimer.singleShot(1900, toast.close)
```

- 同一时刻最多一条 Toast；新的覆盖旧的，不堆叠。
- 错误 Toast 不替代异常卡；异常卡保留证据与恢复动作。
- 不用 Toast 汇报「已保存/已复制」以外的关键状态。

### 2.4 行高亮：一次一行，不循环

```python
model.highlight_row(row_index)       # 只设一个 QTimer，450ms 后清角色
view.viewport().update()
```

- 新帧到达时只高亮最新一行；大量追加时合并为一次高亮。
- 暂停视图时不亮；恢复跟随时高亮「回到最新」这一帧，而不是每一帧。

### 2.5 主题切换：180ms 遮罩，不逐控件

```python
# 正确：切换 QSS 一次，再用一个顶层淡出遮罩掩盖突变
overlay = QWidget(window)
overlay.setStyleSheet("background: rgba(9,12,15,.18);")
overlay.show()
theme.apply("light" if current == "dark" else "dark")
anim = QPropertyAnimation(overlay, b"windowOpacity", overlay)
anim.setDuration(180)
anim.setStartValue(1.0)
anim.setEndValue(0.0)
anim.finished.connect(overlay.deleteLater)
anim.start(QAbstractAnimation.DeleteWhenStopped)
```

不要对 `QWidget` 树批量加 `transition`；Qt QSS 不支持 CSS transition，逐控件动画会造成整窗重绘。

### 2.6 减少动画

```python
def reduced_motion(app: QApplication) -> bool:
    if os.environ.get("PROTOLINK_REDUCED_MOTION") == "1":
        return True
    return not app.isEffectEnabled(Qt.UI_AnimateTooltip)
```

开启后：

- 状态切换只保留 1px 位移或直接切换；
- Dock 直接 34/216，不动画；
- Toast 直接显示/关闭；
- 任何循环动画（等待条、脉冲）停止。

## 3. 禁止清单

- 不对 `QTableView` 的每一行做透明度/位移动画。
- 不用动画掩盖加载；等待必须有可取消动作。
- 不用弹跳、旋转、缩放超过 1.02。
- 不用超过 220ms 的过渡。
- 不在故障状态播放「庆祝式」动画。
- 不让动画阻塞主线程；所有动画只做属性插值。
