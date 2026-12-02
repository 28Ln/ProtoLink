"""Compute the strict 20-item prototype coverage from the screenshot manifest.

The denominator is not invented here: it is read from
``design/p8/prototype-coverage.json``, which mirrors
``design/p8/PROTOTYPE-COVERAGE-SPEC.md``. A screenshot counts only when it is
both registered in ``design/p8/set-a/shots/manifest.json`` and present on disk.

Run:
    .\\.venv\\Scripts\\python.exe scripts\\prototype_coverage.py
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFINITION_PATH = "design/p8/prototype-coverage.json"
PAGES_PATH = "src/protolink/ui/assets/set-a/pages.json"
MANIFEST_PATH = "design/p8/set-a/shots/manifest.json"
SHOTS_DIR = "design/p8/set-a/shots"
REPORT_PATH = "dist/governance/prototype-coverage.json"


def load_json(relative: str, root: Path = ROOT) -> Any:
    return json.loads((root / relative).read_text(encoding="utf-8"))


def expand_items(definition: dict[str, Any]) -> list[dict[str, str]]:
    """Expand the compact matrix into the exact 20 per-page items."""
    items: list[dict[str, str]] = []
    for group in definition.get("item_matrix", []):
        state = str(group["state"])
        for viewport in group.get("viewports", []):
            for theme in group.get("themes", []):
                items.append(
                    {
                        "id": f"{state}-{theme}-{viewport}",
                        "state": state,
                        "theme": str(theme),
                        "viewport": str(viewport),
                    }
                )
    expected = int(definition.get("items_per_page", 20))
    if len(items) != expected:
        raise ValueError(f"coverage matrix must expand to {expected} items, got {len(items)}")
    return items


def expected_filename(page_key: str, item: dict[str, str]) -> str:
    """Return the canonical screenshot filename for one coverage item."""
    if item["state"] == "normal":
        return f"{page_key}-{item['theme']}-{item['viewport']}.png"
    return f"{page_key}-{item['state']}-{item['theme']}-{item['viewport']}.png"


def _evaluate_pages(
    page_keys: list[str],
    items: list[dict[str, str]],
    manifest_files: set[str],
    root: Path,
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for page_key in page_keys:
        covered: list[dict[str, str]] = []
        missing: list[dict[str, str]] = []
        for item in items:
            filename = expected_filename(page_key, item)
            exists = filename in manifest_files and (root / SHOTS_DIR / filename).is_file()
            (covered if exists else missing).append(item)
        results.append(
            {
                "page_key": page_key,
                "covered": len(covered),
                "expected": len(items),
                "ratio": round(len(covered) / len(items), 4) if items else 0.0,
                "covered_items": [item["id"] for item in covered],
                "missing_items": [item["id"] for item in missing],
                "missing_files": [expected_filename(page_key, item) for item in missing],
            }
        )
    return results


def compute_coverage(root: Path = ROOT) -> dict[str, Any]:
    definition = load_json(DEFINITION_PATH, root)
    pages = load_json(PAGES_PATH, root)
    manifest = load_json(MANIFEST_PATH, root)
    items = expand_items(definition)

    page_keys = [str(page["key"]) for page in pages]
    excluded = {str(item["page_key"]) for item in definition.get("excluded_from_product_denominator", [])}
    excluded = excluded.intersection(page_keys)
    product_pages = [key for key in page_keys if key not in excluded]
    excluded_pages = [key for key in page_keys if key in excluded]

    manifest_files = {str(item.get("file")) for item in manifest.get("items", [])}
    product_results = _evaluate_pages(product_pages, items, manifest_files, root)
    excluded_results = _evaluate_pages(excluded_pages, items, manifest_files, root)

    expected_total = len(product_pages) * len(items)
    covered_total = sum(page["covered"] for page in product_results)
    by_state: dict[str, dict[str, int]] = {}
    for item in items:
        state = item["state"]
        by_state.setdefault(state, {"covered": 0, "expected": 0})
        by_state[state]["expected"] += len(product_pages)
    for page in product_results:
        for item_id in page["covered_items"]:
            by_state[item_id.split("-", 1)[0]]["covered"] += 1

    return {
        "schema_version": "protolink-prototype-coverage-report-v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_definition": DEFINITION_PATH,
        "source_manifest": MANIFEST_PATH,
        "product_pages": len(product_pages),
        "items_per_page": len(items),
        "expected_total": expected_total,
        "covered_total": covered_total,
        "coverage_ratio": round(covered_total / expected_total, 4) if expected_total else 0.0,
        "pages": product_results,
        "excluded_pages": excluded_results,
        "by_state": by_state,
        "notes": list(definition.get("notes", [])),
    }


def write_report(report: dict[str, Any], root: Path = ROOT) -> Path:
    target = root / REPORT_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


def main() -> int:
    report = compute_coverage()
    target = write_report(report)
    excluded = ", ".join(
        f"{page['page_key']}={page['covered']}/{page['expected']}" for page in report["excluded_pages"]
    )
    print(
        f"product={report['covered_total']}/{report['expected_total']} "
        f"({report['coverage_ratio'] * 100:.2f}%)"
    )
    if excluded:
        print(f"excluded={excluded}")
    print(f"report={target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
