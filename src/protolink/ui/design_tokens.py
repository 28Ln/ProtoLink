"""Set A design tokens, extracted from the reference prototype.

This module is the single source for UI alignment checks. It does not replace
the Qt palette at runtime yet; it gives the gate and the component work a
verified token map instead of scattered hex literals.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

ASSET_DIR: Final[Path] = Path(__file__).resolve().parent / "assets" / "set-a"
TOKENS_FILE: Final[Path] = ASSET_DIR / "tokens.json"
PAGES_FILE: Final[Path] = ASSET_DIR / "pages.json"
ICONS_FILE: Final[Path] = ASSET_DIR / "icons.json"
LOGO_FILE: Final[Path] = ASSET_DIR / "logo-pl.svg"


def load_tokens() -> dict[str, dict[str, str]]:
    return json.loads(TOKENS_FILE.read_text(encoding="utf-8"))


def load_pages() -> list[dict]:
    return json.loads(PAGES_FILE.read_text(encoding="utf-8"))


def load_icons() -> dict[str, str]:
    return json.loads(ICONS_FILE.read_text(encoding="utf-8"))


def asset_path(name: str) -> Path:
    path = (ASSET_DIR / name).resolve()
    if ASSET_DIR.resolve() not in path.parents:
        raise ValueError(f"asset escapes Set A directory: {name}")
    return path


SET_A_TOKENS: Final[dict[str, dict[str, str]]] = load_tokens()

# CSS values from design/p8/set-a/index.html. Keep these explicit so a missing
# token is a test failure, not a silent fallback.
SET_A_TYPOGRAPHY: Final[dict[str, str]] = {
    "body": "13px/1.5",
    "h1": "21px",
    "h2": "18px",
    "card_title": "11.5px",
    "body_small": "11px",
    "meta": "10.5px",
    "mono": "10.5px",
    "eyebrow": "9.5px",
}

SET_A_RADII: Final[dict[str, int]] = {
    "card": 8,
    "button": 6,
    "input": 5,
    "modal": 10,
    "pill": 20,
}

SET_A_SPACING: Final[tuple[int, ...]] = (4, 8, 10, 12, 16)

# Prototype token -> Qt Palette field.
PALETTE_MAP: Final[dict[str, str]] = {
    "bg": "bg",
    "panel": "surface",
    "panel2": "surface2",
    "line": "line",
    "text": "text",
    "muted": "muted",
    "dim": "dim",
    "gold": "accent",
    "gold2": "accent_hi",
    "green": "green",
    "red": "red",
    "blue": "blue",
}
