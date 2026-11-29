from __future__ import annotations

import os
from datetime import datetime

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6.QtWidgets")
from PySide6.QtWidgets import QApplication

from protolink.core.transport import MessageDirection
from protolink.ui.widgets.receive_log import ReceiveLogView, ReceiveRecord


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def _record(payload: bytes, direction=MessageDirection.INBOUND, sequence: int = 1) -> ReceiveRecord:
    return ReceiveRecord(
        timestamp=datetime.now(),
        direction=direction,
        payload=payload,
        metadata={"source": "serial"},
        sequence=sequence,
    )


def test_receive_log_caps_records_and_keeps_paused_rendering_stable(qapp: QApplication) -> None:
    view = ReceiveLogView(max_records=6)
    for index in range(6):
        view.append(_record(bytes([index]), sequence=index))
    assert view.record_count() == 6
    assert view.visible_count() == 6
    assert view.inbound_count() == 6

    view.set_paused(True)
    view.append(_record(b"\xaa\x01", MessageDirection.OUTBOUND, sequence=6))
    assert view.is_paused() is True
    assert view.record_count() == 6
    assert view.visible_count() == 6
    assert any(record.payload == b"\xaa\x01" for record in view.records())

    view.append(_record(b"\xaa\x02", sequence=7))
    assert view.record_count() == 6
    assert any(record.payload == b"\xaa\x02" for record in view.records())
    view.set_paused(False)
    assert view.visible_count() == 6


def test_receive_log_filters_modes_and_exports(qapp: QApplication) -> None:
    view = ReceiveLogView()
    view.append(_record(b"\x01\x03\x00\x01"))
    view.append(_record(b"PING", MessageDirection.OUTBOUND, sequence=2))
    view.set_mode("dual")
    view.set_timestamps(False)
    assert view.visible_count() == 2

    view.set_filter("aa 55")
    assert view.visible_count() == 0
    view.set_filter("PING")
    assert view.visible_count() == 1
    view.set_filter("")

    assert "payload_hex" in view.export_text()
    assert '"payload_hex": "01 03 00 01"' in view.export_jsonl()
    assert view.copy_text()


# ---- P2-01: FrameTableModel over the single FrameBuffer --------------------
def _frame(index: int, payload: bytes | None = None) -> "object":
    from datetime import datetime

    from protolink.core.transport import MessageDirection
    from protolink.ui.models.frame_table_model import FrameRecord

    return FrameRecord(
        frame_id=f"f-{index}",
        timestamp=datetime.now(),
        direction=MessageDirection.INBOUND if index % 2 else MessageDirection.OUTBOUND,
        payload=payload if payload is not None else bytes([index % 256, 0x03]),
        summary=f"帧 {index}",
        checksum="OK" if index % 3 else "—",
        sequence=index,
    )


def test_frame_table_model_reuses_single_frame_buffer(qapp: QApplication) -> None:
    from protolink.core.frame_buffer import FrameBuffer
    from protolink.ui.models.frame_table_model import FrameTableModel

    buffer = FrameBuffer(max_frames=50_000)
    model = FrameTableModel(buffer)
    assert model.buffer is buffer
    assert buffer.max_frames == 50_000
    assert model.columnCount() == 5
    assert model.rowCount() == 0


def test_frame_table_model_appends_with_stable_ids(qapp: QApplication) -> None:
    from protolink.ui.models.frame_table_model import FrameTableModel

    model = FrameTableModel()
    for index in range(5):
        model.append(_frame(index))
    assert model.rowCount() == 5
    assert model.frame_id_at(0) == "f-0"
    assert model.index_for_frame_id("f-3") == 3
    # selection by frame_id survives
    assert model.frame_by_id("f-2").frame_id == "f-2"
    assert model.data(model.index(0, 1)) == "↑ TX" or model.data(model.index(1, 1)) in {"↓ RX", "↑ TX"}


def test_frame_table_model_50k_eviction_keeps_ids(qapp: QApplication) -> None:
    from protolink.core.frame_buffer import FrameBuffer
    from protolink.ui.models.frame_table_model import FrameTableModel

    model = FrameTableModel(FrameBuffer(max_frames=50_000))
    batch = [_frame(index) for index in range(5_000)]
    for _ in range(3):
        model.append_batch(batch)
    assert model.rowCount() == 15_000
    # push past the ring limit
    for chunk in range(10):
        model.append_batch([_frame(100_000 + chunk * 5_000 + i) for i in range(5_000)])
    stats = model.stats()
    assert model.rowCount() == 50_000
    assert stats.retained_count == 50_000
    assert stats.received_total == 65_000
    assert stats.dropped_count == 15_000
    # oldest ids were evicted, newest retained, ids never renumbered
    assert model.frame_id_at(0) == "f-100000"
    assert model.frame_id_at(model.rowCount() - 1) == "f-149999"
    assert model.downsampling_active is True
    assert model.downsampling_ratio == "1:10"


def test_frame_table_model_batch_load_5000(qapp: QApplication) -> None:
    from protolink.ui.models.frame_table_model import FrameTableModel

    model = FrameTableModel()
    model.append_batch([_frame(index) for index in range(5_000)])
    assert model.rowCount() == 5_000
    assert model.dropped_count == 0
    assert len(model.rows()) == 5_000


# ---- P6-02: 50k + accelerated soak (SIMULATED_LONGRUN) --------------------
def test_stress_script_passes_50k_and_soak(qapp: QApplication) -> None:
    import importlib.util
    from pathlib import Path

    script = Path(__file__).resolve().parents[1] / "scripts" / "stress_serial_ui.py"
    spec = importlib.util.spec_from_file_location("stress_serial_ui", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    report = module.run()
    assert report["passed"] is True, report
    ch = report["checks"]
    assert ch["append_50k_count"] is True
    assert ch["scroll_under_100ms"] is True
    assert ch["soak_growth_under_50mb"] is True
    assert ch["over50k_dropped_positive"] is True
    assert ch["export_10k_fields_complete"] is True
