"""Build a page-level visual repair queue from the pixel comparison report.

This turns the 0/16 pixel failure into an ordered, evidence-backed queue. It
does not change any gate status: every item stays ``OPEN`` until a later
measurement actually passes. Each item carries the worst measured pair and a
three-panel diff image (production / prototype / difference).

Run:
    .\\.venv\\Scripts\\python.exe scripts\\build_visual_repair_queue.py
"""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "dist" / "verify" / "pixel" / "summary.json"
UI_REGISTRY = ROOT / "registry" / "ui-registry.json"
OUT = ROOT / "dist" / "verify" / "pixel" / "repair-queue.json"
DOC = ROOT / "dist" / "governance" / "views" / "visual-repair-queue.md"
IMAGE_DIR = ROOT / "dist" / "verify" / "pixel" / "repair"

ACTIONS = {
    "dashboard": "先统一生产/原型演示 fixture（同一份 dashboard 快照），再按差异图逐卡对齐；当前空态 vs 填充态是首要差异。",
    "serial_studio": "先对齐页头/主区/右栏几何，再补同一组会话 fixture；真机证据另列。",
    "event_waveform": "先对齐波形画布高度、轨道/阈值线/图例，再补 capture 索引。",
    "automation_rules": "先对齐三栏比例和运行日志区，再补规则动作证据。",
    "script_console": "先对齐模板栏/编辑器/输出区，再补确定性回放证据。",
    "packet_inspector": "先对齐报文表列宽/详情面板/证据条，再补 capture 生命周期证据。",
    "register_monitor": "先对齐寄存器表与写入区，再补真实设备映射证据。",
}
DEFAULT_ACTION = "先按差异图定位壳层与主区位移/字号/间距，再换同一 fixture 复测。"


def _make_diff(production: Path, prototype: Path, output: Path) -> None:
    prod = Image.open(production).convert("RGB")
    proto = Image.open(prototype).convert("RGB")
    if proto.size != prod.size:
        proto = proto.resize(prod.size, Image.Resampling.BICUBIC)
    diff = ImageChops.difference(prod, proto).point(lambda value: min(255, value * 3))
    gap = 8
    canvas = Image.new("RGB", (prod.width * 3 + gap * 2, prod.height), (18, 18, 18))
    for index, image in enumerate((prod, proto, diff)):
        canvas.paste(image, (index * (prod.width + gap), 0))
    draw = ImageDraw.Draw(canvas)
    for index, label in enumerate(("PRODUCTION", "PROTOTYPE", "DIFF x3")):
        draw.text((index * (prod.width + gap) + 8, 8), label, fill=(255, 220, 120))
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output)


def build() -> dict:
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    ui = json.loads(UI_REGISTRY.read_text(encoding="utf-8"))
    page_meta = {
        str(page.get("page_key")): page
        for page in ui.get("pages", [])
    }
    records = summary.get("records", [])
    by_page: dict[str, list[dict]] = {}
    for record in records:
        by_page.setdefault(str(record.get("page")), []).append(record)

    candidates: list[dict] = []
    for page_key, items in by_page.items():
        # Worst measured pair = lowest SSIM, then highest MAE.
        worst = sorted(items, key=lambda item: (float(item["ssim"]), -float(item["mae"])))[0]
        gap = max(0.0, 0.90 - float(worst["ssim"])) + max(0.0, float(worst["mae"]) - 8.0) / 100.0
        production = ROOT / str(worst["shots"]["production"])
        prototype = ROOT / str(worst["shots"]["prototype"])
        diff_name = f"{page_key}-{worst['theme']}-{worst['size']}-diff.png"
        diff_path = IMAGE_DIR / diff_name
        if production.exists() and prototype.exists():
            _make_diff(production, prototype, diff_path)
        meta = page_meta.get(page_key, {})
        candidates.append(
            {
                "page_key": page_key,
                "ui_page_id": meta.get("ui_page_id"),
                "name": meta.get("page_name") or meta.get("name") or page_key,
                "gap": round(gap, 5),
                "worst_pair": {
                    "theme": worst["theme"],
                    "size": worst["size"],
                    "ssim": worst["ssim"],
                    "mae": worst["mae"],
                    "changed_ratio": worst.get("changed_ratio"),
                    "score": worst.get("score"),
                },
                "shots": worst["shots"],
                "diff_image": str(diff_path.relative_to(ROOT)).replace("\\", "/")
                if diff_path.exists()
                else None,
                "action": ACTIONS.get(page_key, DEFAULT_ACTION),
                "status": "OPEN",
            }
        )

    candidates.sort(key=lambda item: (-item["gap"], item["page_key"]))
    for index, item in enumerate(candidates, start=1):
        item["sequence"] = index
        item["priority"] = "P0" if index <= 4 else "P1" if index <= 10 else "P2"

    report = {
        "schema_version": "protolink-visual-repair-queue-v1",
        "generated_at": datetime.now(UTC).isoformat(),
        "source_summary": str(SUMMARY.relative_to(ROOT)).replace("\\", "/"),
        "acceptance": summary.get("acceptance", {"ssim_min": 0.90, "mae_max": 8.0}),
        "summary": {
            "pages": len(candidates),
            "open": len(candidates),
            "resolved": 0,
            "p0": sum(1 for item in candidates if item["priority"] == "P0"),
            "p1": sum(1 for item in candidates if item["priority"] == "P1"),
            "p2": sum(1 for item in candidates if item["priority"] == "P2"),
        },
        "queue": candidates,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text(_markdown(report), encoding="utf-8")
    return report


def _markdown(report: dict) -> str:
    lines = [
        "# 视觉修复队列",
        "",
        "> 由 `scripts/build_visual_repair_queue.py` 从像素测量结果生成。队列项全部为 `OPEN`，不因建队列而改变门禁。",
        "> 验收阈值：SSIM ≥ 0.90 且 MAE ≤ 8.0；没有同数据、同主题、同尺寸就不算通过。",
        "",
        "| 顺序 | 优先级 | 页面 | 最差对 | SSIM | MAE | 差异图 | 下一步 |",
        "|---:|---|---|---|---:|---:|---|---|",
    ]
    for item in report["queue"]:
        pair = item["worst_pair"]
        lines.append(
            f"| {item['sequence']} | {item['priority']} | {item['name']}（`{item['page_key']}`） | "
            f"{pair['theme']}/{pair['size']} | {pair['ssim']} | {pair['mae']} | "
            f"`{item['diff_image']}` | {item['action']} |"
        )
    lines += [
        "",
        f"汇总：{report['summary']['pages']} 页，全部 `OPEN`；P0 {report['summary']['p0']} 页、P1 {report['summary']['p1']} 页、P2 {report['summary']['p2']} 页。",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    report = build()
    print(
        f"visual repair queue: {report['summary']['pages']} pages, "
        f"p0={report['summary']['p0']} p1={report['summary']['p1']} p2={report['summary']['p2']}"
    )
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(f"wrote {DOC.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
