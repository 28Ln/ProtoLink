"""Set A design tokens, extracted from the reference prototype.

This module is the single value source for both UI alignment checks and the
runtime Qt palette. ``theme_qt`` maps these fields onto its ``Palette`` and
generates QSS from the result; it must not carry a second independent palette.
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

# Qt Palette field -> tokens.json key. This is the complete runtime map.
# The prototype token names stay stable; production names are explicit aliases.
PALETTE_TOKEN_MAP: Final[dict[str, str]] = {
    "bg": "bg",
    "top": "top",
    "side": "side",
    "surface": "panel",
    "surface2": "panel2",
    "surface3": "surface3",
    "line": "line",
    "line_strong": "line_strong",
    "text": "text",
    "muted": "muted",
    "dim": "dim",
    "accent": "gold",
    "accent_hi": "gold2",
    "accent_ink": "accent_ink",
    "accent_soft": "accent_soft",
    "accent_line": "accent_line",
    "blue": "blue",
    "green": "green",
    "red": "red",
    "warn": "warn",
    "warn_line": "warn_line",
    "warn_soft": "warn_soft",
    "ok_soft": "ok_soft",
    "ok_line": "ok_line",
    "bad_soft": "bad_soft",
    "bad_line": "bad_line",
    "hover": "hover",
    "active_bg": "active_bg",
    "input_bg": "input_bg",
    "table_head": "table_head",
    "stripe": "stripe",
    "row_hover": "row_hover",
    "code": "code",
    "icon": "icon",
    "danger": "danger",
    "shadow": "shadow",
}
