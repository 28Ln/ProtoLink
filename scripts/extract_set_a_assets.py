"""Extract the Set A reference prototype into a reusable asset pack.

The reference is a self-contained HTML file:
- one <style> block (all design tokens and component CSS)
- one JS PAGES table (page metadata, tabs, icons, reference rows)
- one dynamically generated inline SVG waveform (no external image files)

This script does not invent assets. It copies/extracts only what exists and
writes a manifest that records what was found and what was absent.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "design" / "p8" / "set-a" / "index.html"
OUT = ROOT / "src" / "protolink" / "ui" / "assets" / "set-a"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_style(text: str) -> str:
    match = re.search(r"<style>(.*?)</style>", text, re.S)
    if not match:
        raise RuntimeError("Set A: <style> block not found")
    return match.group(1).strip() + "\n"


def extract_tokens(css: str) -> dict[str, dict[str, str]]:
    """Parse the two CSS variable blocks: :root and body.light."""
    themes: dict[str, dict[str, str]] = {}
    for name, pattern in {
        "dark": r":root\s*\{(.*?)\}",
        "light": r"body\.light\s*\{(.*?)\}",
    }.items():
        match = re.search(pattern, css, re.S)
        if not match:
            raise RuntimeError(f"Set A: token block {name} not found")
        tokens = {
            key: value.strip()
            for key, value in re.findall(r"--([\w-]+)\s*:\s*([^;]+);", match.group(1))
        }
        themes[name] = tokens
    return themes


def extract_pages(text: str) -> list[dict]:
    """Extract the static metadata of each PAGES entry.

    The prototype stores page rows in nested JS arrays. For asset extraction we
    only need the stable top-level metadata; rows remain in the source HTML.
    """
    pattern = re.compile(
        r'\{key:"(?P<key>[^"]+)",name:"(?P<name>[^"]+)",'
        r'group:"(?P<group>[^"]+)",fam:"(?P<fam>[^"]+)",'
        r'icon:"(?P<icon>[^"]+)",eyebrow:"(?P<eyebrow>[^"]*)",'
        r'title:"(?P<title>[^"]*)",sub:"(?P<sub>[^"]*)",'
        r'tabs:\[(?P<tabs>[^\]]*)\],link:"(?P<link>[^"]*)",'
        r'actions:\[(?P<actions>[^\]]*)\]'
    )
    pages: list[dict] = []
    for match in pattern.finditer(text):
        item = match.groupdict()
        item["tabs"] = [part.strip().strip('"') for part in item["tabs"].split(",") if part.strip()]
        item["actions"] = [
            part.strip().strip('"') for part in item["actions"].split(",") if part.strip()
        ]
        pages.append(item)
    if len(pages) != 16:
        raise RuntimeError(f"Set A: expected 16 pages, extracted {len(pages)}")
    return pages


def extract_svg(text: str, out_dir: Path) -> tuple[list[str], list[str]]:
    """Extract literal inline SVGs and JS SVG templates separately.

    A template containing ``${...}`` is not a standalone SVG; keep it as a
    source template so nobody mistakes it for a renderable asset.
    """
    found: list[str] = []
    templates: list[str] = []
    for index, match in enumerate(re.findall(r"(<svg\b.*?</svg>)", text, re.S), start=1):
        if "${" in match:
            name = f"waveform-template-{index:02d}.txt"
            (out_dir / name).write_text(html.unescape(match), encoding="utf-8")
            templates.append(name)
        else:
            name = f"inline-{index:02d}.svg"
            (out_dir / name).write_text(html.unescape(match), encoding="utf-8")
            found.append(name)
    return found, templates


def render_waveform_sample(out_dir: Path) -> str | None:
    """Dump the rendered Set A DOM with Chrome and save the waveform SVG.

    Optional: if Chrome is unavailable, returns None without failing the pack.
    """
    chrome_candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]
    chrome = next((path for path in chrome_candidates if path.exists()), None)
    if chrome is None:
        return None
    url = SOURCE.as_uri() + "?page=event_waveform&theme=dark&size=1440"
    try:
        proc = subprocess.run(
            [
                str(chrome),
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--virtual-time-budget=3000",
                "--dump-dom",
                url,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        match = re.search(r'(<svg\b[^>]*class="wave-svg".*?</svg>)', proc.stdout, re.S)
        if not match:
            return None
        name = "waveform-sample.svg"
        (out_dir / name).write_text(html.unescape(match.group(1)), encoding="utf-8")
        return name
    except Exception:
        return None


def write_logo(out_dir: Path) -> None:
    """Recreate the prototype's CSS brand mark as a portable SVG.

    Source geometry: 26x26 box, 1px gold border, 6px radius, 12px "PL".
    This is a faithful extraction of the visual, not a new logo design.
    """
    (out_dir / "logo-pl.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 26 26" role="img" aria-label="ProtoLink PL">
  <rect x="0.5" y="0.5" width="25" height="25" rx="6" fill="none" stroke="#E0A33E"/>
  <text x="13" y="17.5" text-anchor="middle" font-family="Segoe UI, Microsoft YaHei, sans-serif" font-size="12" font-weight="700" fill="#E0A33E">PL</text>
</svg>
""",
        encoding="utf-8",
    )


def main() -> int:
    if not SOURCE.exists():
        raise SystemExit(f"missing source: {SOURCE}")
    OUT.mkdir(parents=True, exist_ok=True)
    text = SOURCE.read_text(encoding="utf-8")
    css = extract_style(text)
    tokens = extract_tokens(css)
    pages = extract_pages(text)

    (OUT / "set-a.css").write_text(css, encoding="utf-8")
    (OUT / "tokens.json").write_text(
        json.dumps(tokens, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "pages.json").write_text(
        json.dumps(pages, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "icons.json").write_text(
        json.dumps(
            {page["key"]: page["icon"] for page in pages},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    write_logo(OUT)

    inline_svgs, svg_templates = extract_svg(text, OUT)
    waveform = render_waveform_sample(OUT)

    manifest = {
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256": sha256(SOURCE),
        "extracted_at": datetime.now().isoformat(timespec="seconds"),
        "counts": {
            "pages": len(pages),
            "tabs": sum(len(page["tabs"]) for page in pages),
            "icons": len(pages),
            "inline_svg": len(inline_svgs),
            "svg_templates": len(svg_templates),
            "screenshots": len(list((SOURCE.parent / "shots").glob("*.png"))),
        },
        "external_assets": {
            "images": 0,
            "font_files": 0,
            "note": "Set A has no <img>, no url(...) assets and no @font-face. "
            "It uses system Segoe UI / Microsoft YaHei / Cascadia Mono and CSS/SVG only.",
        },
        "fonts": [
            "Segoe UI",
            "Microsoft YaHei",
            "Cascadia Mono",
            "Consolas",
        ],
        "files": {
            "css": "set-a.css",
            "tokens": "tokens.json",
            "pages": "pages.json",
            "icons": "icons.json",
            "logo": "logo-pl.svg",
            "waveform_sample": waveform,
            "inline_svgs": inline_svgs,
            "svg_templates": svg_templates,
        },
        "reference_screenshots": "design/p8/set-a/shots/",
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "README.md").write_text(
        "\n".join(
            [
                "# Set A reference asset pack",
                "",
                "Extracted from `design/p8/set-a/index.html`. Do not hand-edit; rerun",
                "`scripts/extract_set_a_assets.py` after changing the reference.",
                "",
                "## What is here",
                "",
                "- `set-a.css` — full reference CSS, including design tokens and component styles.",
                "- `tokens.json` — dark/light CSS variables extracted from `:root` and `body.light`.",
                "- `pages.json` — 16 page records: key, name, group, icon, tabs, link, actions.",
                "- `icons.json` — page key → prototype text icon.",
                "- `logo-pl.svg` — portable SVG version of the prototype's `PL` brand mark.",
                "- `waveform-sample.svg` — rendered Set A waveform sample (when Chrome is available).",
                "- `waveform-template-*.txt` — the JS SVG template; a source artifact,",
                "  not a standalone renderable SVG.",
                "- `manifest.json` — source hash, counts, missing-asset declaration.",
                "",
                "## Important: there were no external assets to download",
                "",
                "Set A is a self-contained HTML prototype. It contains **0 `<img>` tags and 0",
                "`url(...)` assets**, and **no `@font-face`**. The visual 'assets' are:",
                "",
                "1. CSS tokens and component rules;",
                "2. Unicode text icons from `PAGES`;",
                "3. one dynamically generated inline SVG waveform;",
                "4. the PNG reference screenshots under `design/p8/set-a/shots/`.",
                "",
                "Fonts are Windows system fonts (Segoe UI / Microsoft YaHei / Cascadia Mono /",
                "Consolas). They cannot be redistributed as project assets; the production app",
                "must use the same font stack or an approved open-source substitute.",
                "",
                "## Reference screenshots",
                "",
                "The 148-shot reference set remains at `design/p8/set-a/shots/` and is listed in",
                "`docs/audit` evidence. This pack does not duplicate the 18.5 MB screenshot set.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    print(json.dumps(manifest["counts"], ensure_ascii=False))
    print(f"asset pack -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
