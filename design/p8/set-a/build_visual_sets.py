"""Build Set B/C/D visual explorations from the Set A prototype.

Each output is a standalone 16-page prototype with a different visual skin,
so the three directions can be reviewed without a build step.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "index.html"

SKINS = {
    "set-b.html": (
        "ProtoLink · Set B 工业仪表",
        """
body{--bg:#e8e3d7;--panel:#f7f3e9;--panel2:#efe9dc;--line:#bdb4a1;--text:#171b1f;
  --muted:#5d625d;--dim:#8b8f88;--gold:#c2571b;--gold2:#9d3f0d;--green:#2f6b4a;
  --red:#a83232;--blue:#2b5f8a;--radius:2px;
  background-image:linear-gradient(rgba(120,110,90,.08) 1px,transparent 1px),
  linear-gradient(90deg,rgba(120,110,90,.08) 1px,transparent 1px);background-size:24px 24px}
.nav{background:#1c2023;border-right-color:#343b3d;--text:#ece7db;--muted:#a7ada6;
  --dim:#78817b;--line:#343b3d;--panel2:#1c2023}
.nav .brand .mark{border-radius:0}
.brand b{letter-spacing:2px}
.card{border-radius:0;box-shadow:2px 2px 0 rgba(30,30,25,.08)}
.pagehead h1{font-family:"Bahnschrift","DIN Alternate","Segoe UI";text-transform:uppercase;letter-spacing:1.5px}
.eyebrow{letter-spacing:2px}
.btn{border-radius:0;text-transform:uppercase;letter-spacing:.6px;font-size:10.5px}
.metric{border-radius:0;border-left:3px solid var(--gold)}
.seg,.seg button{border-radius:0}
.tab{border-bottom-width:3px}
table th{text-transform:uppercase;letter-spacing:.6px}
.nav-item.active{color:#f0a35e}
""",
    ),
    "set-c.html": (
        "ProtoLink · Set C 工程手册",
        """
body{--bg:#f4f1e8;--panel:#fbf8f0;--panel2:#f0ebdf;--line:#cfc6b2;--text:#1b2a3a;
  --muted:#5f6b76;--dim:#8a938f;--gold:#9c3b2a;--gold2:#7d2c1e;--green:#2d6a4f;
  --blue:#1f4e79;--radius:1px;font-family:"Segoe UI","Microsoft YaHei",sans-serif}
.pagehead{border-bottom:3px double var(--line)}
.pagehead h1,.brand b,.card-h b,.metric .v{font-family:Georgia,"Songti SC","SimSun",serif}
.pagehead h1{font-weight:600;letter-spacing:.5px}
.card{box-shadow:none}
.card-h{background:rgba(207,198,178,.14)}
.btn{border-radius:0}
.btn.primary{background:#9c3b2a;border-color:#9c3b2a;color:#fff8ef}
.metric{border-radius:0;border-top:2px solid var(--line)}
.tab{border-bottom-width:3px}
table th{border-bottom:2px solid var(--line)}
.nav{background:#f0ebdf}
.nav-item.active{background:rgba(156,59,42,.10);border-left-color:#9c3b2a;color:#7d2c1e}
""",
    ),
    "set-d.html": (
        "ProtoLink · Set D 指挥中心",
        """
body{--bg:#050a10;--panel:#0a121c;--panel2:#071019;--line:#163247;--text:#d7f4f2;
  --muted:#7fa3ad;--dim:#4f6f7c;--gold:#f0b35a;--gold2:#ffd28a;--green:#39e0b0;
  --blue:#43c7ff;--red:#ff6b6b;--radius:4px;
  background-image:radial-gradient(circle at 20% 0%,rgba(67,199,255,.08),transparent 45%),
  linear-gradient(rgba(67,199,255,.035) 1px,transparent 1px),
  linear-gradient(90deg,rgba(67,199,255,.035) 1px,transparent 1px);background-size:auto,32px 32px,32px 32px}
.topbar,.nav{background:#060d14}
.card{box-shadow:inset 0 0 0 1px rgba(67,199,255,.06),0 0 24px rgba(0,0,0,.35)}
.pagehead h1{font-family:"Bahnschrift","Segoe UI";letter-spacing:2px;text-transform:uppercase;color:#eafffb}
.chip.ok{box-shadow:0 0 10px rgba(57,224,176,.25)}
.btn.primary{background:linear-gradient(180deg,#5fe3c0,#2bbd97);color:#04120f;border-color:#39e0b0}
.nav-item.active{background:rgba(67,199,255,.12);border-left-color:#43c7ff;color:#8fe6ff}
.metric{border-top:2px solid #43c7ff}
.seg button.on{background:rgba(67,199,255,.16);color:#8fe6ff}
""",
    ),
}


def main() -> None:
    html = SOURCE.read_text(encoding="utf-8")
    for filename, (title, css) in SKINS.items():
        out = html.replace('<title>ProtoLink · Set A 1:1 原型</title>', f'<title>{title}</title>')
        out = out.replace('</head>', f'<style id="skin">\n{css}\n</style>\n</head>', 1)
        (ROOT / filename).write_text(out, encoding="utf-8")
        print(f"built {filename} {len(out)} bytes")


if __name__ == "__main__":
    main()
