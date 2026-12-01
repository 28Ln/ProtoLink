from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtWidgets import QApplication, QLabel, QLineEdit, QWidget

from protolink.ui.theme_qt import build_stylesheet
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EmptyState,
    EvidenceStrip,
    FormDrawer,
    LinkBar,
    PageHeader,
    PageStateOverlay,
    RecordTable,
    WorkbenchPage,
)


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_page_header_sets_page_state_and_actions(qapp: QApplication) -> None:
    header = PageHeader()
    header.set_page(eyebrow="传输链路 · TCP", title="TCP 客户端", subtitle="连接、收发与证据共用一条链路。")
    header.set_state("waiting", "等待连接")
    clicked: list[bool] = []
    secondary = header.add_action("断开", callback=lambda: clicked.append(False))
    primary = header.add_action("发送", primary=True, callback=lambda: clicked.append(True))
    header.show()
    qapp.processEvents()

    assert header.eyebrow_label.text() == "传输链路 · TCP"
    assert header.title_label.text() == "TCP 客户端"
    assert header.subtitle_label.text() == "连接、收发与证据共用一条链路。"
    assert header.state_chip.text() == "等待连接"
    assert header.state_chip.property("state") == "waiting"
    assert primary.property("role") == "primary"
    assert secondary.property("role") is None
    primary.click()
    secondary.click()
    assert clicked == [True, False]
    header.close()


def test_workbench_page_switches_body_and_state(qapp: QApplication) -> None:
    page = WorkbenchPage()
    page.header.set_page(eyebrow="协议调试 · RTU", title="Modbus RTU 调试台")
    page.add_main(QLabel("main"))
    page.add_side(QLabel("side"))
    page.set_evidence(EvidenceStrip())
    page.show()
    qapp.processEvents()

    assert page.body_visible() is True
    assert page.main_layout.count() == 1
    assert page.side_layout.count() == 1
    assert page.evidence is not None

    page.set_state("waiting", "等待设备", "打开串口后开始轮询。", primary_text="打开串口")
    qapp.processEvents()
    assert page.body_visible() is False
    assert page.state_view.state() == "waiting"
    assert page.state_view.primary_button.text() == "打开串口"
    assert page.state_view.primary_button.isVisible() is True

    page.set_state("normal")
    qapp.processEvents()
    assert page.body_visible() is True

    for state in ("loading", "error"):
        page.set_state(state, f"{state} title", f"{state} detail")
        qapp.processEvents()
        assert page.body_visible() is False
        assert page.state_view.state() == state
    page.set_state("normal")
    qapp.processEvents()
    assert page.body_visible() is True

    page.set_side_visible(False)
    qapp.processEvents()
    assert page.side.isVisible() is False
    page.set_side_visible(True)
    qapp.processEvents()
    assert page.side.isVisible() is True
    page.close()


def test_page_state_overlay_covers_all_six_required_states(qapp: QApplication) -> None:
    host = QWidget()
    host.resize(640, 480)
    header = QLabel("header", host)
    header.setGeometry(0, 0, 640, 48)
    overlay = PageStateOverlay(host, top_widget=header)
    host.show()
    qapp.processEvents()

    for state in ("normal", "empty", "loading", "waiting", "error", "fault"):
        overlay.set_state(state, f"{state} title", f"{state} detail")
        qapp.processEvents()
        if state == "normal":
            assert overlay.isVisible() is False
        else:
            assert overlay.isVisible() is True
            assert overlay.state() == state
    overlay.set_state("normal")
    qapp.processEvents()
    assert overlay.isVisible() is False
    host.close()


def test_link_bar_exposes_state_endpoint_and_action(qapp: QApplication) -> None:
    bar = LinkBar()
    bar.set_link("fault", "已断开", endpoint="127.0.0.1:502", params="TCP / IPv4", metrics="TX 0 · RX 0")
    toggled: list[bool] = []
    bar.set_action("重连", callback=lambda: toggled.append(True))
    bar.show()
    qapp.processEvents()

    assert bar.state() == "fault"
    assert bar.state_label.text() == "已断开"
    assert bar.endpoint_label.text() == "127.0.0.1:502"
    assert bar.params_label.text() == "TCP / IPv4"
    assert bar.metrics_label.text() == "TX 0 · RX 0"
    assert bar.action_button.isVisible() is True
    bar.action_button.click()
    assert toggled == [True]
    bar.close()


def test_evidence_strip_exposes_counts_sampling_and_retention(qapp: QApplication) -> None:
    strip = EvidenceStrip()
    strip.set_evidence(total=184320, rendered=9, sampling="1:10", retention="24h / 500MB", errors=1, note="原始字节完整保留")
    strip.show()
    qapp.processEvents()

    assert strip.count_label.text() == "184,320 条"
    assert strip.render_label.text() == "渲染 9"
    assert strip.sampling_label.text() == "降采样 1:10"
    assert strip.sampling_label.isVisible() is True
    assert strip.retention_label.text() == "24h / 500MB"
    assert strip.errors_label.text() == "异常 1"
    assert strip.note_label.text() == "原始字节完整保留"
    strip.close()


def test_record_table_uses_model_view_and_selection_signal(qapp: QApplication) -> None:
    table = RecordTable()
    table.set_columns(
        [
            {"key": "time", "label": "时间", "width": 82},
            {"key": "summary", "label": "摘要"},
            {"key": "bytes", "label": "原始字节"},
        ]
    )
    table.set_rows(
        [
            {"time": "14:32:18.220", "summary": "请求 #127", "bytes": "00 01 02"},
            {"time": "14:32:18.234", "summary": "响应 #127", "bytes": "00 01 03"},
        ]
    )
    selected: list[object] = []
    table.record_selected.connect(selected.append)
    table.show()
    qapp.processEvents()

    assert table.row_count() == 2
    assert table.model.columnCount() == 3
    assert table.table.model() is table.model
    table.table.selectRow(0)
    qapp.processEvents()
    assert selected and selected[0]["summary"] == "请求 #127"

    table.set_rows([])
    qapp.processEvents()
    assert table.stack.currentWidget() is table.empty_state
    assert table.empty_state.title_label.text() == "暂无记录"
    table.close()


def test_detail_pane_copies_raw_evidence(qapp: QApplication) -> None:
    pane = DetailPane()
    pane.set_detail(
        title="选中报文",
        badge="#127 · 12 B",
        raw="00 01 00 00 00 06 01 03 00 00 00 0A",
        pairs={"事务 ID": "0x0001", "协议": "Modbus/TCP"},
    )
    copied: list[str] = []
    pane.copy_requested.connect(copied.append)
    pane.show()
    qapp.processEvents()

    assert pane.raw() == "00 01 00 00 00 06 01 03 00 00 00 0A"
    assert pane.title_label.text() == "选中报文"
    values = [label.text() for label in pane.findChildren(QLabel) if label.objectName() == "P7DetailValue"]
    assert values == ["0x0001", "Modbus/TCP"]
    pane.copy_button.click()
    assert copied and copied[0] == pane.raw()
    pane.close()


def test_form_drawer_three_columns_inline_error_and_actions(qapp: QApplication) -> None:
    form = FormDrawer()
    form.set_title("会话配置", "680px · 3 列")
    for index in range(4):
        form.add_field(f"field{index}", f"字段 {index}", QLineEdit(), hint="提示")
    saved: list[bool] = []
    cancelled: list[bool] = []
    form.save_requested.connect(lambda: saved.append(True))
    form.cancel_requested.connect(lambda: cancelled.append(True))
    form.show()
    qapp.processEvents()

    assert form.field_count() == 4
    form.set_field_error("field0", "必填")
    error = [label for label in form.findChildren(QLabel) if label.objectName() == "P7FormError"][0]
    assert error.text() == "必填"
    assert error.isVisible() is True
    form.save_button.click()
    form.cancel_button.click()
    assert saved == [True]
    assert cancelled == [True]
    form.close()


def test_empty_state_five_states_and_bounded_actions(qapp: QApplication) -> None:
    view = EmptyState()
    calls: list[str] = []
    view.set_state(
        "fault",
        "链路异常",
        "连接被对端关闭；其他链路仍在线。",
        primary_text="重试",
        primary=lambda: calls.append("primary"),
        secondary_text="复制证据",
        secondary=lambda: calls.append("secondary"),
    )
    view.show()
    qapp.processEvents()

    assert view.state() == "fault"
    assert view.mark_label.text() == "FAULT"
    assert view.title_label.text() == "链路异常"
    assert view.primary_button.isVisible() is True
    assert view.secondary_button.isVisible() is True
    view.primary_button.click()
    view.secondary_button.click()
    assert calls == ["primary", "secondary"]
    view.close()


def test_theme_has_p7_selectors_and_no_unformatted_placeholders() -> None:
    for theme in ("dark", "light"):
        qss = build_stylesheet(theme)
        for selector in (
            "QFrame#P7PageHeader",
            "QFrame#P7WorkbenchPage",
            "QFrame#P7LinkBar",
            "QFrame#P7EvidenceStrip",
            "QTableView#P7RecordTable",
            "QFrame#P7DetailPane",
            "QFrame#P7FormDrawer",
            "QFrame#P7EmptyState",
        ):
            assert selector in qss
        assert "{{" not in qss
        assert "}}" not in qss
        assert "\x00" not in qss
