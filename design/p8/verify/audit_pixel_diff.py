"""Compare every production page shot with the matching Set A prototype shot.

This is a *measurement* tool, not a pass-by-assertion tool. It reports:

* exact RGB MAE over the full window;
* changed-pixel ratio (luminance delta > 16);
* edge MAE (Sobel-like FIND_EDGES) as a layout-density proxy;
* global SSIM on a 320x200 grayscale downsample;
* a documented composite score in 0..100.

Acceptance is deliberately strict: SSIM >= 0.90 and MAE <= 8. A page can be
structurally close while still failing the pixel gate; the JSON keeps both.

Run:
  .\\.venv\\Scripts\\python.exe design/p8/verify/audit_pixel_diff.py
"""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageStat

ROOT = Path(__file__).resolve().parents[3]
PROD = ROOT / "design" / "p8" / "verify" / "pages"
PROTO = ROOT / "design" / "p8" / "set-a" / "shots"
OUT = ROOT / "design" / "p8" / "verify" / "pixel"

PAGES = (
    "dashboard",
    "serial_studio",
    "modbus_rtu_lab",
    "modbus_tcp_lab",
    "mqtt_client",
    "mqtt_server",
    "tcp_client",
    "tcp_server",
    "udp_lab",
    "packet_inspector",
    "register_monitor",
    "automation_rules",
    "script_console",
    "event_waveform",
    "data_tools",
    "network_tools",
)
SIZES = {"1440x900": 1440, "1280x800": 1280, "1180x760": 1180}
ACCEPT_SSIM = 0.90
ACCEPT_MAE = 8.0


def _ssim(gray_a: Image.Image, gray_b: Image.Image) -> float:
    """Global SSIM on a fixed downsample; fast and deterministic."""
    size = (320, 200)
    a = list(gray_a.resize(size, Image.Resampling.BILINEAR).getdata())
    b = list(gray_b.resize(size, Image.Resampling.BILINEAR).getdata())
    n = len(a)
    if n == 0:
        return 0.0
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


def _compare(prod_path: Path, proto_path: Path) -> dict[str, object]:
    prod = Image.open(prod_path).convert("RGB")
    proto = Image.open(proto_path).convert("RGB")
    if prod.size != proto.size:
        proto = proto.resize(prod.size, Image.Resampling.BICUBIC)

    diff = ImageChops.difference(prod, proto)
    stat = ImageStat.Stat(diff)
    mae = sum(stat.mean) / 3.0

    # changed ratio uses luminance delta > 16 as a stable "visible" threshold.
    mask = diff.convert("L").point(lambda value: 255 if value > 16 else 0)
    changed = mask.histogram()[255] / float(prod.width * prod.height)

    edge_prod = prod.convert("L").filter(ImageFilter.FIND_EDGES)
    edge_proto = proto.convert("L").filter(ImageFilter.FIND_EDGES)
    edge_mae = ImageStat.Stat(ImageChops.difference(edge_prod, edge_proto)).mean[0]

    ssim = _ssim(prod.convert("L"), proto.convert("L"))
    pixel_score = max(0.0, 100.0 * (1.0 - mae / 32.0))
    edge_score = max(0.0, 100.0 * (1.0 - edge_mae / 64.0))
    structure_score = ssim * 100.0
    score = round(0.4 * structure_score + 0.3 * pixel_score + 0.3 * edge_score, 1)

    return {
        "size_px": [prod.width, prod.height],
        "mae": round(mae, 3),
        "changed_ratio": round(changed, 5),
        "edge_mae": round(edge_mae, 3),
        "ssim": round(ssim, 5),
        "score": score,
        "pixel_pass": ssim >= ACCEPT_SSIM and mae <= ACCEPT_MAE,
        "shots": {
            "production": str(prod_path.relative_to(ROOT)).replace("\\", "/"),
            "prototype": str(proto_path.relative_to(ROOT)).replace("\\", "/"),
        },
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, object]] = []
    missing: list[str] = []
    for key in PAGES:
        for theme in ("dark", "light"):
            for size_label, width in SIZES.items():
                prod_path = PROD / f"{key}-{theme}-{size_label}.png"
                proto_path = PROTO / f"{key}-{theme}-{width}.png"
                name = f"{key}-{theme}-{size_label}"
                if not prod_path.exists() or not proto_path.exists():
                    missing.append(
                        f"{name}: prod={prod_path.exists()} proto={proto_path.exists()}"
                    )
                    continue
                record = {
                    "page": key,
                    "theme": theme,
                    "size": size_label,
                    **_compare(prod_path, proto_path),
                }
                records.append(record)

    by_page: dict[str, dict[str, object]] = {}
    for key in PAGES:
        items = [r for r in records if r["page"] == key]
        if not items:
            continue
        by_page[key] = {
            "shots": len(items),
            "mean_score": round(sum(float(r["score"]) for r in items) / len(items), 2),
            "mean_ssim": round(sum(float(r["ssim"]) for r in items) / len(items), 5),
            "mean_mae": round(sum(float(r["mae"]) for r in items) / len(items), 3),
            "pixel_passed": sum(1 for r in items if r["pixel_pass"]),
        }

    summary = {
        "generated_at": datetime.now(UTC).isoformat(),
        "pages": len(PAGES),
        "expected_pairs": len(PAGES) * 2 * len(SIZES),
        "compared_pairs": len(records),
        "missing": missing,
        "acceptance": {"ssim_min": ACCEPT_SSIM, "mae_max": ACCEPT_MAE},
        "pixel_passed_pairs": sum(1 for r in records if r["pixel_pass"]),
        "pixel_passed_pages": sum(
            1 for value in by_page.values() if int(value["pixel_passed"]) == 6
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
        "by_page": by_page,
        "records": records,
    }
    (OUT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(
        f"pixel diff: {len(records)}/{summary['expected_pairs']} pairs, "
        f"pixel_passed_pairs={summary['pixel_passed_pairs']}, "
        f"pixel_passed_pages={summary['pixel_passed_pages']}/{len(PAGES)}, "
        f"mean_ssim={summary['mean_ssim']}, mean_mae={summary['mean_mae']}"
    )
    for key, value in by_page.items():
        print(
            f"  {key:20s} score={value['mean_score']:5.1f} "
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
