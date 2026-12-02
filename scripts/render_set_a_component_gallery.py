"""Render the Set A component gallery as visual evidence for W2.

The gallery uses the real Qt stylesheet and real page primitives. It is not a
page screenshot and does not claim page parity; it exists to make component
regressions visible before page work.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    os.environ["QT_QPA_FONTDIR"] = str(Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabBar,
    QVBoxLayout,
    QWidget,
)

from protolink.ui.theme_qt import build_palette, build_stylesheet  # noqa: E402
from protolink.ui.widgets.p7_primitives import EmptyState, PageHeader  # noqa: E402


def _panel(title: str, body: QWidget, *, height: int = 150) -> QFrame:
    frame = QFrame()
    frame.setObjectName("Panel")
    frame.setMinimumHeight(height)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(12, 10, 12, 12)
    layout.setSpacing(8)
    label = QLabel(title)
    label.setObjectName("WorkspaceEyebrow")
    layout.addWidget(label)
    layout.addWidget(body, 1)
    return frame


def _brand() -> QWidget:
    body = QWidget()
    row = QHBoxLayout(body)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(10)
    mark = QLabel("PL")
    mark.setObjectName("TitleBarMark")
    mark.setAlignment(Qt.AlignCenter)
    mark.setFixedSize(28, 28)
    copy = QVBoxLayout()
    copy.setSpacing(1)
    name = QLabel("ProtoLink")
    name.setObjectName("TitleBarTitle")
    sub = QLabel("工业通信工作台")
    sub.setObjectName("TitleBarSubtitle")
    copy.addWidget(name)
    copy.addWidget(sub)
    row.addWidget(mark)
    row.addLayout(copy)
    row.addStretch(1)
    return body


def _nav() -> QWidget:
    widget = QListWidget()
    widget.setObjectName("ModuleList")
    widget.setFixedHeight(116)
    for text in ("工作台总览", "串口调试台", "Modbus RTU 实验室"):
        widget.addItem(text)
    widget.setCurrentRow(0)
    return widget


def _header() -> QWidget:
    header = PageHeader()
    header.set_page(
        eyebrow="WORKBENCH / OVERVIEW",
        title="工作台总览",
        subtitle="统一查看链路、会话与证据状态。",
    )
    header.set_state("normal", "运行中")
    header.add_action("新建会话", primary=True)
    header.setMinimumHeight(76)
    return header


def _tabs() -> QWidget:
    bar = QTabBar()
    bar.setObjectName("P7PageTabBar")
    for text in ("总览", "最近会话", "模块健康"):
        bar.addTab(text)
    bar.setCurrentIndex(0)
    return bar


def _buttons() -> QWidget:
    body = QWidget()
    row = QHBoxLayout(body)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(8)
    primary = QPushButton("新建规则")
    primary.setObjectName("PrimaryButton")
    secondary = QPushButton("导出证据")
    danger = QPushButton("停止链路")
    danger.setObjectName("DangerButton")
    disabled = QPushButton("不可用")
    disabled.setEnabled(False)
    for button in (primary, secondary, danger, disabled):
        row.addWidget(button)
    row.addStretch(1)
    return body


def _inputs() -> QWidget:
    body = QWidget()
    layout = QVBoxLayout(body)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(7)
    line = QLineEdit()
    line.setPlaceholderText("搜索端点、规则或会话")
    combo = QComboBox()
    combo.addItems(["115200 8N1", "9600 8N1", "57600 8E1"])
    spin = QSpinBox()
    spin.setRange(1, 9999)
    spin.setValue(502)
    for widget in (line, combo, spin):
        layout.addWidget(widget)
    return body


def _selection() -> QWidget:
    body = QWidget()
    layout = QVBoxLayout(body)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(7)
    checked = QCheckBox("自动重连")
    checked.setChecked(True)
    unchecked = QCheckBox("保留原始帧")
    radio = QRadioButton("RTU over TCP")
    radio.setChecked(True)
    for widget in (checked, unchecked, radio):
        layout.addWidget(widget)
    return body


def _metric() -> QWidget:
    card = QFrame()
    card.setObjectName("MetricCell")
    card.setProperty("state", "normal")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(10, 8, 10, 8)
    layout.setSpacing(2)
    label = QLabel("活跃链路")
    label.setObjectName("MetricStripLabel")
    value = QLabel("6")
    value.setObjectName("MetricStripValue")
    meta = QLabel("+2 今日")
    meta.setObjectName("MetricStripMeta")
    for widget in (label, value, meta):
        layout.addWidget(widget)
    layout.addStretch(1)
    return card


def _tags() -> QWidget:
    body = QWidget()
    row = QHBoxLayout(body)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(7)
    for text, name in (
        ("Modbus RTU", "HeroBadge"),
        ("MQTT 3.1.1", "HeroBadge"),
        ("TLS", "HeroBadge"),
        ("运行中", "StateChip"),
    ):
        label = QLabel(text)
        label.setObjectName(name)
        row.addWidget(label)
    row.addStretch(1)
    return body


def _state_dots() -> QWidget:
    body = QWidget()
    row = QHBoxLayout(body)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(12)
    for state, text in (("normal", "正常"), ("waiting", "等待"), ("fault", "故障"), ("empty", "空")):
        dot = QLabel("●")
        dot.setObjectName("LinkDot")
        dot.setProperty("state", state)
        label = QLabel(text)
        label.setObjectName("P7LinkState")
        row.addWidget(dot)
        row.addWidget(label)
    row.addStretch(1)
    return body


def _table() -> QWidget:
    table = QTableWidget(3, 3)
    table.setObjectName("P7RecordTable")
    table.setHorizontalHeaderLabels(["时间", "方向", "载荷"])
    rows = (
        ("12:04:18.221", "RX", "01 03 00 00 00 0A"),
        ("12:04:18.225", "TX", "01 03 00 00 00 0A"),
        ("12:04:19.002", "RX", "01 03 14 00 2A"),
    )
    for r, values in enumerate(rows):
        for c, value in enumerate(values):
            table.setItem(r, c, QTableWidgetItem(value))
    table.horizontalHeader().setStretchLastSection(True)
    table.verticalHeader().setVisible(False)
    table.setFixedHeight(142)
    return table


def _progress() -> QWidget:
    body = QWidget()
    layout = QVBoxLayout(body)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(8)
    bar = QProgressBar()
    bar.setRange(0, 100)
    bar.setValue(62)
    bar.setTextVisible(False)
    caption = QLabel("证据回放 62% · 148 / 240 帧")
    caption.setObjectName("P7EvidenceRender")
    layout.addWidget(bar)
    layout.addWidget(caption)
    layout.addStretch(1)
    return body


def _empty() -> QWidget:
    empty = EmptyState()
    empty.set_state(
        "empty",
        "暂无链路",
        "连接一个串口、TCP 或 MQTT 端点后，这里会显示实时指标。",
        primary_text="新建链路",
        secondary_text="查看示例",
    )
    empty.setMinimumHeight(190)
    return empty


def build_gallery() -> QWidget:
    root = QWidget()
    root.setObjectName("GalleryRoot")
    root.setMinimumSize(1440, 1180)
    layout = QVBoxLayout(root)
    layout.setContentsMargins(22, 18, 22, 22)
    layout.setSpacing(12)

    title = QLabel("Set A · 组件基线")
    title.setObjectName("ModuleHeaderTitle")
    subtitle = QLabel("真实 QSS + 真实页面原语 · dark / light · 非页面像素结论")
    subtitle.setObjectName("ModuleSubtitle")
    layout.addWidget(title)
    layout.addWidget(subtitle)

    grid = QGridLayout()
    grid.setContentsMargins(0, 0, 0, 0)
    grid.setHorizontalSpacing(12)
    grid.setVerticalSpacing(12)
    cards = (
        ("品牌 / 字标", _brand(), 120),
        ("导航项", _nav(), 150),
        ("页头", _header(), 150),
        ("Tab 条", _tabs(), 120),
        ("按钮", _buttons(), 120),
        ("输入 / 选择", _inputs(), 170),
        ("复选 / 单选", _selection(), 150),
        ("指标卡", _metric(), 130),
        ("标签 / 状态", _tags(), 125),
        ("状态点", _state_dots(), 100),
        ("数据表", _table(), 190),
        ("进度", _progress(), 120),
        ("空态", _empty(), 220),
    )
    for index, (name, body, height) in enumerate(cards):
        grid.addWidget(_panel(name, body, height=height), index // 3, index % 3)
    for column in range(3):
        grid.setColumnStretch(column, 1)
    layout.addLayout(grid)
    layout.addStretch(1)
    return root


def main() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    out_dir = ROOT / "design" / "p8" / "verify" / "set-a" / "components"
    out_dir.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        app.setPalette(build_palette(theme))
        app.setStyleSheet(build_stylesheet(theme))
        gallery = build_gallery()
        gallery.resize(1440, 1180)
        gallery.show()
        app.processEvents()
        target = out_dir / f"components-{theme}-1440.png"
        if not gallery.grab().save(str(target), "PNG"):
            raise SystemExit(f"failed to save {target}")
        gallery.close()
        print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
