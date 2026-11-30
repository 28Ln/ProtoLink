"""Automated layout + component audit for the Set A prototype.

Each headless Chrome run writes a machine-readable title:
  AUDIT ovf=<doc overflow> main=<main pane overflow> w=<viewport>
        tab=<tab> modal=<0|1> drawer=<0|1>

Suites:
  layout   : 16 pages x themes x sizes (normal state)
  states   : 16 pages x 6 states at 1440 dark
  tabs     : every page's tabs at 1440 dark
  components: dialogs, drawer, collapsed nav, 50k rows, light/dark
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
    "packet_inspector", "event_waveform", "data_tools", "network_tools",
]
TAB_COUNT = {
    "dashboard": 3, "serial_studio": 3, "tcp_client": 3, "tcp_server": 3,
    "udp_lab": 3, "mqtt_client": 3, "mqtt_server": 3, "modbus_rtu_lab": 3,
    "modbus_tcp_lab": 3, "register_monitor": 3, "automation_rules": 3,
    "script_console": 3, "packet_inspector": 3, "event_waveform": 3,
    "data_tools": 3, "network_tools": 3,
}
SIZES = {"1440": (1440, 900), "1280": (1280, 800), "1920": (1920, 1080), "1180": (1180, 760)}
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PATTERN = re.compile(r"AUDIT ovf=(\d) main=(\d) w=(\d+) tab=(\d+) modal=(\d) drawer=(\d)")


def check(root: Path, suite: str, key: str, theme: str, size: str,
          state: str = "normal", tab: int = 0, rows: int = 0,
          modal: str = "", drawer: str = "", nav: str = "",
          expect_modal: bool = False, expect_drawer: bool = False) -> dict:
    width, height = SIZES[size]
    query = {"page": key, "theme": theme, "size": size, "audit": "1", "tab": str(tab)}
    if state != "normal":
        query["state"] = state
    if rows:
        query["rows"] = str(rows)
    if modal:
        query["modal"] = modal
    if drawer:
        query["drawer"] = drawer
    if nav:
        query["nav"] = nav
    url = f"{(root / 'index.html').as_uri()}?{urlencode(query)}"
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
        return {"suite": suite, "page": key, "theme": theme, "size": size,
                "state": state, "tab": tab, "ok": False, "error": "no audit title"}
    ovf, main, actual, actual_tab, modal_on, drawer_on = (int(x) for x in match.groups())
    ok = ovf == 0 and main == 0
    if expect_modal:
        ok = ok and modal_on == 1
    if expect_drawer:
        ok = ok and drawer_on == 1
    return {
        "suite": suite, "page": key, "theme": theme, "size": size,
        "state": state, "tab": tab, "ok": ok,
        "doc_overflow": ovf, "main_overflow": main, "viewport": actual,
        "actual_tab": actual_tab, "modal": modal_on, "drawer": drawer_on,
    }


def main() -> None:
    root = Path(__file__).resolve().parent
    jobs: list[tuple] = []
    # Layout: 1440/1280 both themes, 1920/1180 dark.
    for key in PAGES:
        for theme in ("dark", "light"):
            for size in ("1440", "1280"):
                jobs.append(("layout", key, theme, size, "normal", 0, 0, "", "", "", False, False))
        for size in ("1920", "1180"):
            jobs.append(("layout", key, "dark", size, "normal", 0, 0, "", "", "", False, False))
    # States: 1440 dark.
    for key in PAGES:
        for state in ("empty", "loading", "waiting", "error", "fault"):
            jobs.append(("states", key, "dark", "1440", state, 0, 0, "", "", "", False, False))
    # Tabs: 1440 dark.
    for key in PAGES:
        for tab in range(TAB_COUNT[key]):
            jobs.append(("tabs", key, "dark", "1440", "normal", tab, 0, "", "", "", False, False))
    # Components.
    jobs += [
        ("components", "event_waveform", "dark", "1440", "normal", 0, 0, "", "", "", False, False),
        ("components", "event_waveform", "light", "1440", "normal", 0, 0, "", "", "", False, False),
        ("components", "event_waveform", "dark", "1280", "normal", 1, 0, "", "", "", False, False),
        ("components", "event_waveform", "dark", "1440", "empty", 0, 0, "", "", "", False, False),
        ("components", "event_waveform", "dark", "1440", "error", 0, 0, "", "", "", False, False),
        ("components", "serial_studio", "dark", "1440", "normal", 0, 0, "config", "", "", True, False),
        ("components", "serial_studio", "light", "1440", "normal", 0, 0, "export", "", "", True, False),
        ("components", "event_waveform", "dark", "1440", "normal", 0, 0, "", "extensions", "", False, True),
        ("components", "event_waveform", "dark", "1440", "normal", 0, 0, "", "", "collapsed", False, False),
        ("components", "packet_inspector", "dark", "1440", "normal", 0, 50000, "", "", "", False, False),
        ("components", "network_tools", "dark", "1440", "normal", 0, 0, "palette", "", "", True, False),
        ("components", "automation_rules", "dark", "1440", "fault", 0, 0, "", "", "", False, False),
    ]
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda j: check(root, *j), jobs))
    failed = [r for r in results if not r["ok"]]
    for r in results:
        if not r["ok"]:
            print("FAIL", r)
    print(f"{len(results) - len(failed)}/{len(results)} PASS")
    for suite in ("layout", "states", "tabs", "components"):
        items = [r for r in results if r["suite"] == suite]
        print(f"  {suite}: {sum(1 for r in items if r['ok'])}/{len(items)}")
    (root / "shots" / "layout-audit.json").write_text(
        json.dumps({"total": len(results), "passed": len(results) - len(failed),
                    "suites": {s: {"total": sum(1 for r in results if r["suite"] == s),
                                   "passed": sum(1 for r in results if r["suite"] == s and r["ok"])}
                               for s in ("layout", "states", "tabs", "components")},
                    "items": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
