"""Run the in-page interaction self-test in headless Chrome.

The page exposes `?selftest=1`, which walks 16 pages, 6 states, all tabs,
the event waveform, config/export dialogs, extension drawer, collapsed nav,
buttons and virtual-table helper. Results are written to:
  - document.title: SELFTEST pass=<n> fail=<n>
  - <pre id="selftest"> JSON array
"""
from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TITLE = re.compile(r"SELFTEST pass=(\d+) fail=(\d+)")
PRE = re.compile(r'<pre id="selftest"[^>]*>(.*?)</pre>', re.S)


def main() -> None:
    root = Path(__file__).resolve().parent
    url = f"{(root / 'index.html').as_uri()}?selftest=1"
    profile = tempfile.mkdtemp(prefix="pl-selftest-")
    try:
        proc = subprocess.run(
            [
                CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                "--no-first-run", "--hide-scrollbars", f"--user-data-dir={profile}",
                "--window-size=1440,900", "--virtual-time-budget=3500", "--dump-dom", url,
            ],
            capture_output=True, timeout=120, text=True, encoding="utf-8", errors="replace",
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    dom = proc.stdout or ""
    m = TITLE.search(dom)
    if not m:
        print("FAIL: no SELFTEST title")
        raise SystemExit(1)
    passed, failed = int(m.group(1)), int(m.group(2))
    items = []
    pm = PRE.search(dom)
    if pm:
        try:
            items = json.loads(html.unescape(pm.group(1)))
        except json.JSONDecodeError:
            print("WARN: selftest JSON could not be parsed")
    failures = [x for x in items if not x.get("ok")]
    for x in failures:
        print("FAIL", x)
    print(f"{passed}/{passed + failed} PASS")
    out = root / "shots" / "interaction-audit.json"
    out.write_text(
        json.dumps({"passed": passed, "failed": failed, "total": passed + failed, "items": items},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
