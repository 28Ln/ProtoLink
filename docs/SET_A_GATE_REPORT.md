# Set A 1:1 门禁报告

- 生成时间：2026-12-02T04:37:45.053814+00:00
- 按门禁总进度：**25%**（仅计已过门禁阶段）
- 布局门：1440x900=clean / 1280x800=clean / 1180x760=clean / 1920x1080=clean
- 令牌门：通过，检查 24 项
- 像素门：0/16 页通过，mean SSIM 0.21158，MAE 11.933
- 状态端点：96/96，loading/error 业务可达 0/16
- 全量测试：542 passed, 1 skipped in 185.73s (0:03:05)

| 阶段 | 权重 | 状态 | 证据 |
|---|---:|---|---|
| W0 | 5% | passed | 4 viewport layout gates now fail on errors and pass only when clean |
| W1 | 10% | passed | tokens checked=24 mismatches=0 |
| W2 | 15% | partial | component gallery=2 images; 17-component state matrix not implemented |
| W3 | 10% | passed | sidebar 176/182/200/220; rail 238/278/300/360; nav scroll 0 in all four |
| W4 | 15% | failed | dashboard pixel pass 0/6; SSIM 0.16749 < 0.90 |
| W5 | 30% | not_started | 15 non-dashboard pages not rebuilt; pixel gate 0/16 pages |
| W6 | 10% | partial | state endpoints 96/96, but loading/error business reachability is still 0/16 |
| W7 | 3% | partial | layout/token/pixel evidence generated; overlay and state-matrix evidence incomplete |
| W8 | 2% | blocked | final 1:1 acceptance cannot pass while W4/W5/W6 are open |

## 结论

**W8 被阻塞，不能宣称完成。** 当前可交付的是 W0/W1/W3 门禁、W2 组件画廊和 W4 首屏结构；W4 像素门未过，W5 的其余 15 页尚未逐页重建，W6 的 loading/error 业务可达性仍未补齐。
在这种状态下把 0/16 写成 16/16，或用结构门冒充像素门，都是造假。
