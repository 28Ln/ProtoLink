# ProtoLink A · QA Matrix（验收矩阵）

> 版本：2026-11-28 · A 精密仪表终极设计包  
> 原则：截图好看不算通过；先证明“不丢功能”，再证明“看得懂”，最后证明“跑得久”。

## 0. 环境

- 目标环境：Windows 10/11，Python 3.11–3.14，PySide6-Essentials 6.8.x。
- 参考窗口：1440×900；最小窗口 1180×760；另测 1366×768、1480×920、1680×1050、125% DPI。
- 浏览器 QA 仅用于 HTML 原型；Qt 验收必须在真实 `QApplication` + `pytest` 下完成。
- 截图目录：`design/a-ultimate/screenshots/`。
- 原型地址：`design/a-ultimate/A-终极版.html`。
- 查询参数：`?state=normal|empty|waiting|processing|error&theme=dark|light&panel=cmdk|temp|help&pause=1`。

## 1. 视觉与状态截图矩阵

| # | 文件 | 主题 | 状态 | 视口 | 必须通过 |
|---|---|---|---|---|---|
| 01 | `dark-normal.png` | 暗 | 正常 | 1440×900 | 五状态栏正常高亮；Dock 216；右列上下文完整可读 |
| 02 | `dark-empty.png` | 暗 | 空 | 1440×900 | 不出现 MEM 84；无假数据；快速开始 3 入口；Dock 空文案 |
| 03 | `dark-waiting.png` | 暗 | 等待 | 1440×900 | 等待对象/已等/超时/取消；后台缓冲提示 |
| 04 | `dark-processing.png` | 暗 | 处理中 | 1440×900 | 进度/阶段/部分结果；取消边界；MEM 38% |
| 05 | `dark-error.png` | 暗 | 异常 | 1440×900 | fault code / owner / boundary / evidence / 上次成功 / 恢复动作 |
| 06 | `light-normal.png` | 亮 | 正常 | 1440×900 | 文字对比度；无低对比灰字；无阴影堆叠 |
| 07 | `light-empty.png` | 亮 | 空 | 1440×900 | 同上；空状态不伪造数据 |
| 08 | `light-waiting.png` | 亮 | 等待 | 1440×900 | 琥珀状态可读；不刺眼 |
| 09 | `light-processing.png` | 亮 | 处理中 | 1440×900 | 进度/阶段；蓝色只做局部 |
| 10 | `light-error.png` | 亮 | 异常 | 1440×900 | 红色只做局部；证据区可读 |
| 11 | `1280-normal.png` | 暗 | 正常 | 1280×800 | Dock 折叠 34；侧栏不消失；发送可见 |
| 12 | `1366-normal.png` | 暗 | 正常 | 1366×768 | Dock 折叠；顶栏不挤压；页签完整 |
| 13 | `1680-normal.png` | 暗 | 正常 | 1680×1050 | 右列不过宽；Dock 216；行距不松散 |
| 14 | `dpi125-normal.png` | 暗 | 正常 | 1180×760 @125% | 1px 线清晰；点击目标 ≥24px；文字不裁切 |
| 15 | `dark-cmdk.png` | 暗 | 命令面板 | 1440×900 | 焦点在输入；Esc/遮罩关闭；命令可搜索 |
| 16 | `dark-temp.png` | 暗 | 临时交接 | 1440×900 | 默认勾选原始帧/元信息，不勾凭据；24h 说明 |
| 17 | `dark-help.png` | 暗 | 帮助抽屉 | 1440×900 | 3 秒判断/长数据/快捷键/安全边界；可关闭 |
| 18 | `light-help.png` | 亮 | 帮助抽屉 | 1440×900 | 同上，亮色对比度 |
| 19 | `dark-pause.png` | 暗 | 长数据暂停 | 1440×900 | 冻结条 + `+N`；暂停采集不暂停；回到最新 |
| 20 | `A-设计系统-终极.html` | 双 | 规范页 | 1440 | token/状态/映射/验收/评分完整 |

## 2. 功能验收（Qt）

| ID | 检查 | 方法 | 通过标准 |
|---|---|---|---|
| Q1 | 现有测试不回归 | `python -m pytest -q` | 373 passed（或当前基线不下降） |
| Q2 | QSS 可加载 | `QApplication` + `build_stylesheet("dark"/"light")` | 无 QSS parse warning；切换不崩 |
| Q3 | objectName 保留 | 读 `main_window.py` / `theme.py` | `WindowSurface/TitleBar/Sidebar/Panel/Hero/PanelStack/MainContentTabs/MainContentSplitter/PacketInspectorDock` 均存在 |
| Q4 | 双主题切换 | `ThemeManager.toggle()` | 组件结构不变；仅颜色/边框值变化；设置持久化 |
| Q5 | 最小窗口 | `resize(1180,760)` | 无横向滚动；发送/断开/帮助入口可见 |
| Q6 | 125% DPI | Windows 显示设置 125% + 重启应用 | 文字不被裁；1px 线不虚；按钮可点 |
| Q7 | 五状态 | 手动/演示开关切换 | 状态胶囊、标题、主操作、右列上下文一致 |
| Q8 | 异常契约 | 注入 MODBUS_EX_02 | UI 显示 faultCode/owner/boundary/evidence/lastSuccess/recovery |
| Q9 | 空状态 | 无会话启动 | 不出现任何示例数据；有连接/模板入口 |
| Q10 | 等待可取消 | 连接不响应的端点 | 取消只结束本次等待；证据/请求保留 |
| Q11 | 处理可后台 | 解析大帧集 | UI 不阻塞；可继续发送/浏览；取消只丢派生索引 |
| Q12 | 长数据 | 184,320 帧注入 | 只渲染视口；过滤 ≤16ms；追加一帧 ≤4ms |
| Q13 | 暂停/跟随 | 暂停 30s 后回到最新 | 计数连续；不丢帧；视图增量合并 |
| Q14 | 加载更早 | 保留区加载 5,000 | 视图位置保持；不重建整表 |
| Q15 | 降采样 | 内存 >90% 模拟 | 显示 1:10；原始证据仍完整；UI 明确提示 |
| Q16 | 流式导出 | 500MB 会话导出 | 峰值内存 <150MB；进度/取消可用 |
| Q17 | 8h soak | 持续采集 8h | 内存波动 <15%；无 OOM；无未响应 |
| Q18 | 无障碍 | 键盘 Tab / 高对比度 | 状态不只靠颜色；焦点可见；Esc 可关浮层 |

## 3. Qt 截图验收命令（本机）

```powershell
# 1) 生成 QSS 资源
python design\a-ultimate\resources\theme_qt.py --out design\a-ultimate\resources

# 2) 跑现有测试
python -m pytest -q

# 3) 启动应用（按项目实际入口替换）
python -m protolink

# 4) 截图：用项目现有截图脚本，或 Win+Shift+S 手工留档
#    必须覆盖：亮/暗 × 五状态 × 1180/1440/1680
```

## 4. HTML 原型截图命令（本机 Chrome）

```powershell
# 单张（Windows PowerShell；中文路径必须保留原始字符）
& 'C:\Program Files\Google\Chrome\Application\chrome.exe' `
  --headless=new --disable-gpu --hide-scrollbars `
  --virtual-time-budget=2200 --window-size=1440,900 `
  --screenshot='C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate\screenshots\dark-normal.png' `
  'file:///C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate/A-终极版.html?state=normal&theme=dark'
```

> 注：Chrome 对 `file://` + 中文路径 + query 的大小写/编码敏感；批量截图建议用 CDP（`Emulation.setDeviceMetricsOverride`）确保精确视口。已有截图已用 CDP 生成。

## 5. 验收判定

- **P0 通过**：基线测试绿、objectName 清单归档、改动前截图归档。
- **P1 通过**：QSS 可加载、双主题可切、现有窗口不崩。
- **P2 通过**：1180/1440/1680 三档布局不破；无功能入口丢失。
- **P3 通过**：10 张状态截图 + 异常契约字段齐全。
- **P4 通过**：184k/暂停/加载更早/过滤/导出基准达标。
- **P5 通过**：125% DPI + 8h soak + 安装包回归。

## 6. 当前状态（不要虚报）

- 已完成：HTML 原型、设计系统页、token、QSS 生成器、三张 SVG 图、亮暗×五状态截图、1280/1366/1680/125% 截图、命令面板/临时交接/帮助抽屉/长数据暂停截图。
- 未完成：Qt 代码接入、真实 184k 基准、8h soak、125% DPI 实机验证、安装包回归。
- 阻塞：无外部阻塞；P4/P5 需要真实数据与机器时间。
