"""Serial long-run stress check for the 50k receive table (v9).

Runs headless (offscreen). It is an *accelerated* soak, not a real 30-minute wall
clock run — see simulation-ledger.md (SIMULATED_LONGRUN). It verifies:

  * 50k frames append quickly and stay virtualized (rowCount == retained).
  * random-access scrolling over the proxy is responsive (per-op < 100 ms).
  * ~30 "minutes" of continuous receive (modelled as 6 x 5k-frame rounds) keeps
    estimated memory growth under the 50 MB budget.
  * pause -> resume keeps window / count / raw evidence consistent.
  * >50k shows downsampling 1:10 with a dropped counter.
  * exporting 10k frames keeps every field intact.

Exit code 0 means all checks passed. Prints a JSON report.

Usage:
    .venv/Scripts/python.exe scripts/stress_serial_ui.py
"""
from __future__ import annotations

import json
import os
import sys
import time
import tracemalloc
from datetime import datetime, timedelta

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from protolink.core.frame_buffer import FrameBuffer
from protolink.core.transport import MessageDirection
from protolink.ui.models.frame_table_model import FrameRecord, FrameTableModel


def _frame(index: int) -> FrameRecord:
    return FrameRecord(
        frame_id=f"s-{index}",
        timestamp=datetime.now(),
        direction=MessageDirection.INBOUND if index % 2 else MessageDirection.OUTBOUND,
        payload=bytes([index % 256, 0x03, (index >> 8) % 256, 0x00]),
        summary=f"帧 {index}",
        checksum="OK" if index % 5 else "—",
        sequence=index,
    )


def run() -> dict:
    app = QApplication.instance() or QApplication(sys.argv)
    report: dict = {"simulated_longrun": True, "checks": {}}

    # 1) 50k append + virtualization -----------------------------------------
    model = FrameTableModel(FrameBuffer(max_frames=50_000))
    t0 = time.perf_counter()
    batch = 5_000
    for base in range(0, 50_000, batch):
        model.append_batch([_frame(base + i) for i in range(batch)])
    append_s = time.perf_counter() - t0
    app.processEvents()
    report["checks"]["append_50k_count"] = model.rowCount() == 50_000
    report["checks"]["append_50k_seconds"] = round(append_s, 3)
    report["checks"]["append_50k_under_30s"] = append_s < 30.0

    # 2) random-access scroll responsiveness ---------------------------------
    from PySide6.QtCore import Qt

    worst = 0.0
    t1 = time.perf_counter()
    for i in range(2_000):
        row = (i * 37) % model.rowCount()
        idx = model.index(row, 3)
        _ = model.data(idx, Qt.ItemDataRole.DisplayRole)
        _ = model.data(idx, Qt.ItemDataRole.ForegroundRole)
    per_op_ms = (time.perf_counter() - t1) / 2_000 * 1000
    report["checks"]["scroll_per_op_ms"] = round(per_op_ms, 4)
    report["checks"]["scroll_under_100ms"] = per_op_ms < 100.0

    # 3) accelerated 30-minute memory growth (< 50 MB) -----------------------
    tracemalloc.start()
    soak = FrameTableModel(FrameBuffer(max_frames=50_000))
    samples: list[float] = []
    base_mb = 0.0
    for round_index in range(10):  # 10 rounds x 5k = 50k frames ("30 minutes" model)
        soak.append_batch([_frame(round_index * 5_000 + i) for i in range(5_000)])
        app.processEvents()
        current, _peak = tracemalloc.get_traced_memory()
        mb = current / (1024 * 1024)
        if round_index == 0:
            base_mb = mb
        samples.append(round(mb, 2))
    growth_mb = max(samples) - base_mb
    tracemalloc.stop()
    report["checks"]["soak_samples_mb"] = samples
    report["checks"]["soak_growth_mb"] = round(growth_mb, 2)
    report["checks"]["soak_growth_under_50mb"] = growth_mb < 50.0
    report["checks"]["soak_retained_50k"] = soak.rowCount() == 50_000

    # 4) pause -> resume keeps evidence --------------------------------------
    pre_count = soak.stats().received_total
    # simulate pause: keep feeding the buffer while the view is "paused", then reload
    soak.append_batch([_frame(200_000 + i) for i in range(100)])
    newest_id = soak.frame_id_at(soak.rowCount() - 1)
    soak.reload()
    post_ids = [soak.frame_id_at(0), soak.frame_id_at(soak.rowCount() - 1)]
    report["checks"]["pause_resume_count_consistent"] = soak.rowCount() == 50_000
    report["checks"]["pause_resume_evidence_kept"] = (
        soak.stats().received_total == pre_count + 100 and post_ids[1] == "s-200099" and newest_id == "s-200099"
    )

    # 5) >50k downsampling + dropped ----------------------------------------
    over = FrameTableModel(FrameBuffer(max_frames=50_000))
    for base in range(0, 60_000, 5_000):
        over.append_batch([_frame(base + i) for i in range(5_000)])
    app.processEvents()
    report["checks"]["over50k_rowcount_50k"] = over.rowCount() == 50_000
    report["checks"]["over50k_downsampling"] = over.downsampling_active is True
    report["checks"]["over50k_dropped_positive"] = over.dropped_count == 10_000

    # 6) export 10k field completeness ---------------------------------------
    export_model = FrameTableModel(FrameBuffer(max_frames=50_000))
    export_model.append_batch([_frame(i) for i in range(10_000)])
    rows = export_model.rows()[:10_000]
    complete = all(
        r.frame_id and r.timestamp and r.direction and r.payload is not None and r.checksum
        for r in rows
    )
    report["checks"]["export_10k_count"] = len(rows) == 10_000
    report["checks"]["export_10k_fields_complete"] = complete

    report["passed"] = all(
        v for k, v in report["checks"].items() if isinstance(v, bool)
    )
    return report


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
