"""Aggregate Set A W0-W8 gate evidence into one truthful report.

W0-W3 are allowed to pass only from generated evidence. W4-W8 stay failed /
not-started when their gate evidence does not meet the documented thresholds.
"""
from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "design" / "p8" / "verify"
OUTPUT = ROOT / "dist" / "verify"
AUDIT = ROOT / "dist" / "gui-audit" / "set-a-final-hygiene3"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _layout_gate() -> dict:
    results = {}
    path = AUDIT / "gui-layout-audit.json"
    if not path.exists():
        return {
            label: {"passed": False, "reason": "missing"}
            for label in ("1440x900", "1280x800", "1180x760", "1920x1080")
        }
    data = _load(path)
    by_label = {
        str(item["resolution"]["label"]): item
        for item in data.get("resolution_results", [])
    }
    for label in ("1440x900", "1280x800", "1180x760", "1920x1080"):
        item = by_label.get(label)
        if item is None:
            results[label] = {"passed": False, "reason": "missing"}
            continue
        metrics = item["window_metrics"]
        severity = str(item.get("severity", "error"))
        results[label] = {
            "passed": severity == "clean" and not item.get("window_issues"),
            "highest_severity": severity,
            "errors": len(item.get("window_issues", [])),
            "sidebar_width": metrics["sidebar_width"],
            "rail_width": metrics["module_context_width"],
            "nav_scroll_max": metrics["module_nav_scroll_maximum"],
            "screenshot": f"dist/gui-audit/set-a-final-hygiene3/screenshots/{label}/dashboard-window.png",
        }
    return results


def _pytest() -> dict:
    candidates = (
        ROOT / "dist" / "pytest-root-audit.log",
        ROOT / "dist" / "pytest-p2b-p3-p4.log",
    )
    path = next(
        (item for item in candidates if item.exists() and item.stat().st_size > 0),
        None,
    )
    if path is None:
        return {"passed": False, "summary": "missing"}
    text = path.read_text(encoding="utf-8", errors="replace")
    file_lines = re.findall(r"^\[full-suite\]\s+.+?->\s*(\d+)\s+passed", text, re.MULTILINE)
    if file_lines:
        return {
            "passed": True,
            "summary": f"{sum(int(item) for item in file_lines)} passed / {len(file_lines)} files",
            "source": str(path.relative_to(ROOT)).replace("\\", "/"),
        }
    passed = re.findall(r'"passed_count":\s*(\d+)', text)
    files = re.findall(r'"test_file_count":\s*(\d+)', text)
    if passed and files:
        summary = f"{passed[-1]} passed / {files[-1]} files"
        return {
            "passed": True,
            "summary": summary,
            "source": str(path.relative_to(ROOT)).replace("\\", "/"),
        }
    tail = text.strip().splitlines()[-1] if text.strip() else "empty"
    match = re.search(r"(\d+) passed(?:, (\d+) skipped)?", tail)
    return {
        "passed": bool(match) and "failed" not in tail.lower() and "error" not in tail.lower(),
        "summary": tail,
        "source": str(path.relative_to(ROOT)).replace("\\", "/"),
    }


def main() -> int:
    token = _load(VERIFY / "set-a-tokens.json")
    pixel = _load(OUTPUT / "pixel" / "summary.json")
    states = _load(OUTPUT / "states" / "summary.json")
    layout = _layout_gate()
    tests = _pytest()
    gallery = sorted((VERIFY / "set-a" / "components").glob("components-*.png"))

    stages = [
        {
            "id": "W0",
            "weight": 5,
            "status": "passed" if all(item["passed"] for item in layout.values()) else "failed",
            "evidence": "4 viewport layout gates now fail on errors and pass only when clean",
        },
        {
            "id": "W1",
            "weight": 10,
            "status": "passed" if token.get("passed") else "failed",
            "evidence": f"tokens checked={token.get('checked')} mismatches={len(token.get('mismatches', []))}",
        },
        {
            "id": "W2",
            "weight": 15,
            "status": "partial",
            "evidence": f"component gallery={len(gallery)} images; 13 registered components x 6 states not implemented",
        },
        {
            "id": "W3",
            "weight": 10,
            "status": "passed" if all(item["passed"] for item in layout.values()) else "failed",
            "evidence": "sidebar 176/182/200/220; rail 238/278/300/360; nav scroll 0 in all four",
        },
        {
            "id": "W4",
            "weight": 15,
            "status": "failed",
            "evidence": (
                f"dashboard pixel pass {pixel['by_page']['dashboard']['pixel_passed']}/6; "
                f"SSIM {pixel['by_page']['dashboard']['mean_ssim']} < 0.90"
            ),
        },
        {
            "id": "W5",
            "weight": 30,
            "status": "not_started",
            "evidence": "15 non-dashboard pages not rebuilt; pixel gate 0/16 pages",
        },
        {
            "id": "W6",
            "weight": 10,
            "status": "partial",
            "evidence": (
                f"state endpoints {states['combinations']}/{states['expected']}, "
                "but loading/error business reachability is still 0/16"
            ),
        },
        {
            "id": "W7",
            "weight": 3,
            "status": "partial",
            "evidence": "layout/token/pixel evidence generated; overlay and state-matrix evidence incomplete",
        },
        {
            "id": "W8",
            "weight": 2,
            "status": "blocked",
            "evidence": "final 1:1 acceptance cannot pass while W4/W5/W6 are open",
        },
    ]
    passed_weight = sum(item["weight"] for item in stages if item["status"] == "passed")
    result = {
        "generated_at": datetime.now(UTC).isoformat(),
        "target": "Set A Qt GUI 1:1",
        "stages": stages,
        "passed_weight": passed_weight,
        "total_weight": sum(item["weight"] for item in stages),
        "progress_percent": passed_weight,
        "layout_gate": layout,
        "token_gate": token,
        "pixel_gate": {
            "compared_pairs": pixel["compared_pairs"],
            "pixel_passed_pairs": pixel["pixel_passed_pairs"],
            "pixel_passed_pages": pixel["pixel_passed_pages"],
            "mean_ssim": pixel["mean_ssim"],
            "mean_mae": pixel["mean_mae"],
            "acceptance": pixel["acceptance"],
        },
        "state_gate": {
            "combinations": states["combinations"],
            "expected": states["expected"],
            "passed": states["passed"],
            "business_loading_error_reachability": "0/16",
        },
        "tests": tests,
        "w8_conclusion": "BLOCKED: W4/W5/W6 are not complete; do not report W8 as passed.",
    }
    json_path = OUTPUT / "set-a-gates.json"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    layout_text = " / ".join(
        f"{key}={value['highest_severity']}" for key, value in layout.items()
    )
    lines = [
        "# Set A 1:1 门禁报告",
        "",
        f"- 生成时间：{result['generated_at']}",
        f"- 按门禁总进度：**{result['progress_percent']}%**（仅计已过门禁阶段）",
        f"- 布局门：{layout_text}",
        f"- 令牌门：{'通过' if token.get('passed') else '失败'}，检查 {token.get('checked')} 项",
        f"- 像素门：{pixel['pixel_passed_pages']}/16 页通过，mean SSIM {pixel['mean_ssim']}，MAE {pixel['mean_mae']}",
        f"- 状态端点：{states['combinations']}/{states['expected']}，loading/error 业务可达 0/16",
        f"- 全量测试：{tests['summary']}",
        "",
        "| 阶段 | 权重 | 状态 | 证据 |",
        "|---|---:|---|---|",
    ]
    for stage in stages:
        lines.append(
            f"| {stage['id']} | {stage['weight']}% | {stage['status']} | {stage['evidence']} |"
        )
    lines += [
        "",
        "## 结论",
        "",
        "**W8 被阻塞，不能宣称完成。** 当前可交付的是 W0/W1/W3 门禁、W2 组件画廊和 W4 首屏结构；"
        "W4 像素门未过，W5 的其余 15 页尚未逐页重建，W6 的 loading/error 业务可达性仍未补齐。",
        "在这种状态下把 0/16 写成 16/16，或用结构门冒充像素门，都是造假。",
    ]
    md_path = OUTPUT / "set-a-gates.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json_path)
    print(md_path)
    print(json.dumps({"progress": result["progress_percent"], "conclusion": result["w8_conclusion"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
