"""Token single-source contract (P2b).

The prototype token file is the only value source for the production palette;
the committed QSS is a generated artifact. These tests fail on either drift.
"""
from __future__ import annotations

from dataclasses import fields

from protolink.ui.design_tokens import PALETTE_TOKEN_MAP, load_tokens
from protolink.ui.theme_qt import DARK, LIGHT, build_stylesheet


def test_palette_mapping_covers_every_palette_field() -> None:
    palette_fields = {field.name for field in fields(DARK)}
    assert set(PALETTE_TOKEN_MAP) == palette_fields


def test_palette_values_come_from_tokens() -> None:
    tokens = load_tokens()
    for theme, palette in (("dark", DARK), ("light", LIGHT)):
        for field, token in PALETTE_TOKEN_MAP.items():
            expected = str(tokens[theme][token])
            actual = str(getattr(palette, field))
            assert actual.lower() == expected.lower(), (theme, field, token, actual, expected)


def test_committed_qss_matches_generated_stylesheet() -> None:
    from pathlib import Path

    resource_dir = Path(__file__).resolve().parents[1] / "src" / "protolink" / "resources"
    for theme in ("dark", "light"):
        saved = (resource_dir / f"theme_{theme}.qss").read_text(encoding="utf-8")
        assert saved == build_stylesheet(theme), f"{theme} QSS drifted"
