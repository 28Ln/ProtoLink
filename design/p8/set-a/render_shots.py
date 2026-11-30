"""Render Set A prototype pages to PNG with headless Chrome.

Usage:
  python render_shots.py --themes dark --sizes 1440
  python render_shots.py --themes dark,light --sizes 1440,1280
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlencode

PAGES = [
    "dashboard", "serial_studio", "tcp_client", "tcp_server", "udp_lab",
    "mqtt_client", "mqtt_server", "modbus_rtu_lab", "modbus_tcp_lab",
    "register_monitor", "automation_rules", "script_console",
    "packet_inspector", "event_waveform", "data_tools", "network_tools",
]
SIZES = {"1440": (1440, 900), "1280": (1280, 800), "1920": (1920, 1080), "1180": (1180, 760)}
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_chrome() -> str:
    for path in CHROME_CANDIDATES:
        if Path(path).exists():
            return path
    raise SystemExit("Chrome not found")


def render(chrome: str, root: Path, key: str, theme: str, size: str, out: Path) -> None:
    width, height = SIZES[size]
    query = urlencode({"page": key, "theme": theme, "size": size})
    url = f"{(root / 'index.html').as_uri()}?{query}"
    profile = tempfile.mkdtemp(prefix="pl-set-a-")
    try:
        subprocess.run(
            [
                chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                "--no-first-run", "--hide-scrollbars",
                f"--user-data-dir={profile}", "--virtual-time-budget=1200",
                f"--window-size={width},{height}", f"--screenshot={out}", url,
            ],
            check=False, capture_output=True, timeout=90,
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--themes", default="dark")
    parser.add_argument("--sizes", default="1440")
    parser.add_argument("--pages", default="")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    shots = root / "shots"
    shots.mkdir(exist_ok=True)
    chrome = find_chrome()
    themes = [t.strip() for t in args.themes.split(",") if t.strip()]
    sizes = [s.strip() for s in args.sizes.split(",") if s.strip()]
    pages = [p.strip() for p in args.pages.split(",") if p.strip()] or PAGES

    total = len(pages) * len(themes) * len(sizes)
    done = 0
    for size in sizes:
        for theme in themes:
            for key in pages:
                out = shots / f"{key}-{theme}-{size}.png"
                render(chrome, root, key, theme, size, out)
                done += 1
                state = "ok" if out.exists() and out.stat().st_size > 5000 else "FAIL"
                print(f"[{done}/{total}] {state} {out.name} {out.stat().st_size if out.exists() else 0}")


if __name__ == "__main__":
    main()
