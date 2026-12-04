from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from protolink.application.serial_service import SerialSessionSnapshot
from protolink.core.transport import ConnectionState, MessageDirection
from protolink.presentation import display_connection_state
from protolink.ui.widgets.module_header import FoldPanel
from protolink.ui.widgets.state_chip import StateChip


@dataclass(slots=True)
class SerialRuntimeStats:
    rx_frames: int = 0
    tx_frames: int = 0
    rx_bytes: int = 0
    tx_bytes: int = 0
    errors: int = 0
    buffer_bytes: int = 0
    queue_depth: int = 0
    avg_interval_ms: float | None = None
    last_rx: datetime | None = None
    last_tx: datetime | None = None
    timer_on: bool = False
    timer_interval_ms: int = 0
    sequence_steps: int = 0
    sequence_loops: int = 1
    selected_preset: str | None = None


class SerialRailCard(QFrame):
    """A persistent right-rail card with a title row and body layout."""

    def __init__(
        self,
        title: str,
        *,
        chip_text: str | None = None,
        chip_state: str = "normal",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("SerialRailCard")
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(4)
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(6)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("SectionTitle")
        header.addWidget(self.title_label)
        header.addStretch(1)
        self.state_chip = None
        if chip_text:
            self.state_chip = StateChip(chip_text, chip_state)
            header.addWidget(self.state_chip)
        root.addLayout(header)
        self.body = QVBoxLayout()
        self.body.setContentsMargins(0, 0, 0, 0)
        self.body.setSpacing(3)
        root.addLayout(self.body, 1)


class SerialRunSummary(QWidget):
    """Compact run-state rows matching the prototype's 运行状态 card."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 2, 0, 0)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(5)
        grid.setColumnStretch(1, 1)
        self._values: dict[str, QLabel] = {}
        for row, (key, value) in enumerate(
            (("链路", "—"), ("RTT", "—"), ("RX / TX", "—"), ("最后错误", "—"))
        ):
            key_label = QLabel(key)
            key_label.setObjectName("ContextKey")
            value_label = QLabel(value)
            value_label.setObjectName("ContextValue")
            value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            value_label.setWordWrap(False)
            grid.addWidget(key_label, row, 0)
            grid.addWidget(value_label, row, 1)
            self._values[key] = value_label

    def update_state(self, snapshot: SerialSessionSnapshot, stats: SerialRuntimeStats) -> None:
        connected = snapshot.connection_state == ConnectionState.CONNECTED
        self._values["链路"].setText("已连接" if connected else display_connection_state(snapshot.connection_state))
        self._values["RTT"].setText(
            f"{stats.avg_interval_ms:.1f} ms" if stats.avg_interval_ms is not None else "—"
        )
        self._values["RX / TX"].setText(f"{stats.rx_frames:,} / {stats.tx_frames:,}")
        self._values["最后错误"].setText(snapshot.last_error or "—")


class SerialContextPanel(QWidget):
    """Right-hand status folds for the serial workbench.

    It only renders state. The panel owns all capture, send and sequence logic,
    which keeps the context column a read-only operational summary.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("SerialContext")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.link_fold = FoldPanel("链路")
        link_content, self.link_values = self._make_kv(
            (("端口", "—"), ("参数", "—"), ("占用", "—"), ("驱动", "—"))
        )
        self.link_fold.set_content(link_content)
        self.link_fold.set_expanded(True, animate=False)

        self.traffic_fold = FoldPanel("流量与缓冲")
        traffic_content, self.traffic_values = self._make_kv(
            (("接收", "0 帧 · 0 B"), ("发送", "0 帧 · 0 B"), ("平均间隔", "—"), ("写入缓冲", "0 / 50,000"))
        )
        self.traffic_fold.set_content(traffic_content)
        self.traffic_fold.set_expanded(True, animate=False)

        self.errors_fold = FoldPanel("错误与重试")
        errors_content, self.error_values = self._make_kv(
            (("CRC", "0"), ("校验位", "0"), ("溢出", "0"), ("重试", "0 / 2"))
        )
        self.errors_fold.set_content(errors_content)

        self.send_fold = FoldPanel("发送与定时")
        send_content, self.send_values = self._make_kv(
            (("队列", "0 · 无等待"), ("下次定时", "—"), ("定时", "关闭"), ("序列", "0 步 · 空闲"), ("预设", "0 条"))
        )
        self.send_fold.set_content(send_content)

        self.preset_fold = FoldPanel("预设库")
        preset_content = QWidget()
        preset_layout = QVBoxLayout(preset_content)
        preset_layout.setContentsMargins(0, 0, 0, 0)
        preset_layout.setSpacing(2)
        self.preset_layout = preset_layout
        self.preset_label = QLabel("还没有保存预设。")
        self.preset_label.setObjectName("ContextNote")
        self.preset_label.setWordWrap(True)
        preset_layout.addWidget(self.preset_label)
        self.preset_fold.set_content(preset_content)

        self.events_fold = FoldPanel("最近事件")
        events_content = QWidget()
        events_layout = QVBoxLayout(events_content)
        events_layout.setContentsMargins(0, 0, 0, 0)
        self.events_label = QLabel("还没有事件。")
        self.events_label.setObjectName("ContextEventList")
        self.events_label.setWordWrap(True)
        self.events_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        events_layout.addWidget(self.events_label)
        self.events_fold.set_content(events_content)

        for fold in (
            self.link_fold,
            self.traffic_fold,
            self.errors_fold,
            self.send_fold,
            self.preset_fold,
            self.events_fold,
        ):
            layout.addWidget(fold)
        layout.addStretch(1)
        # Shell reparents these six folds into a "状态" tab; this panel exposes them
        # so the fold objects (and their tests) stay the single source of truth.
        self.status_folds = (
            self.link_fold,
            self.traffic_fold,
            self.errors_fold,
            self.send_fold,
            self.preset_fold,
            self.events_fold,
        )

        # Frame evidence rail (P2-03); promoted to the default "帧详情" tab by P3-01.
        self.frame_detail = FrameDetail()

        # Set A right rail: three persistent cards. These widgets are owned by
        # the context panel and mounted by the shell into card bodies.
        self.run_summary = SerialRunSummary()
        self.rail_events_label = QLabel("还没有事件。")
        self.rail_events_label.setObjectName("SerialRailEvents")
        self.rail_events_label.setWordWrap(True)
        self.rail_events_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

    def show_frame(self, frame) -> None:
        self.frame_detail.show_frame(frame)

    def _make_kv(self, rows: tuple[tuple[str, str], ...]) -> tuple[QWidget, dict[str, QLabel]]:
        widget = QFrame()
        widget.setObjectName("ContextKV")
        grid = QGridLayout(widget)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(3)
        grid.setColumnStretch(1, 1)
        values: dict[str, QLabel] = {}
        for row, (key, value) in enumerate(rows):
            key_label = QLabel(key)
            key_label.setObjectName("ContextKey")
            value_label = QLabel(value)
            value_label.setObjectName("ContextValue")
            value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            value_label.setWordWrap(False)
            grid.addWidget(key_label, row, 0)
            grid.addWidget(value_label, row, 1)
            values[key] = value_label
        return widget, values

    def update_state(self, snapshot: SerialSessionSnapshot, stats: SerialRuntimeStats) -> None:
        self.run_summary.update_state(snapshot, stats)
        connected = snapshot.connection_state == ConnectionState.CONNECTED
        target = snapshot.target or "未选择串口"
        state_text = display_connection_state(snapshot.connection_state)
        self.link_fold.set_header(
            "链路",
            f"{target} · {state_text}",
            state="normal" if connected else "warn",
            state_text="已打开" if connected else "未打开",
        )
        self.link_values["端口"].setText(target)
        self.link_values["参数"].setText(f"{snapshot.baudrate} · 8N1 · 无流控")
        self.link_values["占用"].setText("本会话独占" if connected else "未打开")
        self.link_values["驱动"].setText("USB-SERIAL" if target.startswith(("COM", "/dev/tty")) else "本机串口")

        traffic_summary = f"{_format_bytes(stats.rx_bytes + stats.tx_bytes)} / 50 KB"
        self.traffic_fold.set_header(
            "流量与缓冲",
            traffic_summary,
            state="warn" if stats.buffer_bytes > 45000 else "normal",
            state_text="偏高" if stats.buffer_bytes > 45000 else "正常",
        )
        self.traffic_values["接收"].setText(f"{stats.rx_frames:,} 帧 · {_format_bytes(stats.rx_bytes)}")
        self.traffic_values["发送"].setText(f"{stats.tx_frames:,} 帧 · {_format_bytes(stats.tx_bytes)}")
        self.traffic_values["平均间隔"].setText(
            f"{stats.avg_interval_ms:.1f} ms" if stats.avg_interval_ms is not None else "—"
        )
        self.traffic_values["写入缓冲"].setText(f"{stats.buffer_bytes:,} / 50,000")

        self.errors_fold.set_header(
            "错误与重试",
            "无错误" if stats.errors == 0 else f"{stats.errors} 次错误",
            state="normal" if stats.errors == 0 else "warn",
            state_text="无错误" if stats.errors == 0 else "需检查",
        )
        self.error_values["CRC"].setText("0")
        self.error_values["校验位"].setText("0")
        self.error_values["溢出"].setText("0")
        self.error_values["重试"].setText("0 / 2")

        timer_text = f"开 · {stats.timer_interval_ms} ms" if stats.timer_on else "关闭"
        self.send_fold.set_header(
            "发送与定时",
            f"队列 {stats.queue_depth} · 定时{timer_text}",
            state="processing" if stats.timer_on else None,
            state_text="定时中" if stats.timer_on else None,
        )
        self.send_values["队列"].setText(f"{stats.queue_depth} · 无等待")
        self.send_values["下次定时"].setText(
            stats.last_tx.strftime("%H:%M:%S") if stats.last_tx and stats.timer_on else "—"
        )
        self.send_values["定时"].setText(timer_text)
        self.send_values["序列"].setText(
            f"{stats.sequence_steps} 步 · {'运行中' if stats.timer_on else '空闲'}"
        )
        self.send_values["预设"].setText(f"{len(snapshot.preset_names)} 条")

        preset_names = "、".join(snapshot.preset_names[:4]) if snapshot.preset_names else "还没有保存预设。"
        if len(snapshot.preset_names) > 4:
            preset_names += f" 等 {len(snapshot.preset_names)} 条"
        self.preset_label.setText(preset_names)
        self.preset_fold.set_header(
            "预设库",
            f"{len(snapshot.preset_names)} 条 · 最近 {stats.selected_preset or '—'}",
        )

    def set_events(self, events: list[tuple[str, str, str]]) -> None:
        if not events:
            self.events_label.setText("还没有事件。")
            self.events_fold.set_header("最近事件", "—")
            if hasattr(self, "rail_events_label"):
                self.rail_events_label.setText("还没有事件。")
            return
        lines = [f"{timestamp}  {text}" for timestamp, text, _tone in events[-5:]]
        self.events_label.setText("\n".join(lines))
        self.events_fold.set_header("最近事件", events[-1][0])
        if hasattr(self, "rail_events_label"):
            self.rail_events_label.setText("\n".join(lines))


class FrameDetail(QFrame):
    """Right-rail frame evidence: raw bytes, ASCII, meta and neighbours.

    It renders whatever ``FrameRecord`` it is given and never binds to a row
    index, so an evicted frame can still be located by ``frame_id``.
    """

    navigate = Signal(int)  # -1 previous, +1 next
    locate = Signal()
    copy_requested = Signal()
    add_to_sequence = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("FrameDetail")
        self._current = None

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(6)

        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        header_row.setSpacing(6)
        self.card_title = QLabel("选中帧")
        self.card_title.setObjectName("SectionTitle")
        self.state_chip = StateChip("帧详情", "empty")
        self.title_label = QLabel("未选择帧")
        self.title_label.setObjectName("FrameDetailHeader")
        header_row.addWidget(self.card_title)
        header_row.addStretch(1)
        header_row.addWidget(self.state_chip)
        root.addLayout(header_row)
        root.addWidget(self.title_label)

        self.meta_label = QLabel("在接收表中选中一行查看原始字节与关联事务。")
        self.meta_label.setObjectName("FrameDetailMeta")
        self.meta_label.setWordWrap(True)
        root.addWidget(self.meta_label)

        self.raw_label = QLabel("—")
        self.raw_label.setObjectName("FrameDetailRaw")
        self.raw_label.setWordWrap(True)
        self.raw_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        root.addWidget(self.raw_label)

        self.ascii_label = QLabel("")
        self.ascii_label.setObjectName("FrameDetailAscii")
        self.ascii_label.setWordWrap(True)
        root.addWidget(self.ascii_label)

        self.decode_label = QLabel("")
        self.decode_label.setObjectName("FrameDetailMeta")
        self.decode_label.setWordWrap(True)
        root.addWidget(self.decode_label)

        self.boundary_label = QLabel("证据边界：原始字节未修改 · 保留 24h / 500MB · 导出不改写原始 HEX。")
        self.boundary_label.setObjectName("FrameDetailBoundary")
        self.boundary_label.setWordWrap(True)
        root.addWidget(self.boundary_label)

        nav = QHBoxLayout()
        nav.setContentsMargins(0, 0, 0, 0)
        nav.setSpacing(6)
        self.prev_button = QToolButton()
        self.prev_button.setObjectName("FrameDetailNav")
        self.prev_button.setText("上一帧")
        self.prev_button.clicked.connect(lambda: self.navigate.emit(-1))
        self.next_button = QToolButton()
        self.next_button.setObjectName("FrameDetailNav")
        self.next_button.setText("下一帧")
        self.next_button.clicked.connect(lambda: self.navigate.emit(1))
        self.locate_button = QToolButton()
        self.locate_button.setObjectName("FrameDetailNav")
        self.locate_button.setText("定位")
        self.locate_button.clicked.connect(self.locate.emit)
        self.copy_button = QToolButton()
        self.copy_button.setObjectName("FrameDetailNav")
        self.copy_button.setText("复制帧")
        self.copy_button.setToolTip("复制选中帧的原始 HEX")
        self.copy_button.clicked.connect(self.copy_requested.emit)
        nav.addWidget(self.prev_button)
        nav.addWidget(self.next_button)
        nav.addWidget(self.locate_button)
        nav.addWidget(self.copy_button)
        nav.addStretch(1)
        root.addLayout(nav)
        root.addStretch(1)

        self.show_frame(None)

    def show_frame(self, frame) -> None:
        self._current = frame
        if frame is None:
            self.state_chip.set_state("empty", "空")
            self.title_label.setText("未选择帧")
            self.meta_label.setText("在接收表中选中一行查看原始字节与关联事务。")
            self.raw_label.setText("—")
            self.ascii_label.setText("")
            self.decode_label.setText("")
            self.prev_button.setEnabled(False)
            self.next_button.setEnabled(False)
            self.locate_button.setEnabled(False)
            self.copy_button.setEnabled(False)
            return
        inbound = frame.direction == MessageDirection.INBOUND
        self.state_chip.set_state("normal", "接收" if inbound else "发送")
        self.title_label.setText(f"{frame.direction_label} · {frame.length} B")
        txn = frame.transaction_id or "—"
        self.meta_label.setText(
            f"{frame.time_text} · 长度 {frame.length} B · 校验 {frame.checksum} · 事务 {txn}"
        )
        # raw HEX is rendered verbatim; never mapped through a Chinese table
        self.raw_label.setText(frame.hex_text or "(空帧)")
        self.ascii_label.setText(f"ASCII {frame.ascii_text}" if frame.payload else "")
        self.decode_label.setText(self._decode_text(frame))
        self.prev_button.setEnabled(True)
        self.next_button.setEnabled(True)
        self.locate_button.setEnabled(True)
        self.copy_button.setEnabled(True)

    @staticmethod
    def _decode_text(frame) -> str:
        if not frame.payload:
            return ""
        try:
            text = frame.payload.decode("utf-8")
            if text.isprintable():
                return f"解码 UTF-8：{text}"
        except UnicodeDecodeError:
            pass
        return "解码：非文本负载（保留原始 HEX）"

    def current(self):
        return self._current


def _format_bytes(value: int) -> str:
    if value < 1024:
        return f"{value} B"
    if value < 1024 * 1024:
        return f"{value / 1024:.1f} KB"
    return f"{value / 1024 / 1024:.1f} MB"
