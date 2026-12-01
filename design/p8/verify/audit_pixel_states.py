"""State-matched pixel diff: production state shots vs prototype state shots.

The normal-state comparison in ``audit_pixel_diff.py`` is still dominated by
data fixtures (production workspace is empty, prototype normal shots carry demo
data). This audit compares the same page *and the same state*, so empty /
loading / waiting / error / fault are like-for-like; normal remains the
data-fixture gate and is reported separately.

Run:  .\\.venv\\Scripts\\python.exe design/p8/verify/audit_pixel_states.py
"""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from audit_pixel_diff import ACCEPT_MAE, ACCEPT_SSIM, PAGES, ROOT, _compare

PROD = ROOT / "design" / "p8" / "verify" / "states"
PROTO = ROOT / "design" / "p8" / "verify" / "proto-states"
OUT = ROOT / "design" / "p8" / "verify" / "pixel"
STATES = ("normal", "empty", "loading", "waiting", "error", "fault")


def main() -> int:
    records: list[dict[str, object]] = []
    missing: list[str] = []
    for key in PAGES:
        for state in STATES:
            prod_path = PROD / f"{key}-{state}.png"
            proto_path = PROTO / f"{key}-{state}.png"
            name = f"{key}-{state}"
            if not prod_path.exists() or not proto_path.exists():
                missing.append(
                    f"{name}: prod={prod_path.exists()} proto={proto_path.exists()}"
                )
                continue
            records.append(
                {
                    "page": key,
                    "state": state,
                    **_compare(prod_path, proto_path),
                }
            )

    by_page: dict[str, dict[str, object]] = {}
    for key in PAGES:
        items = [r for r in records if r["page"] == key]
        if not items:
            continue
        non_normal = [r for r in items if r["state"] != "normal"]
        by_page[key] = {
            "states": len(items),
            "mean_score": round(sum(float(r["score"]) for r in items) / len(items), 2),
            "mean_ssim": round(sum(float(r["ssim"]) for r in items) / len(items), 5),
            "mean_mae": round(sum(float(r["mae"]) for r in items) / len(items), 3),
            "passed_states": sum(1 for r in items if r["pixel_pass"]),
            "non_normal_mean_ssim": round(
                sum(float(r["ssim"]) for r in non_normal) / max(1, len(non_normal)), 5
            ),
            "non_normal_passed": sum(1 for r in non_normal if r["pixel_pass"]),
        }

    by_state: dict[str, dict[str, object]] = {}
    for state in STATES:
        items = [r for r in records if r["state"] == state]
        by_state[state] = {
            "shots": len(items),
            "mean_score": round(sum(float(r["score"]) for r in items) / max(1, len(items)), 2),
            "mean_ssim": round(sum(float(r["ssim"]) for r in items) / max(1, len(items)), 5),
            "mean_mae": round(sum(float(r["mae"]) for r in items) / max(1, len(items)), 3),
            "pixel_passed": sum(1 for r in items if r["pixel_pass"]),
        }

    summary = {
        "generated_at": datetime.now(UTC).isoformat(),
        "pages": len(PAGES),
        "states": len(STATES),
        "expected_pairs": len(PAGES) * len(STATES),
        "compared_pairs": len(records),
        "missing": missing,
        "acceptance": {"ssim_min": ACCEPT_SSIM, "mae_max": ACCEPT_MAE},
        "pixel_passed_pairs": sum(1 for r in records if r["pixel_pass"]),
        "non_normal_compared": sum(1 for r in records if r["state"] != "normal"),
        "non_normal_passed": sum(
            1 for r in records if r["state"] != "normal" and r["pixel_pass"]
        ),
        "mean_score": round(
            sum(float(r["score"]) for r in records) / max(1, len(records)), 2
        ),
        "mean_ssim": round(
            sum(float(r["ssim"]) for r in records) / max(1, len(records)), 5
        ),
        "mean_mae": round(
            sum(float(r["mae"]) for r in records) / max(1, len(records)), 3
        ),
        "by_state": by_state,
        "by_page": by_page,
        "records": records,
    }
    (OUT / "state_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(
        f"state pixel diff: {len(records)}/{summary['expected_pairs']} pairs, "
        f"passed={summary['pixel_passed_pairs']}, "
        f"non_normal={summary['non_normal_passed']}/{summary['non_normal_compared']}, "
        f"mean_ssim={summary['mean_ssim']}, mean_mae={summary['mean_mae']}"
    )
    for state, value in by_state.items():
        print(
            f"  {state:9s} score={value['mean_score']:5.1f} "
            f"ssim={value['mean_ssim']:.4f} mae={value['mean_mae']:.2f} "
            f"pass={value['pixel_passed']}/{value['shots']}"
        )
    if missing:
        print(f"  MISSING {len(missing)}")
        for item in missing[:10]:
            print(f"    {item}")
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
