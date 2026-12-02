"""Verify the runtime palette/QSS against the canonical Set A tokens.

The production palette is built from ``tokens.json``; generated QSS resources
are committed only so packaged installers and reviewers can inspect a stable
artifact. They are never an independent source of values.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\verify_theme_tokens.py --check
    .\\.venv\\Scripts\\python.exe scripts\\verify_theme_tokens.py
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from protolink.ui.design_tokens import PALETTE_TOKEN_MAP, load_tokens  # noqa: E402
from protolink.ui.theme_qt import DARK, LIGHT, build_stylesheet  # noqa: E402

RESOURCE_DIR = ROOT / "src" / "protolink" / "resources"
REPORT = ROOT / "design" / "p8" / "verify" / "set-a-tokens.json"


def _resource(theme: str) -> Path:
    return RESOURCE_DIR / f"theme_{theme}.qss"


def _token_report() -> dict:
    tokens = load_tokens()
    mismatches: list[dict[str, str]] = []
    for theme, palette in (("dark", DARK), ("light", LIGHT)):
        for field, token in PALETTE_TOKEN_MAP.items():
            expected = str(tokens[theme].get(token, ""))
            actual = str(getattr(palette, field))
            if actual.lower() != expected.lower():
                mismatches.append(
                    {
                        "theme": theme,
                        "palette_field": field,
                        "token": token,
                        "palette": actual,
                        "token_value": expected,
                    }
                )
    qss = {
        theme: _resource(theme).read_text(encoding="utf-8") == build_stylesheet(theme)
        for theme in ("dark", "light")
    }
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "tokens_file": "src/protolink/ui/assets/set-a/tokens.json",
        "palette_fields": len(PALETTE_TOKEN_MAP),
        "themes": 2,
        "checked": len(PALETTE_TOKEN_MAP) * 2,
        "mismatches": mismatches,
        "qss": qss,
        "typography": {
            "body": "13px/1.5",
            "h1": "21px",
            "h2": "18px",
            "card_title": "11.5px",
            "body_small": "11px",
            "meta": "10.5px",
            "mono": "10.5px",
            "eyebrow": "9.5px",
        },
        "radii": {
            "card": 8,
            "button": 6,
            "input": 5,
            "modal": 10,
            "pill": 20,
        },
        "passed": not mismatches and all(qss.values()),
    }


def check() -> int:
    report = _token_report()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    failures: list[str] = []
    for theme in ("dark", "light"):
        path = _resource(theme)
        if not path.exists():
            failures.append(f"{theme}: missing {path.relative_to(ROOT)}")
            continue
        if not report["qss"][theme]:
            failures.append(f"{theme}: generated QSS differs from {path.relative_to(ROOT)}")
    if report["mismatches"]:
        failures.append(f"{len(report['mismatches'])} palette/token mismatches")
    if failures:
        for failure in failures:
            print(f"[FAIL] {failure}")
        return 1
    print(
        f"[PASS] {report['checked']} palette checks, "
        f"theme_dark.qss / theme_light.qss match tokens.json"
    )
    return 0


def write() -> int:
    RESOURCE_DIR.mkdir(parents=True, exist_ok=True)
    report = _token_report()
    for theme in ("dark", "light"):
        path = _resource(theme)
        path.write_text(build_stylesheet(theme), encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {REPORT.relative_to(ROOT)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify or regenerate ProtoLink QSS from tokens")
    parser.add_argument("--check", action="store_true", help="exit non-zero when QSS drifts")
    args = parser.parse_args()
    return check() if args.check else write()


if __name__ == "__main__":
    raise SystemExit(main())
