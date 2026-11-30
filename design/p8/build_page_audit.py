"""Build the per-page detail audit page for the current ProtoLink GUI.

Reads only existing screenshots; writes design/p8/PAGE-DETAIL-AUDIT.html.
No third-party dependencies.
"""

from __future__ import annotations

import html
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "design" / "p8" / "PAGE-DETAIL-AUDIT.html"
V9 = ROOT / "design" / "a-ultimate-v9"


def rel(p: Path) -> str:
    return os.path.relpath(p, OUT.parent).replace("\\", "/")

PAGES = [
    ("dashboard", "工作台总览", "a"),
    ("serial_studio", "串口工作台", "serial"),
    ("tcp_client", "TCP 客户端", "b"),
    ("tcp_server", "TCP 服务端", "b"),
    ("udp_lab", "UDP 工作台", "b"),
    ("mqtt_client", "MQTT 客户端", "b"),
    ("mqtt_server", "MQTT 服务端", "b"),
    ("modbus_rtu_lab", "Modbus RTU 调试台", "c"),
    ("modbus_tcp_lab", "Modbus TCP 调试台", "c"),
    ("register_monitor", "寄存器监视", "c"),
    ("automation_rules", "自动化规则", "d"),
    ("script_console", "脚本控制台", "d"),
    ("packet_inspector", "报文分析台", "d"),
    ("data_tools", "数据工具", "d"),
    ("network_tools", "网络诊断", "d"),
]

FAMILY_NAME = {"a": "A 总览", "b": "B 传输", "c": "C 协议", "d": "D 工具", "serial": "串口 v9"}


def prod_shots(key: str, family: str) -> list[tuple[str, str]]:
    if family == "serial":
        base = V9 / "production-shots"
        names = [
            ("1440 暗", base / "serial-main-dark-1440x900.png"),
            ("1440 亮", base / "serial-main-light-1440x900.png"),
            ("1280 暗", base / "serial-main-dark-1280x800.png"),
            ("1280 亮", base / "serial-main-light-1280x800.png"),
        ]
    else:
        base = V9 / "p7-production-shots" / "shots"
        names = [
            ("1440 暗", base / f"{key}-dark-1440x900.png"),
            ("1440 亮", base / f"{key}-light-1440x900.png"),
            ("1280 暗", base / f"{key}-dark-1280x800.png"),
        ]
    return [(label, rel(p)) for label, p in names if p.exists()]


def master_shot(family: str) -> tuple[str, str] | None:
    if family == "serial":
        p = V9 / "shots" / "serial-v9-dark-1440x900.png"
    elif family in {"a", "b", "c", "d"}:
        p = V9 / "p7-pages" / "shots" / f"master-{family}-dark-1440x900.png"
    else:
        return None
    if not p.exists():
        return None
    return ("母版", rel(p))


def coverage(family: str) -> list[tuple[str, str]]:
    if family == "serial":
        return [
            ("本页专属稿", "yes"),
            ("空态稿", "part"),
            ("有数据态", "yes"),
            ("异常/故障态", "part"),
            ("弹框/抽屉", "yes"),
            ("行展开/详情", "yes"),
            ("1280 暗", "yes"),
            ("1280 亮", "yes"),
            ("1920 宽屏", "no"),
        ]
    return [
        ("本页专属稿", "part" if family in "abcd" else "no"),
        ("空态稿", "no"),
        ("有数据态", "part"),
        ("异常/故障态", "part"),
        ("弹框/抽屉", "no"),
        ("行展开/详情", "yes"),
        ("1280 暗", "yes"),
        ("1280 亮", "no"),
        ("1920 宽屏", "no"),
    ]


def gaps(family: str) -> list[str]:
    if family == "serial":
        return [
            "空态、等待、故障三张验收图当时因留白过大被删，现在只有组件级证据，没有整窗稿。",
            "弹框只有会话配置、序列、文件三类；设置、帮助、命令面板、临时投递没有整窗设计。",
            "1280 亮色有生产截图，但没有对应的设计稿，改版时无法逐项比对。",
            "1920 宽屏未验证，右栏与表格的伸展规则没定义。",
        ]
    return [
        f"没有本页专属原型，只有 {FAMILY_NAME.get(family, family)} 的通用母版，内容是样例不是本页业务。",
        "空态、加载、等待、错误、故障五态没有本页设计稿，只有共享原语。",
        "弹框与抽屉一格都没画：连接配置、会话详情、导入导出、确认框都缺。",
        "1280 亮色缺失，只有 1280 暗；宽屏 1920 未验证。",
        "行内展开未设计，详情只在右栏；长文本、超长字段的折行与截断规则未定义。",
    ]


STATE_LABEL = {"yes": "有", "part": "部分", "no": "缺"}


def render_card(key: str, name: str, family: str) -> str:
    shots = prod_shots(key, family)
    master = master_shot(family)
    chips = "".join(
        f'<span class="chip {state}"><i>{STATE_LABEL[state]}</i>{html.escape(label)}</span>'
        for label, state in coverage(family)
    )
    gap_items = "".join(f"<li>{html.escape(g)}</li>" for g in gaps(family))
    shot_html = "".join(
        f'<figure><img loading="lazy" src="{html.escape(src)}" alt="{html.escape(name)} {label}"><figcaption>{label}</figcaption></figure>'
        for label, src in shots
    )
    if master:
        shot_html += (
            f'<figure class="master"><img loading="lazy" src="{html.escape(master[1])}" '
            f'alt="{html.escape(name)} 母版"><figcaption>{master[0]}</figcaption></figure>'
        )
    return f"""
    <section class="page" id="{key}">
      <header>
        <div>
          <h2>{html.escape(name)}</h2>
          <p class="meta"><code>{key}</code> · {FAMILY_NAME.get(family, family)}</p>
        </div>
        <a class="jump" href="#top">回到顶部</a>
      </header>
      <div class="shots">{shot_html}</div>
      <div class="chips">{chips}</div>
      <div class="gaps"><strong>缺口</strong><ul>{gap_items}</ul></div>
    </section>
    """


def main() -> None:
    cards = "".join(render_card(k, n, f) for k, n, f in PAGES)
    rows = "".join(
        f"<tr><td><a href=\"#{k}\">{html.escape(n)}</a></td><td>{FAMILY_NAME.get(f, f)}</td>"
        f"<td>{sum(1 for _, s in coverage(f) if s == 'yes')}/9</td>"
        f"<td>{'专属' if f == 'serial' else '仅母版'}</td></tr>"
        for k, n, f in PAGES
    )
    doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ProtoLink · 页面细节审计</title>
<style>
:root{{--bg:#0d1217;--panel:#141b22;--line:#23303c;--text:#dfe6ee;--muted:#8b9aab;--gold:#e0a33e;--ok:#3ecf8e;--part:#e0a33e;--no:#e05c5c}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.6 "Segoe UI","Microsoft YaHei",sans-serif}}
#top,header.page{{scroll-margin-top:12px}}
.wrap{{max-width:1500px;margin:0 auto;padding:28px 24px 80px}}
h1{{font-size:26px;margin:0 0 6px}}
.sub{{color:var(--muted);margin:0 0 22px}}
.summary{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0 26px}}
.summary div{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px}}
.summary b{{display:block;font-size:22px;color:var(--gold)}}
.summary span{{color:var(--muted);font-size:12px}}
table{{width:100%;border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
th,td{{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left;font-size:13px}}
th{{color:var(--muted);font-weight:600;background:#101820}}
td a{{color:var(--text);text-decoration:none}} td a:hover{{color:var(--gold)}}
.page{{margin:30px 0;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}}
.page header{{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;margin-bottom:12px}}
.page h2{{margin:0;font-size:19px}}
.meta{{margin:2px 0 0;color:var(--muted);font-size:12px}}
.jump{{color:var(--muted);font-size:12px;text-decoration:none}}
.shots{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}}
figure{{margin:0;background:#0b1015;border:1px solid var(--line);border-radius:8px;overflow:hidden}}
figure img{{display:block;width:100%;height:auto}}
figcaption{{padding:6px 8px;color:var(--muted);font-size:11px;border-top:1px solid var(--line)}}
figure.master{{outline:1px solid #3a4a5c}}
.chips{{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 8px}}
.chip{{font-size:11px;border:1px solid var(--line);border-radius:20px;padding:3px 9px;color:var(--muted)}}
.chip i{{font-style:normal;font-weight:700;margin-right:4px}}
.chip.yes{{border-color:#1f5a41;color:#bfe8d6}} .chip.yes i{{color:var(--ok)}}
.chip.part{{border-color:#5a4520;color:#f0d6a8}} .chip.part i{{color:var(--part)}}
.chip.no{{border-color:#5a2626;color:#f0baba}} .chip.no i{{color:var(--no)}}
.gaps{{border-top:1px dashed var(--line);padding-top:10px}}
.gaps strong{{color:var(--gold);font-size:12px}}
.gaps ul{{margin:6px 0 0;padding-left:18px;color:#c2ccd8;font-size:12.5px}}
.note{{background:#101820;border:1px solid var(--line);border-left:3px solid var(--gold);padding:12px 14px;border-radius:6px;color:#c2ccd8;font-size:13px;margin:16px 0}}
code{{background:#0b1015;border:1px solid var(--line);border-radius:4px;padding:1px 5px;font-size:12px}}
</style></head>
<body><div class="wrap" id="top">
<h1>ProtoLink · 页面细节审计</h1>
<p class="sub">基准：当前 main（{html.escape(__import__("subprocess").check_output(["git","rev-parse","--short","HEAD"],cwd=ROOT,text=True).strip())}）。这是审计页，不是新原型；用来定位每页还缺什么。</p>

<div class="summary">
  <div><b>15/15</b><span>生产页面可打开</span></div>
  <div><b>1/15</b><span>有本页专属设计稿（串口）</span></div>
  <div><b>4</b><span>通用页面母版（A/B/C/D）</span></div>
  <div><b>0/15</b><span>有完整五态整窗稿</span></div>
</div>

<div class="note">
分辨率策略：默认 1480×920，最小 1180×760，验收 1440×900 与 1280×800；竖屏不适用（桌面横屏，最小宽度 1180）。1920 宽屏未验证。
溢出：生产 14 页在 1440/1280 程序化扫描水平滚动量为 0；但原型侧未验证，表格内允许横滚、整页不允许。
</div>

<table>
<thead><tr><th>页面</th><th>页面族</th><th>细节项（9 项）</th><th>原型深度</th></tr></thead>
<tbody>{rows}</tbody>
</table>

{cards}

</div></body></html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(doc, encoding="utf-8")
    print(f"wrote {OUT} ({len(doc)} chars)")


if __name__ == "__main__":
    main()
