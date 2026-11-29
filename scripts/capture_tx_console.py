"""Capture the shared TxConsole component in both themes.

Usage:
    .venv/Scripts/python.exe scripts/capture_tx_console.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    font_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if font_dir.exists():
        os.environ["QT_QPA_FONTDIR"] = str(font_dir)

from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

from protolink.ui.theme_qt import ThemeManager
from protolink.ui.widgets.tx_console import TxConsole


def main() -> int:
    out = Path(__file__).resolve().parents[1] / "design" / "a-ultimate-v7" / "after-p2-01"
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv)
    themes = ThemeManager(app, "dark", persist=False)
    for theme in ("dark", "light"):
        themes.apply(theme)
        page = QWidget()
        page.setObjectName("PageSurface")
        page.resize(820, 330)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)
        title = QLabel("共享发送台 · TxConsole")
        title.setObjectName("HeroTitle")
        layout.addWidget(title)
        console = TxConsole()
        console.set_mode("dual")
        console.set_input_text("01 03 00 00 00 0A")
        console.sequence_spin.setValue(3)
        layout.addWidget(console, 1)
        page.show()
        app.processEvents()
        page.grab().save(str(out / f"tx-console-{theme}.png"))
        page.close()
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
