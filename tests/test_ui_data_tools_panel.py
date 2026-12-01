from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtWidgets import QApplication

from protolink.application.data_tools_service import DataToolMode, DataToolsService
from protolink.core.data_tools import hex_modbus_crc16, pretty_json
from protolink.ui.data_tools_panel import DataToolsPanel


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_data_tools_panel_runs_selected_tool(qapp: QApplication) -> None:
    service = DataToolsService()
    panel = DataToolsPanel(service)
    assert panel.notice_label.wordWrap() is True
    assert panel.run_button.isEnabled() is False

    panel.mode_combo.setCurrentIndex(panel.mode_combo.findData(DataToolMode.UTF8_TO_BASE64))
    panel.input_text.setPlainText("ProtoLink")
    qapp.processEvents()
    assert panel.run_button.isEnabled() is True
    panel.run_button.click()
    qapp.processEvents()

    assert panel.output_text.toPlainText() == "UHJvdG9MaW5r"
    assert "不依赖实时传输" in panel.notice_label.text()
    panel.close()


def test_data_tools_page_tabs_run_checksum_and_json(qapp: QApplication) -> None:
    panel = DataToolsPanel(DataToolsService())
    assert panel.tabs.tab_titles() == ("编码", "校验", "JSON")

    checksum_input = "01 03 00 00 00 02"
    panel.checksum_input.setPlainText(checksum_input)
    panel.checksum_button.click()
    qapp.processEvents()
    assert panel.checksum_output.toPlainText() == hex_modbus_crc16(checksum_input)

    panel.json_input.setPlainText('{"b":2,"a":1}')
    panel.json_button.click()
    qapp.processEvents()
    assert panel.json_output.toPlainText() == pretty_json('{"b":2,"a":1}')
    assert '"a": 1' in panel.json_output.toPlainText()
    panel.close()

