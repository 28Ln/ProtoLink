"""Verify that the production Qt palette matches Set A tokens.

This is a W1 gate: no UI page work is allowed while the token layer disagrees
with the reference. It checks the mapped palette fields and the reference
typography/radius constants; it does not claim pixel alignment.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from protolink.ui.design_tokens import (  # noqa: E402
    PALETTE_MAP,
    SET_A_RADII,
    SET_A_TOKENS,
    SET_A_TYPOGRAPHY,
)
from protolink.ui.theme_qt import DARK, LIGHT  # noqa: E402


def main() -> int:
    palettes = {"dark": DARK, "light": LIGHT}
    mismatches: list[dict[str, str]] = []
    for theme, tokens in SET_A_TOKENS.items():
        palette = palettes[theme]
        for source_key, target_field in PALETTE_MAP.items():
            expected = tokens[source_key].lower()
            actual = str(getattr(palette, target_field)).lower()
            if expected != actual:
                mismatches.append(
                    {
                        "theme": theme,
                        "token": source_key,
                        "palette_field": target_field,
                        "expected": expected,
                        "actual": actual,
                    }
                )

    result = {
        "tokens_file": str((ROOT / "src/protolink/ui/assets/set-a/tokens.json").relative_to(ROOT)),
        "checked": len(SET_A_TOKENS) * len(PALETTE_MAP),
        "mismatches": mismatches,
        "typography": SET_A_TYPOGRAPHY,
        "radii": SET_A_RADII,
        "passed": len(mismatches) == 0,
    }
    out = ROOT / "design" / "p8" / "verify" / "set-a-tokens.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
