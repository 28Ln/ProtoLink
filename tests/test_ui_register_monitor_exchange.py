from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtWidgets import QApplication, QFileDialog

from protolink.core.bootstrap import bootstrap_app_context
from protolink.core.register_monitor import RegisterByteOrder, RegisterDataType
from protolink.ui.register_monitor_panel import RegisterMonitorPanel


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_register_monitor_exports_and_imports_point_definitions(
    qapp: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    panel = RegisterMonitorPanel(context.register_monitor_service)
    context.register_monitor_service.upsert_point(
        name="入口压力",
        address=40001,
        data_type=RegisterDataType.FLOAT32,
        byte_order=RegisterByteOrder.CDAB,
        scale=0.1,
        offset=0.0,
        unit="MPa",
    )
    qapp.processEvents()
    assert panel.tabs.tab_titles() == ("点位表", "字节序", "导入导出")

    export_path = tmp_path / "points.json"
    monkeypatch.setattr(
        QFileDialog,
        "getSaveFileName",
        lambda *_args, **_kwargs: (str(export_path), "JSON (*.json)"),
    )
    panel.export_points_button.click()
    qapp.processEvents()
    exported = json.loads(export_path.read_text(encoding="utf-8"))
    assert exported[0]["name"] == "入口压力"
    assert exported[0]["data_type"] == "float32"
    assert exported[0]["byte_order"] == "CDAB"

    import_path = tmp_path / "incoming.json"
    import_path.write_text(
        json.dumps(
            [
                {
                    "name": "出口温度",
                    "address": 40003,
                    "data_type": "int16",
                    "byte_order": "AB",
                    "scale": 1.0,
                    "offset": 0.0,
                    "unit": "C",
                },
                {"name": "入口压力", "address": 1, "data_type": "uint16"},
                {"name": "", "address": 2, "data_type": "uint16"},
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        QFileDialog,
        "getOpenFileName",
        lambda *_args, **_kwargs: (str(import_path), "JSON (*.json)"),
    )
    panel.import_points_button.click()
    qapp.processEvents()

    names = context.register_monitor_service.snapshot.point_names
    assert "出口温度" in names
    assert names.count("入口压力") == 1
    assert "已导入 1 个点位" in panel.io_log.text()
    assert "跳过同名 1 个" in panel.io_log.text()
    assert "失败 1" in panel.io_log.text()
    panel.close()
