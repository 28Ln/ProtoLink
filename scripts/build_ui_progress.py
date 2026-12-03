"""Build the 16-page × W0–W8 UI progress matrix.

The stage statuses come from the single status entry (``docs/STATUS.md``); page
identity comes from ``registry/ui-registry.json``. W4 applies only to the
dashboard pilot and W5 to the other 15 pages, so those two cells are ``N/A``
where the stage is not the page's gate. This is a status mirror, not a new
acceptance definition.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\build_ui_progress.py
"""
from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUS = ROOT / "docs" / "STATUS.md"
UI_REGISTRY = ROOT / "registry" / "ui-registry.json"
OUT = ROOT / "registry" / "ui-progress-registry.json"
MARKDOWN = ROOT / "dist" / "governance" / "views" / "ui-progress-matrix.md"
STAGE_RE = re.compile(r"^\|\s*(W\d)\s+([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\w+)\s*\|\s*(.*?)\s*\|$")
STAGE_LABELS = {
    "W0": "基线/布局",
    "W1": "设计令牌",
    "W2": "组件状态矩阵",
    "W3": "壳层几何",
    "W4": "Dashboard 像素",
    "W5": "其余 15 页像素",
    "W6": "状态可达性",
    "W7": "证据",
    "W8": "最终验收",
}
STATUS_SHORT = {
    "PASS": "PASS",
    "PARTIAL": "PART",
    "FAILED": "FAIL",
    "NOT_STARTED": "TODO",
    "BLOCKED": "BLOCK",
    "N/A": "—",
}


def _stage_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for line in STATUS.read_text(encoding="utf-8").splitlines():
        match = STAGE_RE.match(line)
        if not match:
            continue
        stage_id, label, weight, status, evidence = match.groups()
        normalized = {
            "passed": "PASS",
            "failed": "FAIL",
            "partial": "PARTIAL",
            "not_started": "NOT_STARTED",
            "blocked": "BLOCKED",
        }.get(status.lower(), status.upper())
        rows.append(
            {
                "id": stage_id,
                "label": label.strip(),
                "weight": int(weight),
                "status": normalized,
                "evidence": evidence.strip(),
            }
        )
    if [row["id"] for row in rows] != [f"W{i}" for i in range(9)]:
        raise SystemExit(f"expected W0..W8 rows in {STATUS}, got {[row['id'] for row in rows]}")
    return rows


def _page_status(stage_id: str, page_key: str, stage_status: str) -> str:
    if stage_id == "W4" and page_key != "dashboard":
        return "N/A"
    if stage_id == "W5" and page_key == "dashboard":
        return "N/A"
    return stage_status


def build() -> dict:
    stages = _stage_rows()
    ui = json.loads(UI_REGISTRY.read_text(encoding="utf-8"))
    pages = ui.get("pages", [])
    matrix: list[dict[str, object]] = []
    for page in pages:
        page_key = str(page.get("page_key"))
        cells: dict[str, str] = {}
        for stage in stages:
            cells[str(stage["id"])] = _page_status(str(stage["id"]), page_key, str(stage["status"]))
        applicable = [value for value in cells.values() if value != "N/A"]
        matrix.append(
            {
                "page_key": page_key,
                "ui_page_id": page.get("ui_page_id"),
                "name": page.get("page_name") or page.get("name"),
                "stages": cells,
                "applicable": len(applicable),
                "passed": sum(1 for value in applicable if value == "PASS"),
                "visual_status": page.get("visual_status"),
            }
        )

    report = {
        "schema_version": "protolink-ui-progress-registry-v1",
        "project_id": "PRJ-PROTOLINK-001",
        "generated_at": datetime.now(UTC).isoformat(),
        "source_status": "docs/STATUS.md",
        "source_pages": "registry/ui-registry.json",
        "stage_order": [stage["id"] for stage in stages],
        "stages": stages,
        "pages": matrix,
        "summary": {
            "pages": len(matrix),
            "stages": len(stages),
            "pages_all_applicable_passed": sum(
                1 for row in matrix if row["passed"] == row["applicable"]
            ),
            "pages_with_visual_fail": sum(
                1 for row in matrix if row.get("visual_status") == "FAIL"
            ),
            "stage_status": {str(stage["id"]): stage["status"] for stage in stages},
        },
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    MARKDOWN.parent.mkdir(parents=True, exist_ok=True)
    MARKDOWN.write_text(_markdown(report), encoding="utf-8")
    return report


def _markdown(report: dict) -> str:
    stages = report["stages"]
    header = "| 页面 | " + " | ".join(f"{stage['id']} {STAGE_LABELS[stage['id']]}" for stage in stages) + " |"
    separator = "|---|" + "|".join("---:" for _ in stages) + "|"
    lines = [
        "# UI 进度矩阵（16 页 × W0–W8）",
        "",
        "> 本文件由 `scripts/build_ui_progress.py` 从 `docs/STATUS.md` 与 `registry/ui-registry.json` 生成，是状态镜像，不是第二套验收口径。",
        "> W4 只对 Dashboard 生效，W5 只对其余 15 页生效；不适用项写 `—`。",
        "",
        header,
        separator,
    ]
    for page in report["pages"]:
        cells = [STATUS_SHORT.get(page["stages"][stage["id"]], page["stages"][stage["id"]]) for stage in stages]
        lines.append(f"| {page['name']}（`{page['page_key']}`） | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## 状态口径",
        "",
        "| 缩写 | 含义 |",
        "|---|---|",
        "| PASS | 阶段门禁通过 |",
        "| PART | 部分完成，证据未闭环 |",
        "| FAIL | 门禁失败 |",
        "| TODO | 未开始 |",
        "| BLOCK | 被上游阻塞 |",
        "| — | 该阶段不适用于此页 |",
        "",
        f"本轮汇总：{report['summary']['pages']} 页，{report['summary']['stages']} 个阶段；全阶段通过的页面 **{report['summary']['pages_all_applicable_passed']}/{report['summary']['pages']}**。",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    report = build()
    print(
        "ui progress: "
        f"pages={report['summary']['pages']} stages={report['summary']['stages']} "
        f"pages_all_applicable_passed={report['summary']['pages_all_applicable_passed']}"
    )
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(f"wrote {MARKDOWN.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
