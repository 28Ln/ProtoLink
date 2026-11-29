# v9 资源说明

- `tokens.json`：v9 唯一 token 源；包含双主题、布局、动效、长跑、串口组件尺寸。
- `protolink-v9-ui.css`：设计稿完整 CSS，用于视觉对照；**不要直接塞进 Qt**。
- `serial-v9.css`：串口组件 CSS delta；迁移到 QSS 时按对象名映射，不按 class 复制。
- `theme_dark.qss` / `theme_light.qss`：当前生产 QSS 基线（与 v7/v8 同 palette）。生产以 `src/protolink/ui/theme_qt.py` 为唯一生成源；v9 新组件选择器在 P1-01 中补。
- `icons.svg`：线性图标库；生产使用对应 SVG/绘制图标，不新增彩色图标。
- `zh-CN-terms.csv`：术语与保留策略；新增“长跑、虚拟窗口、降采样、最终字节”等 v9 词条。

不要手工改 QSS 后再反向改 token；先改 token/theme_qt，再生成 QSS。
