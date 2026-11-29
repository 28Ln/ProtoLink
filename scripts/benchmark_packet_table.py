"""P4 packet table benchmark: append, filter, and long-window costs.

Run with the project venv:
    python scripts/benchmark_packet_table.py
"""

from __future__ import annotations

import json
import os
import statistics
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from protolink.core.logging import LogLevel, create_log_entry
from protolink.core.packet_inspector import PacketInspectorFilter, PacketInspectorState
from protolink.ui.models.packet_filter_proxy import PacketFilterProxy
from protolink.ui.models.packet_table_model import PacketTableModel
from protolink.ui.packet_console import PacketConsoleWidget


def _entries(count: int, *, errors_every: int = 10) -> list:
    return [
        create_log_entry(
            level=LogLevel.ERROR if errors_every and index % errors_every == 0 else LogLevel.INFO,
            category="transport.message",
            message=f"frame {index}",
        )
        for index in range(count)
    ]


def _summary(samples: list[float]) -> dict[str, float]:
    ordered = sorted(samples)
    return {
        "median_ms": round(statistics.median(samples), 2),
        "p95_ms": round(ordered[min(len(ordered) - 1, int(len(ordered) * 0.95))], 2),
        "max_ms": round(max(samples), 2),
    }


def main() -> None:
    app = QApplication([])
    result: dict[str, object] = {"fixture_rows": []}
    for count in (5_000, 20_000, 50_000):
        inspector = PacketInspectorState(max_entries=count)
        inspector.extend(_entries(count))
        model = PacketTableModel(inspector)
        proxy = PacketFilterProxy()
        proxy.setSourceModel(model)
        widget = PacketConsoleWidget(inspector)
        widget.show()
        app.processEvents()

        append_samples: list[float] = []
        for index in range(300):
            started = time.perf_counter()
            inspector.append(
                create_log_entry(
                    level=LogLevel.INFO,
                    category="transport.message",
                    message=f"new {index}",
                )
            )
            app.processEvents()
            append_samples.append((time.perf_counter() - started) * 1000)

        filter_started = time.perf_counter()
        proxy.set_inspector_filter(PacketInspectorFilter(level=LogLevel.ERROR))
        level_ms = (time.perf_counter() - filter_started) * 1000
        level_rows = proxy.rowCount()
        filter_started = time.perf_counter()
        proxy.set_inspector_filter(PacketInspectorFilter(text_query="frame 49"))
        text_ms = (time.perf_counter() - filter_started) * 1000
        text_rows = proxy.rowCount()

        result["fixture_rows"].append(
            {
                "rows": count,
                "append": _summary(append_samples),
                "filter_level_ms": round(level_ms, 2),
                "filter_level_rows": level_rows,
                "filter_text_ms": round(text_ms, 2),
                "filter_text_rows": text_rows,
            }
        )
        widget.close()

    print(json.dumps(result, ensure_ascii=False, indent=2))
    app.quit()


if __name__ == "__main__":
    main()
