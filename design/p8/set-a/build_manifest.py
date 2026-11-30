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
PAGE_RE = re.compile(r"^(?P<page>[a-z_]+)-(?P<theme>dark|light)-(?P<viewport>1440|1280|1920|1180)\.png$")


def main() -> None:
    root = Path(__file__).resolve().parent
    shots = root / "shots"
    items = []
    for path in sorted(shots.glob("*.png")):
        if path.name.startswith("_"):
            continue
        item = {"file": path.name, "bytes": path.stat().st_size}
        if path.name == "00-contact-sheet.png":
            item["kind"] = "overview"
        elif path.name.startswith("set-"):
            item["kind"] = "visual-direction"
        else:
            match = PAGE_RE.match(path.name)
            if match and match.group("page") in PAGES:
                item.update(kind="page", page=match.group("page"),
                            theme=match.group("theme"), viewport=match.group("viewport"))
            else:
                item["kind"] = "component"
        items.append(item)
    manifest = {
        "generated": "2026-12-01",
        "count": len(items),
        "pages": sorted(PAGES),
        "notes": "16 pages, 6 states, dark/light, 1440/1280 page shots; 1920/1180 and component/edge shots included.",
        "items": items,
    }
    (shots / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"manifest: {len(items)} items -> {shots / 'manifest.json'}")


if __name__ == "__main__":
    main()
