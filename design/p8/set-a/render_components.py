"""Render component / edge-case screenshots for Set A."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlencode

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SIZES = {"1440": (1440, 900), "1280": (1280, 800), "1920": (1920, 1080), "1180": (1180, 760)}

COMPONENTS = [
    ("event_waveform-signal-dark-1440.png", "event_waveform", "dark", "1440", {"tab": "1"}),
    ("event_waveform-empty-dark-1440.png", "event_waveform", "dark", "1440", {"state": "empty"}),
    ("event_waveform-error-dark-1440.png", "event_waveform", "dark", "1440", {"state": "error"}),
    ("event_waveform-fault-dark-1440.png", "event_waveform", "dark", "1440", {"state": "fault"}),
    ("event_waveform-light-1280.png", "event_waveform", "light", "1280", {}),
    ("event_waveform-dark-1920.png", "event_waveform", "dark", "1920", {}),
    ("event_waveform-dark-1180.png", "event_waveform", "dark", "1180", {}),
    ("packet_inspector-50k-dark-1440.png", "packet_inspector", "dark", "1440", {"rows": "50000"}),
    ("config-modal-dark-1440.png", "serial_studio", "dark", "1440", {"modal": "config"}),
    ("export-modal-light-1440.png", "packet_inspector", "light", "1440", {"modal": "export"}),
    ("confirm-modal-dark-1440.png", "serial_studio", "dark", "1440", {"modal": "confirm"}),
    ("session-modal-dark-1440.png", "serial_studio", "dark", "1440", {"modal": "session"}),
    ("install-modal-dark-1440.png", "event_waveform", "dark", "1440", {"modal": "install"}),
    ("shortcuts-modal-dark-1440.png", "event_waveform", "dark", "1440", {"modal": "shortcuts"}),
    ("settings-modal-dark-1440.png", "dashboard", "dark", "1440", {"modal": "settings"}),
    ("event_waveform-table-dark-1440.png", "event_waveform", "dark", "1440", {"tab": "2"}),
    ("extensions-drawer-dark-1440.png", "event_waveform", "dark", "1440", {"drawer": "extensions"}),
    ("nav-collapsed-dark-1440.png", "event_waveform", "dark", "1440", {"nav": "collapsed"}),
    ("command-palette-dark-1440.png", "dashboard", "dark", "1440", {"modal": "palette"}),
]


def main() -> None:
    root = Path(__file__).resolve().parent
    shots = root / "shots"
    for filename, page, theme, size, extra in COMPONENTS:
        width, height = SIZES[size]
        query = {"page": page, "theme": theme, "size": size}
        query.update(extra)
        url = f"{(root / 'index.html').as_uri()}?{urlencode(query)}"
        profile = tempfile.mkdtemp(prefix="pl-component-")
        try:
            subprocess.run(
                [
                    CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                    "--no-first-run", "--hide-scrollbars", f"--user-data-dir={profile}",
                    "--virtual-time-budget=1200", f"--window-size={width},{height}",
                    f"--screenshot={shots / filename}", url,
                ],
                check=False, capture_output=True, timeout=90,
            )
        finally:
            shutil.rmtree(profile, ignore_errors=True)
        out = shots / filename
        print(("ok " if out.exists() and out.stat().st_size > 5000 else "FAIL ") + filename)


if __name__ == "__main__":
    main()
