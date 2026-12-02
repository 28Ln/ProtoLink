"""Build shots/manifest.json from the actual PNG files on disk."""
from __future__ import annotations

import json
import re
from pathlib import Path

PAGES = {
    "dashboard", "serial_studio", "tcp_client", "tcp_server", "udp_lab",
    "mqtt_client", "mqtt_server", "modbus_rtu_lab", "modbus_tcp_lab",
    "register_monitor", "automation_rules", "script_console",
    "packet_inspector", "event_waveform", "data_tools", "network_tools",
}
STATES = {
    "empty", "loading", "waiting", "processing", "error", "fault", "paused", "pressure",
}
PAGE_RE = re.compile(
    r"^(?P<page>[a-z_]+)-(?P<theme>dark|light)-(?P<viewport>1440|1280|1920|1180)\.png$"
)
STATE_RE = re.compile(
    r"^(?P<page>[a-z_]+)-(?P<state>empty|loading|waiting|processing|error|fault|paused|pressure)"
    r"-(?P<theme>dark|light)-(?P<viewport>1440|1280|1920|1180)\.png$"
)
EDGE_RE = re.compile(r"^(?P<name>.+)-(?P<theme>dark|light)-(?P<viewport>1440|1280|1920|1180)\.png$")


def classify(path_name: str) -> dict[str, str]:
    """Classify one screenshot; state shots must not be mislabelled as components."""
    if path_name == "00-contact-sheet.png":
        return {"kind": "overview"}
    if path_name.startswith("set-"):
        return {"kind": "visual-direction"}

    page_match = PAGE_RE.match(path_name)
    if page_match and page_match.group("page") in PAGES:
        return {
            "kind": "page",
            "page": page_match.group("page"),
            "state": "normal",
            "theme": page_match.group("theme"),
            "viewport": page_match.group("viewport"),
        }

    state_match = STATE_RE.match(path_name)
    if state_match and state_match.group("page") in PAGES:
        return {
            "kind": "state",
            "page": state_match.group("page"),
            "state": state_match.group("state"),
            "theme": state_match.group("theme"),
            "viewport": state_match.group("viewport"),
        }

    edge_match = EDGE_RE.match(path_name)
    if edge_match:
        name = edge_match.group("name")
        for page in sorted(PAGES, key=len, reverse=True):
            if name == page or name.startswith(page + "-"):
                return {
                    "kind": "edge",
                    "page": page,
                    "view": name[len(page) + 1 :] if name.startswith(page + "-") else "root",
                    "theme": edge_match.group("theme"),
                    "viewport": edge_match.group("viewport"),
                }
    return {"kind": "component"}


def main() -> None:
    root = Path(__file__).resolve().parent
    shots = root / "shots"
    items = []
    for path in sorted(shots.glob("*.png")):
        if path.name.startswith("_"):
            continue
        item = {"file": path.name, "bytes": path.stat().st_size}
        item.update(classify(path.name))
        items.append(item)
    manifest = {
        "generated": "2026-12-02",
        "count": len(items),
        "pages": sorted(PAGES),
        "states": sorted(STATES),
        "notes": "16 pages; normal 1440/1280/1920/1180 x dark/light; state and edge shots labelled explicitly.",
        "items": items,
    }
    (shots / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"manifest: {len(items)} items -> {shots / 'manifest.json'}")


if __name__ == "__main__":
    main()
