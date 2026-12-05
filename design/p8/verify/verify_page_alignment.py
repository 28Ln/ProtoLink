"""Verify one production page against its normative UI contract.

This is the U3 red-baseline verifier. It does not claim 1:1. It dumps the real
Qt widget tree and scores nine dimensions:

structure / bounds / type / color / icons / states / interactions / a11y /
screenshot.

Every dimension is reported separately; the pixel comparison is only one of
them and cannot hide a missing region.

Run:
  .\\.venv\\Scripts\\python.exe design/p8/verify/verify_page_alignment.py --page serial_studio --state normal --width 1440 --height 900
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    _fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if _fonts.exists():
        os.environ["QT_QPA_FONTDIR"] = str(_fonts)
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

import yaml  # noqa: E402
from PIL import Image, ImageChops, ImageStat  # noqa: E402
from PySide6.QtCore import QPoint, QTimer  # noqa: E402
from PySide6.QtGui import QFont, QFontMetrics, QPalette  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QAbstractButton,
    QComboBox,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QTabWidget,
    QTextEdit,
    QWidget,
)

from protolink.core.bootstrap import bootstrap_app_context  # noqa: E402
from protolink.ui.main_window import ProtoLinkMainWindow  # noqa: E402

CONTRACTS = ROOT / "design" / "p8" / "contracts" / "normative"
REFERENCES = ROOT / "design" / "p8" / "reference"
FIXTURES = ROOT / "design" / "p8" / "fixtures"
OUT = ROOT / "dist" / "verify" / "alignment"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _text(widget: QWidget) -> str:
    if isinstance(widget, QAbstractButton):
        return widget.text()
    if isinstance(widget, QLabel):
        return widget.text()
    if isinstance(widget, QLineEdit):
        return widget.text()
    if isinstance(widget, QPlainTextEdit):
        return widget.toPlainText()[:240]
    if isinstance(widget, QTextEdit):
        return widget.toPlainText()[:240]
    if isinstance(widget, QComboBox):
        return widget.currentText()
    if isinstance(widget, QTabWidget):
        return " | ".join(widget.tabText(index) for index in range(widget.count()))
    return ""


def _rect(widget: QWidget, window: QWidget) -> dict:
    point = widget.mapTo(window, QPoint(0, 0))
    return {
        "x": round(point.x(), 2),
        "y": round(point.y(), 2),
        "w": round(widget.width(), 2),
        "h": round(widget.height(), 2),
    }


def _tree(window: QWidget) -> list[dict]:
    records = []
    for widget in [window, *window.findChildren(QWidget)]:
        font = widget.font()
        palette = widget.palette()
        records.append(
            {
                "class": widget.__class__.__name__,
                "object_name": widget.objectName(),
                "parent": widget.parent().objectName() if widget.parent() else "",
                "text": _text(widget)[:240],
                "rect": _rect(widget, window),
                "visible": bool(widget.isVisible()),
                "enabled": bool(widget.isEnabled()),
                "focus_policy": int(widget.focusPolicy()),
                "font": {
                    "family": font.family(),
                    "point_size": font.pointSizeF(),
                    "pixel_size": font.pixelSize(),
                    "weight": int(font.weight()),
                    "line_height": QFontMetrics(font).height(),
                },
                "palette": {
                    "window": palette.color(QPalette.ColorRole.Window).name(),
                    "base": palette.color(QPalette.ColorRole.Base).name(),
                    "text": palette.color(QPalette.ColorRole.Text).name(),
                },
            }
        )
    return records


def _find(window: QWidget, object_name: str) -> list[QWidget]:
    if not object_name:
        return []
    return [w for w in [window, *window.findChildren(QWidget)] if w.objectName() == object_name]


def _pick(roots: list[QWidget], object_name: str) -> QWidget | None:
    if not object_name:
        return None
    for root in roots:
        candidates = _find(root, object_name)
        visible = [widget for widget in candidates if widget.isVisible()]
        if visible:
            return visible[0]
        if candidates:
            return candidates[0]
    return None


def _page_roots(window: QWidget) -> list[QWidget]:
    """Widgets that together form the current page.

    A page normally lives entirely inside ``panel_stack.currentWidget()``. Set
    A serial pages are the exception: 页头 / 页签 / 链路条 must span the full
    1240px main column with the rail starting below the link bar, and the
    evidence strip sits across the same width at the bottom. Those three rows
    are hosted outside the panel's splitter pane, so the page also owns the
    chrome/evidence hosts. This only widens *where* the verifier looks; the
    bounds/acceptance thresholds are unchanged.
    """
    roots: list[QWidget] = []
    for attr in ("panel_stack", "module_context_stack"):
        stack = getattr(window, attr, None)
        current = stack.currentWidget() if stack is not None else None
        if current is not None:
            roots.append(current)
    for attr in ("page_chrome_host", "page_evidence_host"):
        host = getattr(window, attr, None)
        if host is not None and host.isVisible():
            roots.append(host)
    return roots


def _parse_rgb(value: str) -> tuple[int, int, int] | None:
    import re

    match = re.search(r"rgba?\((\d+),\s*(\d+),\s*(\d+)", value or "")
    if not match:
        return None
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def _color_delta(left: str, right: str) -> int | None:
    a = _parse_rgb(left)
    b = _parse_rgb(right)
    if a is None or b is None:
        return None
    return max(abs(x - y) for x, y in zip(a, b, strict=True))


def _ssim(gray_a: Image.Image, gray_b: Image.Image) -> float:
    size = (320, 200)
    a = list(gray_a.resize(size, Image.Resampling.BILINEAR).getdata())
    b = list(gray_b.resize(size, Image.Resampling.BILINEAR).getdata())
    n = len(a)
    mu_a = sum(a) / n
    mu_b = sum(b) / n
    var_a = sum((x - mu_a) ** 2 for x in a) / n
    var_b = sum((x - mu_b) ** 2 for x in b) / n
    cov = sum((x - mu_a) * (y - mu_b) for x, y in zip(a, b, strict=True)) / n
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    numerator = (2 * mu_a * mu_b + c1) * (2 * cov + c2)
    denominator = (mu_a**2 + mu_b**2 + c1) * (var_a + var_b + c2)
    return max(0.0, min(1.0, numerator / denominator))


def _compare_images(prod_path: Path, proto_path: Path) -> dict:
    prod = Image.open(prod_path).convert("RGB")
    proto = Image.open(proto_path).convert("RGB")
    if prod.size != proto.size:
        proto = proto.resize(prod.size, Image.Resampling.BICUBIC)
    diff = ImageChops.difference(prod, proto)
    mae = sum(ImageStat.Stat(diff).mean) / 3.0
    ssim = _ssim(prod.convert("L"), proto.convert("L"))
    return {
        "size": list(prod.size),
        "ssim": round(ssim, 5),
        "mae": round(mae, 3),
        "pass": ssim >= 0.90 and mae <= 8.0,
    }


def _build_window(context) -> ProtoLinkMainWindow:
    window = ProtoLinkMainWindow(
        workspace=context.workspace,
        inspector=context.packet_inspector,
        data_tools_service=context.data_tools_service,
        network_tools_service=context.network_tools_service,
        serial_service=context.serial_session_service,
        mqtt_client_service=context.mqtt_client_service,
        mqtt_server_service=context.mqtt_server_service,
        tcp_client_service=context.tcp_client_service,
        tcp_server_service=context.tcp_server_service,
        udp_service=context.udp_service,
        packet_replay_service=context.packet_replay_service,
        register_monitor_service=context.register_monitor_service,
        rule_engine_service=context.rule_engine_service,
        auto_response_runtime_service=context.auto_response_runtime_service,
        script_console_service=context.script_console_service,
        timed_task_service=context.timed_task_service,
        channel_bridge_runtime_service=context.channel_bridge_runtime_service,
    )
    return window


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--page", default="serial_studio")
    parser.add_argument("--state", default="normal")
    parser.add_argument("--theme", default="dark")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    args = parser.parse_args()

    contract_path = CONTRACTS / f"{args.page}.yaml"
    reference_path = REFERENCES / args.page / f"{args.width}x{args.height}.json"
    reference_png = REFERENCES / args.page / f"{args.width}x{args.height}.png"
    for path in (contract_path, reference_path, reference_png):
        if not path.exists():
            raise SystemExit(f"missing prerequisite: {path}")
    contract = yaml.safe_load(contract_path.read_text(encoding="utf-8"))
    reference = json.loads(reference_path.read_text(encoding="utf-8"))
    reference_nodes = {node["node_id"]: node for node in reference["nodes"]}

    app = QApplication.instance() or QApplication([])
    app.setFont(QFont("Microsoft YaHei", 9))
    out_dir = OUT / args.page / args.state
    out_dir.mkdir(parents=True, exist_ok=True)
    fixture_path = FIXTURES / f"{args.page}.{args.state}.json"
    if fixture_path.exists():
        os.environ["PROTOLINK_FIXTURE_PAGE"] = args.page
        os.environ["PROTOLINK_FIXTURE_PATH"] = str(fixture_path)
    context = bootstrap_app_context(out_dir / "_ws", persist_settings=False)
    window = _build_window(context)
    window.set_theme(args.theme)
    window.resize(args.width, args.height)
    window.show()
    window._select_module_by_key(args.page)
    app.processEvents()
    if hasattr(window, "toast"):
        window.toast.dismiss()
    app.processEvents()
    roots = _page_roots(window)

    shot_path = out_dir / f"{args.width}x{args.height}.png"
    window.grab().save(str(shot_path))
    tree = _tree(window)
    (out_dir / "qt-tree.json").write_text(
        json.dumps({"viewport": {"width": window.width(), "height": window.height()}, "widgets": tree},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    regions = []
    mapped = 0
    visible_mapped = 0
    missing = []
    bounds_checked = 0
    bounds_matched = 0
    bound_deltas = []
    type_checked = 0
    type_matched = 0
    color_checked = 0
    color_matched = 0
    for region in contract["regions"]:
        rid = region["id"]
        object_name = region.get("object_name", "")
        node = reference_nodes.get(region["prototype_node"])
        widget = _pick(roots, object_name)
        record = {
            "id": rid,
            "required": region["required"],
            "status": region["status"],
            "object_name": object_name,
            "prototype_node": region["prototype_node"],
            "present": widget is not None,
            "visible": bool(widget.isVisible()) if widget is not None else False,
            "actual": _rect(widget, window) if widget is not None else None,
            "reference": node.get("rect") if node else None,
        }
        if widget is not None:
            mapped += 1
            if widget.isVisible():
                visible_mapped += 1
            if node and node.get("rect") and widget.isVisible():
                actual = record["actual"]
                ref = node["rect"]
                delta = max(
                    abs(float(actual["x"]) - float(ref["x"])),
                    abs(float(actual["y"]) - float(ref["y"])),
                    abs(float(actual["w"]) - float(ref["w"])),
                    abs(float(actual["h"]) - float(ref["h"])),
                )
                record["bounds_delta_px"] = round(delta, 2)
                bound_deltas.append(delta)
                bounds_checked += 1
                if delta <= float(contract["acceptance"]["bounds_px"]):
                    bounds_matched += 1
            if node and node.get("font") and widget.isVisible():
                actual_line = QFontMetrics(widget.font()).height()
                ref_line = float(node["font"].get("lineHeight", "0").replace("px", "") or 0)
                if ref_line:
                    type_checked += 1
                    if abs(actual_line - ref_line) <= 1.5:
                        type_matched += 1
                    record["type"] = {"actual_line_height": actual_line, "reference_line_height": ref_line}
            if node and node.get("background") and widget.isVisible():
                actual_bg = widget.palette().color(QPalette.ColorRole.Window).name()
                delta = _color_delta(actual_bg, node["background"])
                if delta is not None:
                    color_checked += 1
                    if delta <= 3:
                        color_matched += 1
                    record["color"] = {"actual": actual_bg, "reference": node["background"], "max_channel_delta": delta}
        else:
            missing.append(rid)
        regions.append(record)

    required = [region for region in contract["regions"] if region["required"]]
    required_missing = [region["id"] for region in required if region["id"] in missing]
    structure_pass = not required_missing and all(
        region["status"] != "product_gap" for region in required
    )
    structure = {
        "pass": structure_pass,
        "required": len(required),
        "mapped": mapped,
        "visible_mapped": visible_mapped,
        "missing_required": required_missing,
        "product_gaps": [region["id"] for region in required if region["status"] == "product_gap"],
        "regions": regions,
    }

    bounds = {
        "pass": bool(bounds_checked) and bounds_matched == bounds_checked,
        "checked": bounds_checked,
        "matched": bounds_matched,
        "max_delta_px": round(max(bound_deltas), 2) if bound_deltas else None,
        "tolerance_px": contract["acceptance"]["bounds_px"],
    }

    type_dim = {
        "pass": bool(type_checked) and type_matched == type_checked,
        "checked": type_checked,
        "matched": type_matched,
        "note": "line-height proxy; full type-role mapping is U3-04 follow-up",
    }
    color_dim = {
        "pass": bool(color_checked) and color_matched == color_checked,
        "checked": color_checked,
        "matched": color_matched,
        "note": "palette Window vs reference background; token roles are not fully wired",
    }
    icons = {
        "pass": False,
        "status": "not_wired",
        "note": "icon map assertion is not implemented in the red baseline",
    }

    panel = getattr(window, "serial_panel", None)
    state_rows = []
    for state_name in ("normal", "empty"):
        if panel is not None and hasattr(panel, "set_state"):
            panel.set_state(state_name)
            app.processEvents()
            actual = panel.state_overlay.state() if hasattr(panel, "state_overlay") else "unknown"
            state_rows.append({"state": state_name, "endpoint": actual, "ok": actual == state_name})
    states = {
        "pass": False,
        "endpoint_checked": len(state_rows),
        "endpoint_ok": sum(1 for row in state_rows if row["ok"]),
        "rows": state_rows,
        "note": "set_state endpoint only; business reachability remains 0/16 and is not claimed here",
    }

    interaction_checks = []
    for action in contract["actions"]:
        trigger = action["trigger"]
        found = False
        label = ""
        for widget in window.findChildren(QWidget):
            if not widget.isVisible():
                continue
            object_name = widget.objectName()
            text = _text(widget)
            if object_name and object_name in trigger:
                found = True
                label = object_name
                break
            if text and text in trigger:
                found = True
                label = text
                break
        interaction_checks.append(
            {"action": action["id"], "trigger": trigger, "found": found, "control": label}
        )
    interactions = {
        "pass": all(row["found"] for row in interaction_checks),
        "checked": len(interaction_checks),
        "found": sum(1 for row in interaction_checks if row["found"]),
        "rows": interaction_checks,
    }

    a11y_rows = []
    for region in regions:
        if not region["visible"]:
            continue
        widget = _pick(roots, region["object_name"])
        if widget is None:
            continue
        a11y_rows.append(
            {
                "region": region["id"],
                "min_size_ok": widget.minimumWidth() >= 16 and widget.minimumHeight() >= 16,
                "focus_policy": int(widget.focusPolicy()),
                "accessible_name": widget.accessibleName(),
            }
        )
    a11y = {
        "pass": bool(a11y_rows) and all(row["min_size_ok"] for row in a11y_rows),
        "checked": len(a11y_rows),
        "named": sum(1 for row in a11y_rows if row["accessible_name"]),
        "rows": a11y_rows,
        "note": "minimum hit size only; focus chain is not yet asserted",
    }

    screenshot = _compare_images(shot_path, reference_png)
    screenshot["shot"] = str(shot_path.relative_to(ROOT)).replace("\\", "/")
    screenshot["reference"] = str(reference_png.relative_to(ROOT)).replace("\\", "/")

    dimensions = {
        "structure": structure,
        "bounds": bounds,
        "type": type_dim,
        "color": color_dim,
        "icons": icons,
        "states": states,
        "interactions": interactions,
        "a11y": a11y,
        "screenshot": screenshot,
    }
    gate = all(item.get("pass") is True for item in dimensions.values())
    report = {
        "schema": "protolink.alignment-report/v1",
        "page": args.page,
        "state": args.state,
        "theme": args.theme,
        "viewport": {"width": window.width(), "height": window.height()},
        "generated_at": datetime.now(UTC).isoformat(),
        "verdict": "pass" if gate else "red_baseline",
        "gate": "pass" if gate else "fail",
        "contract": str(contract_path.relative_to(ROOT)).replace("\\", "/"),
        "contract_sha256": _sha(contract_path),
        "reference_sha256": reference.get("sha256"),
        "fixture_sha256": (
            json.loads((FIXTURES / f"{args.page}.normal.json").read_text(encoding="utf-8")).get("sha256")
            if (FIXTURES / f"{args.page}.normal.json").exists()
            else None
        ),
        "dimensions": dimensions,
    }
    report_path = out_dir / f"{args.width}x{args.height}.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"alignment: {report_path.relative_to(ROOT)}")
    print(f"verdict:   {report['verdict']} gate={report['gate']}")
    for name, item in dimensions.items():
        print(f"  {name:12s} pass={item.get('pass')} {item.get('note', '')}")
    print(f"  structure  required={structure['required']} mapped={mapped} missing={required_missing}")
    print(f"  bounds     {bounds_matched}/{bounds_checked} max_delta={bounds['max_delta_px']}px")
    print(f"  screenshot ssim={screenshot['ssim']} mae={screenshot['mae']}")

    window.close()
    for service in (
        context.serial_session_service,
        context.mqtt_client_service,
        context.mqtt_server_service,
        context.tcp_client_service,
        context.tcp_server_service,
        context.udp_service,
        context.packet_replay_service,
        context.timed_task_service,
        context.channel_bridge_runtime_service,
    ):
        service.shutdown()
    app.processEvents()
    return 0 if gate else 1


if __name__ == "__main__":
    raise SystemExit(main())
