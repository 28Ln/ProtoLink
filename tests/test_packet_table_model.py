from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from protolink.core.logging import LogLevel, create_log_entry
from protolink.core.packet_inspector import PacketInspectorFilter, PacketInspectorState
from protolink.ui.models.packet_filter_proxy import PacketFilterProxy
from protolink.ui.models.packet_table_model import PacketTableModel


def _qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_packet_table_model_uses_all_rows_and_proxy_filters() -> None:
    app = _qapp()
    inspector = PacketInspectorState()
    inspector.extend(
        [
            create_log_entry(level=LogLevel.INFO, category="transport.message", message="abc"),
            create_log_entry(level=LogLevel.ERROR, category="transport.error", message="CRC mismatch"),
            create_log_entry(level=LogLevel.INFO, category="transport.state", message="connected"),
        ]
    )
    model = PacketTableModel(inspector)
    proxy = PacketFilterProxy()
    proxy.setSourceModel(model)
    assert model.rowCount() == 3
    assert proxy.rowCount() == 3

    proxy.set_inspector_filter(PacketInspectorFilter(level=LogLevel.ERROR))
    assert proxy.rowCount() == 1
    row = proxy.row_at_proxy(0)
    assert row is not None and row.message == "CRC mismatch"
    assert proxy.proxy_row_for_entry(row.entry_id) == 0

    proxy.set_inspector_filter(PacketInspectorFilter(text_query="crc"))
    assert proxy.rowCount() == 1
    app.processEvents()


def test_packet_table_model_incremental_append_without_reset() -> None:
    app = _qapp()
    inspector = PacketInspectorState()
    model = PacketTableModel(inspector)
    assert model.rowCount() == 0
    inspector.append(create_log_entry(level=LogLevel.INFO, category="transport.message", message="one"))
    model.refresh()
    assert model.rowCount() == 1
    inspector.append(create_log_entry(level=LogLevel.INFO, category="transport.message", message="two"))
    model.refresh()
    assert model.rowCount() == 2
    app.processEvents()


def test_packet_proxy_keeps_mapping_after_filtered_incremental_append() -> None:
    app = _qapp()
    inspector = PacketInspectorState()
    inspector.extend(
        [
            create_log_entry(level=LogLevel.INFO, category="transport.message", message="ok one"),
            create_log_entry(level=LogLevel.ERROR, category="transport.error", message="bad"),
        ]
    )
    model = PacketTableModel(inspector)
    proxy = PacketFilterProxy()
    proxy.setSourceModel(model)
    proxy.set_inspector_filter(PacketInspectorFilter(level=LogLevel.ERROR))
    assert proxy.rowCount() == 1

    new_error = create_log_entry(level=LogLevel.ERROR, category="transport.error", message="bad two")
    inspector.append(new_error)
    model.refresh()
    assert proxy.rowCount() == 2
    assert proxy.row_at_proxy(1) is not None and proxy.row_at_proxy(1).entry_id == new_error.entry_id
    assert proxy.proxy_row_for_entry(new_error.entry_id) == 1


def test_packet_proxy_reload_after_paused_view() -> None:
    app = _qapp()
    inspector = PacketInspectorState()
    model = PacketTableModel(inspector)
    proxy = PacketFilterProxy()
    proxy.setSourceModel(model)
    for index in range(3):
        inspector.append(create_log_entry(level=LogLevel.INFO, category="transport.message", message=str(index)))
    model.reload()
    assert proxy.rowCount() == 3
    app.processEvents()
