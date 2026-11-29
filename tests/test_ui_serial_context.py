from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6.QtWidgets")
from PySide6.QtWidgets import QApplication

from protolink.application.serial_service import SerialSessionSnapshot
from protolink.core.transport import ConnectionState
from protolink.ui.serial_context import SerialContextPanel, SerialRuntimeStats


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_serial_context_renders_link_traffic_errors_and_presets(qapp: QApplication) -> None:
    panel = SerialContextPanel()
    snapshot = SerialSessionSnapshot(
        target="COM7",
        baudrate=115200,
        connection_state=ConnectionState.CONNECTED,
        preset_names=("轮询 0x0000", "写寄存器"),
        selected_preset_name="轮询 0x0000",
    )
    stats = SerialRuntimeStats(
        rx_frames=12,
        tx_frames=8,
        rx_bytes=1024,
        tx_bytes=512,
        errors=0,
        buffer_bytes=640,
        queue_depth=1,
        avg_interval_ms=18.4,
        timer_on=True,
        timer_interval_ms=500,
        sequence_steps=3,
        selected_preset="轮询 0x0000",
    )

    panel.update_state(snapshot, stats)

    assert panel.link_values["端口"].text() == "COM7"
    assert panel.link_values["参数"].text() == "115200 · 8N1 · 无流控"
    assert panel.link_values["占用"].text() == "本会话独占"
    assert panel.link_fold.state_chip.text() == "已打开"
    assert panel.traffic_values["接收"].text() == "12 帧 · 1.0 KB"
    assert panel.traffic_values["发送"].text() == "8 帧 · 512 B"
    assert panel.traffic_values["平均间隔"].text() == "18.4 ms"
    assert panel.traffic_values["写入缓冲"].text() == "640 / 50,000"
    assert panel.error_values["重试"].text() == "0 / 2"
    assert panel.errors_fold.state_chip.text() == "无错误"
    assert panel.send_values["定时"].text() == "开 · 500 ms"
    assert panel.send_fold.state_chip.text() == "定时中"
    assert panel.preset_label.text() == "轮询 0x0000、写寄存器"
    assert panel.preset_fold.summary_label.text() == "2 条 · 最近 轮询 0x0000"


def test_serial_context_shows_disconnected_and_event_feed(qapp: QApplication) -> None:
    panel = SerialContextPanel()
    panel.update_state(SerialSessionSnapshot(target="", connection_state=ConnectionState.DISCONNECTED), SerialRuntimeStats())
    assert panel.link_values["端口"].text() == "未选择串口"
    assert panel.link_fold.state_chip.text() == "未打开"
    assert panel.preset_label.text() == "还没有保存预设。"

    panel.set_events([
        ("09:41:02", "串口已打开", "normal"),
        ("09:41:05", "发送 6 B", "normal"),
    ])
    assert "09:41:05  发送 6 B" in panel.events_label.text()
    assert panel.events_fold.summary_label.text() == "09:41:05"


def test_window_count_chip_formats_numbers_and_tooltip(qapp: QApplication) -> None:
    from protolink.ui.widgets.serial_primitives import WindowCountChip

    chip = WindowCountChip()
    chip.set_data(10, 18240)
    assert chip.text() == "窗口 10 / 18,240"
    assert "50,000" in chip.toolTip()
    chip.update_state(7, 50_000)
    assert chip.text() == "窗口 7 / 50,000"


def test_sampling_chip_hidden_until_threshold(qapp: QApplication) -> None:
    from protolink.ui.widgets.serial_primitives import SamplingChip

    chip = SamplingChip()
    assert chip.is_active() is False
    assert chip.isVisible() is False
    chip.update_state(True, "1:10")
    assert chip.text() == "降采样 1:10"
    assert chip.is_active() is True


def test_inline_notice_tones_action_and_dismiss(qapp: QApplication) -> None:
    from protolink.ui.widgets.serial_primitives import InlineNotice

    notice = InlineNotice()
    seen: list[str] = []
    notice.action_clicked.connect(lambda: seen.append("action"))
    notice.dismissed.connect(lambda: seen.append("dismiss"))

    notice.set_data("缓冲已用 82% · 降采样 1:10 · 原始证据保留 · 不会丢帧。", "warn", action_text="为什么")
    assert notice.tone() == "warn"
    assert notice.property("tone") == "warn"
    assert notice.text_label.property("tone") == "warn"
    assert notice.action_button.isVisible() is True
    assert "不会丢帧" in notice.text_label.text()

    notice.action_button.click()
    qapp.processEvents()
    assert seen == ["action"]

    notice.close_button.click()
    qapp.processEvents()
    assert seen == ["action", "dismiss"]
    assert notice.isVisible() is False


def test_inline_notice_tone_switches_text_and_color(qapp: QApplication) -> None:
    from protolink.ui.widgets.serial_primitives import InlineNotice

    notice = InlineNotice()
    notice.update_state("串口被系统占用", "error")
    assert notice.tone() == "error"
    assert notice.property("tone") == "error"
    # state is conveyed by text as well as color, never color-only
    assert "占用" in notice.text_label.text()
    notice.update_state("已打开", "info")
    assert notice.tone() == "info"


def _frame(frame_id: str, payload: bytes, direction="inbound", checksum="OK", txn=None):
    from datetime import datetime

    from protolink.core.transport import MessageDirection
    from protolink.ui.models.frame_table_model import FrameRecord

    return FrameRecord(
        frame_id=frame_id,
        timestamp=datetime.now(),
        direction=MessageDirection(direction),
        payload=payload,
        summary="",
        checksum=checksum,
        transaction_id=txn,
        sequence=0,
    )


def test_frame_detail_renders_raw_bytes_verbatim(qapp: QApplication) -> None:
    from protolink.ui.serial_context import FrameDetail

    detail = FrameDetail()
    detail.show_frame(_frame("f1", b"\x01\x03\x00\x0a\xff", "inbound", "OK", "txn-9"))
    # raw HEX is not rewritten through a Chinese mapping
    assert detail.raw_label.text() == "01 03 00 0A FF"
    assert "FF" in detail.raw_label.text()
    assert "txn-9" in detail.meta_label.text()
    assert detail.state_chip.text() == "接收"
    assert detail.copy_button.isEnabled() is True


def test_frame_detail_navigation_and_empty(qapp: QApplication) -> None:
    from protolink.ui.serial_context import FrameDetail

    detail = FrameDetail()
    seen: list[int] = []
    detail.navigate.connect(seen.append)
    detail.show_frame(None)
    assert detail.prev_button.isEnabled() is False
    detail.show_frame(_frame("f2", b"\xAA", "outbound"))
    assert detail.state_chip.text() == "发送"
    detail.next_button.click()
    detail.prev_button.click()
    assert seen == [1, -1]


def test_serial_context_panel_show_frame_bridge(qapp: QApplication) -> None:
    from protolink.ui.serial_context import SerialContextPanel

    panel = SerialContextPanel()
    panel.show_frame(_frame("f3", b"AB", "inbound"))
    assert panel.frame_detail.current().frame_id == "f3"
    assert panel.frame_detail.raw_label.text() == "41 42"
