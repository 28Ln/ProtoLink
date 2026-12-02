"""Render Set A prototype at all six required states for fair pixel comparison.

The production state matrix already captures 16 pages x 6 states. The normal
prototype screenshots carry rich demo data, so comparing them with an empty
production workspace mixes data-fixture differences into the pixel score. This
script renders the same page/state pair from the prototype, giving a fair
like-for-like baseline for empty/loading/waiting/error/fault and a separate
normal baseline that still exposes data-fixture gaps.

Run:  .\\.venv\\Scripts\\python.exe design/p8/verify/render_proto_states.py
"""
from __future__ import annotations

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
STATES = ("normal", "empty", "loading", "waiting", "error", "fault")
ROOT = Path(__file__).resolve().parents[3]
PROTO = Path(__file__).resolve().parents[1] / "set-a"
OUT = ROOT / "dist" / "verify" / "proto-states"
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_chrome() -> str:
    for path in CHROME_CANDIDATES:
        if Path(path).exists():
            return path
    raise SystemExit("Chrome not found")


def render(chrome: str, page: str, state: str, out: Path) -> None:
    query = urlencode({"page": page, "theme": "dark", "size": "1440", "state": state})
    url = f"{(PROTO / 'index.html').as_uri()}?{query}"
    profile = tempfile.mkdtemp(prefix="pl-proto-state-")
    try:
        subprocess.run(
            [
                chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                "--no-first-run", "--hide-scrollbars",
                f"--user-data-dir={profile}", "--virtual-time-budget=1000",
                "--window-size=1440,900", f"--screenshot={out}", url,
            ],
            check=False, capture_output=True, timeout=90,
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    chrome = find_chrome()
    total = len(PAGES) * len(STATES)
    done = 0
    failed: list[str] = []
    for page in PAGES:
        for state in STATES:
            out = OUT / f"{page}-{state}.png"
            render(chrome, page, state, out)
            done += 1
            ok = out.exists() and out.stat().st_size > 5000
            if not ok:
                failed.append(f"{page}-{state}")
            print(f"[{done}/{total}] {'ok' if ok else 'FAIL'} {out.name}")
    print(f"proto states: {done - len(failed)}/{total}, failures={failed}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
