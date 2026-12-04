"""Extract a real-browser reference and fixture from the Set A prototype.

This is the U1 bridge between the design source (``design/p8/set-a/index.html``)
and the normative UI contract. It deliberately uses Chrome's DOM at a *real*
CSS viewport, not a cropped screenshot: ``--window-size`` includes browser
chrome in headless mode, so the script solves for the outer size that yields
``innerWidth == requested width`` and ``innerHeight == requested height``.

Outputs
-------
``design/p8/reference/<page>/<width>x<height>.json``
    Node order, semantic id, tag, text, bounds, computed style and visibility.
``design/p8/fixtures/<page>.<state>.json``
    The data shown by the prototype at that state: receive rows, send history,
    link bar and right-rail text. This is a design fixture, not production data.
``design/p8/reference/<page>/<width>x<height>.png``
    A viewport screenshot for human comparison and later pixel checks.

Run:
  .\\.venv\\Scripts\\python.exe design/p8/verify/extract_set_a_reference.py
  .\\.venv\\Scripts\\python.exe design/p8/verify/extract_set_a_reference.py --page serial_studio --state normal --theme dark --width 1440 --height 900
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "design" / "p8" / "set-a" / "index.html"
REFERENCE_DIR = ROOT / "design" / "p8" / "reference"
FIXTURE_DIR = ROOT / "design" / "p8" / "fixtures"

CHROME_CANDIDATES = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
)


def _chrome() -> Path:
    for candidate in CHROME_CANDIDATES:
        if candidate.exists():
            return candidate
    raise SystemExit("Chrome/Edge not found; pass --chrome or install a Chromium browser.")


def _viewport_args(width: int, height: int) -> tuple[int, int]:
    """Headless Chrome outer-size offset observed on Windows.

    The offsets are solved dynamically below; these are only the first guess.
    """
    return width + 16, height + 95


def _run_dom(
    chrome: Path,
    *,
    page: str,
    state: str,
    theme: str,
    width: int,
    height: int,
    timeout: int = 30,
) -> tuple[dict, str]:
    outer_w, outer_h = _viewport_args(width, height)
    query = urlencode(
        {
            "page": page,
            "state": state,
            "theme": theme,
            "size": str(width),
            "auditdom": "1",
        }
    )
    url = SOURCE.as_uri() + "?" + query
    last: tuple[dict, str] | None = None
    for _attempt in range(4):
        cmd = [
            str(chrome),
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--allow-file-access-from-files",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--window-size={outer_w},{outer_h}",
            "--virtual-time-budget=3000",
            "--dump-dom",
            url,
        ]
        completed = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        dom = completed.stdout
        match = re.search(r'<pre id="auditdom"[^>]*>(.*?)</pre>', dom, re.S)
        if not match:
            raise SystemExit(
                "auditdom payload not found. "
                f"chrome_exit={completed.returncode} stderr={completed.stderr[-600:]}"
            )
        payload = json.loads(html.unescape(match.group(1)))
        actual = payload["viewport"]
        if actual["innerWidth"] == width and actual["innerHeight"] == height:
            return payload, dom
        last = payload, dom
        outer_w += width - int(actual["innerWidth"])
        outer_h += height - int(actual["innerHeight"])
    actual = last[0]["viewport"] if last else {}
    raise SystemExit(
        f"could not reach viewport {width}x{height}; last viewport={actual}; "
        "Chrome may have changed its headless window chrome offsets."
    )


def _screenshot(
    chrome: Path,
    *,
    page: str,
    state: str,
    theme: str,
    width: int,
    height: int,
    path: Path,
) -> None:
    outer_w, outer_h = _viewport_args(width, height)
    query = urlencode(
        {"page": page, "state": state, "theme": theme, "size": str(width), "auditdom": "0"}
    )
    url = SOURCE.as_uri() + "?" + query
    cmd = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--allow-file-access-from-files",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        f"--window-size={outer_w},{outer_h}",
        "--virtual-time-budget=2500",
        f"--screenshot={path}",
        url,
    ]
    completed = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if completed.returncode != 0 or not path.exists():
        raise SystemExit(f"screenshot failed: {completed.stderr[-600:]}")
    with Image.open(path) as image:
        if image.size == (width, height):
            return
        # Chrome's new headless screenshot canvas includes the window chrome
        # padding (16px horizontal, 95px vertical on this host). The DOM
        # viewport was already asserted to be width x height by _run_dom();
        # remove only that padding, never resize or reflow the page.
        if image.size[0] >= width and image.size[1] >= height:
            image.crop((0, 0, width, height)).save(path)
            return
        raise SystemExit(
            f"screenshot is {image.size}, smaller than viewport {(width, height)}; "
            "refusing to present a cropped image as the reference viewport"
        )


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _canonical(doc: dict) -> str:
    body = {key: value for key, value in doc.items() if key != "sha256"}
    return json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _regions(nodes: list[dict]) -> list[dict]:
    by_id = {node["node_id"]: node for node in nodes}
    wanted = ("pagehead", "linkbar", "tabs", "main", "rail", "shell", "topbar")
    return [
        {
            "id": key,
            "node_id": key,
            "present": key in by_id,
            "rect": by_id.get(key, {}).get("rect"),
            "text": by_id.get(key, {}).get("text", "")[:120],
        }
        for key in wanted
    ]


def _fixture(payload: dict) -> dict:
    fixture = payload.get("fixture") or {}
    page = payload.get("pageConfig") or {}
    return {
        "schema": "protolink.ui-fixture/v1",
        "page": payload["pageKey"],
        "state": payload["state"],
        "theme": payload["theme"],
        "linkbar": fixture.get("linkbar", ""),
        "receive": {
            "columns": (page.get("table") or {}).get("cols", []),
            "rows": (page.get("table") or {}).get("rows", []),
        },
        "send_history": {
            "rows": fixture.get("historyRows", []),
        },
        "send": {
            "text": fixture.get("sendText", ""),
        },
        "rail": {
            "text": fixture.get("railText", ""),
        },
        "state_selector": fixture.get("stateText", ""),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--page", default="serial_studio")
    parser.add_argument("--state", default="normal")
    parser.add_argument("--theme", default="dark", choices=("dark", "light"))
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--chrome", type=Path)
    parser.add_argument("--no-screenshot", action="store_true")
    args = parser.parse_args()

    chrome = args.chrome or _chrome()
    payload, _dom = _run_dom(
        chrome,
        page=args.page,
        state=args.state,
        theme=args.theme,
        width=args.width,
        height=args.height,
    )
    viewport = payload["viewport"]
    if viewport["devicePixelRatio"] != 1:
        raise SystemExit(f"devicePixelRatio={viewport['devicePixelRatio']}, expected 1")

    reference_dir = REFERENCE_DIR / args.page
    reference_dir.mkdir(parents=True, exist_ok=True)
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)

    reference = {
        "schema": "protolink.ui-reference/v1",
        "page": args.page,
        "state": args.state,
        "theme": args.theme,
        "viewport": {
            "width": viewport["innerWidth"],
            "height": viewport["innerHeight"],
            "dpr": viewport["devicePixelRatio"],
        },
        "source": str(SOURCE.relative_to(ROOT)).replace("\\", "/"),
        "source_url": payload["url"],
        "generated_at": datetime.now(UTC).isoformat(),
        "regions": _regions(payload["nodes"]),
        "order": [
            {
                "node_id": node["node_id"],
                "tag": node["tag"],
                "cls": node["cls"],
                "text": node["text"][:80],
            }
            for node in payload["nodes"]
        ],
        "tabs": payload.get("tabs", []),
        "nodes": payload["nodes"],
    }
    reference["sha256"] = _sha256(_canonical(reference))
    reference_path = reference_dir / f"{args.width}x{args.height}.json"
    reference_path.write_text(
        json.dumps(reference, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    fixture = _fixture(payload)
    fixture["reference_sha256"] = reference["sha256"]
    fixture["sha256"] = _sha256(_canonical(fixture))
    fixture_path = FIXTURE_DIR / f"{args.page}.{args.state}.json"
    fixture_path.write_text(json.dumps(fixture, ensure_ascii=False, indent=2), encoding="utf-8")

    if not args.no_screenshot:
        shot_path = reference_dir / f"{args.width}x{args.height}.png"
        _screenshot(
            chrome,
            page=args.page,
            state=args.state,
            theme=args.theme,
            width=args.width,
            height=args.height,
            path=shot_path,
        )

    print(f"reference: {reference_path.relative_to(ROOT)}")
    print(f"fixture:   {fixture_path.relative_to(ROOT)}")
    print(f"viewport:  {viewport['innerWidth']}x{viewport['innerHeight']} @{viewport['devicePixelRatio']}")
    print(f"nodes:     {len(reference['nodes'])}")
    print(f"rows:      receive={len(fixture['receive']['rows'])} history={len(fixture['send_history']['rows'])}")
    print(f"sha256:    reference={reference['sha256'][:16]}… fixture={fixture['sha256'][:16]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
