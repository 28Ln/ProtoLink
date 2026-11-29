from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtWidgets import QApplication, QFrame, QLabel

from protolink.ui.widgets.module_header import FoldPanel, MetricStrip, ModuleHeader


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_module_header_exposes_kicker_title_state_and_actions(qapp: QApplication) -> None:
    header = ModuleHeader()
    header.set_module(kicker="传输链路 · 串口工作台", title="串口工作台", subtitle="统一串口生命周期。")
    header.set_state("waiting", "等待连接")
    clicked: list[bool] = []
    header.add_action("打开串口", primary=True, callback=lambda: clicked.append(True))
    header.show()
    qapp.processEvents()

    assert header.title_label.text() == "串口工作台"
    assert header.kicker_label.text() == "传输链路 · 串口工作台"
    assert header.subtitle_label.text() == "统一串口生命周期。"
    assert header.state_chip.text() == "等待连接"
    assert header.state_chip.property("state") == "waiting"
    assert header.state_chip.isHidden() is False
    assert header._action_buttons[0].property("role") == "primary"
    header._action_buttons[0].click()
    assert clicked == [True]
    header.close()


def test_metric_strip_builds_two_to_four_cells(qapp: QApplication) -> None:
    strip = MetricStrip()
    strip.set_metrics(
        [
            {"label": "接收", "value": "1,204", "unit": "帧", "state": "normal"},
            ("发送", "986", "帧", "normal"),
            {"label": "错误", "value": "3", "unit": "次", "state": "fault"},
        ]
    )
    strip.show()
    qapp.processEvents()

    assert strip.metric_count() == 3
    values = [label.text() for label in strip.findChildren(QLabel) if label.objectName() == "MetricStripValue"]
    assert values == ["1,204", "986", "3"]
    cells = [cell for cell in strip.findChildren(QFrame) if cell.objectName() == "MetricCell"]
    assert len(cells) == 3
    assert cells[0].property("state") == "normal"
    assert cells[2].property("state") == "fault"
    strip.close()


def test_fold_panel_toggles_without_losing_content(qapp: QApplication) -> None:
    panel = FoldPanel("链路")
    content = QLabel("COM3 · 9600 8N1")
    panel.set_content(content)
    panel.set_header("链路", "已打开 · 9600 8N1")
    panel.set_expanded(True, animate=False)
    panel.show()
    qapp.processEvents()

    assert panel.is_expanded() is True
    assert panel.content.isVisible() is True
    assert panel.content.maximumHeight() > 0
    assert panel.summary_label.text() == "已打开 · 9600 8N1"

    panel.set_expanded(False, animate=False)
    qapp.processEvents()
    assert panel.is_expanded() is False
    assert panel.content.isVisible() is False
    panel.close()
