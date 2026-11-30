"""Automated overflow audit for the Set A prototype.

Runs headless Chrome with ?audit=1, which writes a machine-readable title:
  AUDIT ovf=<document horizontal overflow> main=<main pane overflow> w=<viewport>
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

PAGES = [
    "dashboard", "serial_studio", "tcp_client", "tcp_server", "udp_lab",
    "mqtt_client", "mqtt_server", "modbus_rtu_lab", "modbus_tcp_lab",
    "register_monitor", "automation_rules", "script_console",
    "packet_inspector", "data_tools", "network_tools",
]
SIZES = {"1440": (1440, 900), "1280": (1280, 800)}
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PATTERN = re.compile(r"AUDIT ovf=(\d) main=(\d) w=(\d+)")


def check(root: Path, key: str, theme: str, size: str) -> dict:
    width, height = SIZES[size]
    query = urlencode({"page": key, "theme": theme, "size": size, "audit": "1"})
    url = f"{(root / 'index.html').as_uri()}?{query}"
    profile = tempfile.mkdtemp(prefix="pl-audit-")
    try:
        proc = subprocess.run(
            [
                CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                "--no-first-run", "--hide-scrollbars", f"--user-data-dir={profile}",
                f"--window-size={width},{height}", "--virtual-time-budget=900",
                "--dump-dom", url,
            ],
            capture_output=True, timeout=90, text=True, encoding="utf-8", errors="replace",
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    match = PATTERN.search(proc.stdout or "")
    if not match:
        return {"page": key, "theme": theme, "size": size, "ok": False, "error": "no audit title"}
    ovf, main, actual = (int(x) for x in match.groups())
    return {
        "page": key, "theme": theme, "size": size, "ok": ovf == 0 and main == 0,
        "doc_overflow": ovf, "main_overflow": main, "viewport": actual,
    }


def main() -> None:
    root = Path(__file__).resolve().parent
    jobs = [(k, t, s) for s in SIZES for t in ("dark", "light") for k in PAGES]
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda j: check(root, *j), jobs))
    failed = [r for r in results if not r["ok"]]
    for r in results:
        if not r["ok"]:
            print("FAIL", r)
    print(f"{len(results) - len(failed)}/{len(results)} PASS")
    (root / "shots" / "layout-audit.json").write_text(
        json.dumps({"total": len(results), "passed": len(results) - len(failed), "items": results},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
