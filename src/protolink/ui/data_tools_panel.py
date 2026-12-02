from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from protolink.application.data_tools_service import DataToolMode, DataToolsService, DataToolsSnapshot
from protolink.core.data_tools import hex_modbus_crc16, pretty_json
from protolink.ui.text import READY_TEXT
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EmptyState,
    PageHeader,
    PageStateOverlay,
    PageTabs,
)

_MODE_LABELS = (
    ("UTF-8 → 十六进制", DataToolMode.UTF8_TO_HEX),
    ("十六进制 → UTF-8", DataToolMode.HEX_TO_UTF8),
    ("十六进制 → Modbus CRC16", DataToolMode.HEX_MODBUS_CRC16),
    ("美化 JSON", DataToolMode.PRETTY_JSON),
    ("UTF-8 → Base64 编码", DataToolMode.UTF8_TO_BASE64),
)


class DataToolsPanel(QWidget):
    """D · 工具母版 (simple): left tool cards, centre input/output, right result.

    No transport link needed; invalid input is reported inline and results can be
    copied / cleared.
    """

    def __init__(self, service: DataToolsService) -> None:
        super().__init__()
        self.service = service
        self._syncing = False
        self._build_ui()
        self.service.subscribe(self.refresh)
        self.refresh(self.service.snapshot)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 10, 16, 12)
        outer.setSpacing(8)

        self.header = PageHeader()
        self.header.set_page(
            eyebrow="工具 · 数据工具",
            title="数据工具",
            subtitle="确定性辅助工具，仅提供格式转换与校验，不依赖实时传输。",
        )
        help_button = self.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        outer.addWidget(self.header)

        self.tabs = PageTabs(("编码", "校验", "JSON"))
        outer.addWidget(self.tabs, 1)

        # compat labels
        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.notice_label = QLabel("确定性辅助工具，仅提供格式转换与校验，不依赖实时传输。")
        self.notice_label.setObjectName("MetaLabel")
        self.notice_label.setWordWrap(True)
        self.status_label.hide()
        self.notice_label.hide()

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(10)

        # left tool cards
        left = QFrame()
        left.setObjectName("Panel")
        left.setFixedWidth(190)
        ll = QVBoxLayout(left)
        ll.setContentsMargins(10, 8, 10, 8)
        ll.setSpacing(4)
        module_title = QLabel("数据工具")
        module_title.setObjectName("SectionTitle")
        ll.addWidget(module_title)
        self.tool_list = QListWidget()
        self.tool_list.setObjectName("DataToolList")
        self.tool_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.tool_list.setTextElideMode(Qt.ElideRight)
        for label, mode in _MODE_LABELS:
            self.tool_list.addItem(label)
            self.tool_list.item(self.tool_list.count() - 1).setData(0x0100, mode)
        self.tool_list.itemClicked.connect(self._on_tool_clicked)
        ll.addWidget(self.tool_list, 1)
        # hidden combo kept as compat aliases / data source
        self.mode_combo = QComboBox()
        for label, mode in _MODE_LABELS:
            self.mode_combo.addItem(label, mode)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        self.mode_combo.hide()

        # center: input + output
        center = QWidget()
        center_layout = QVBoxLayout(center)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(4)
        in_title = QLabel("输入")
        in_title.setObjectName("SectionTitle")
        self.input_text = QTextEdit()
        self.input_text.textChanged.connect(self._on_input_changed)
        out_title = QLabel("输出")
        out_title.setObjectName("SectionTitle")
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        actions = QWidget()
        al = QHBoxLayout(actions)
        al.setContentsMargins(0, 0, 0, 0)
        al.setSpacing(6)
        self.run_button = QPushButton("运行工具")
        self.run_button.clicked.connect(self.service.run)
        self.copy_button = QPushButton("复制结果")
        self.copy_button.clicked.connect(self._copy_output)
        self.clear_button = QPushButton("清空")
        self.clear_button.clicked.connect(self._clear)
        al.addWidget(self.run_button)
        al.addWidget(self.copy_button)
        al.addWidget(self.clear_button)
        al.addStretch(1)
        center_layout.addWidget(in_title)
        center_layout.addWidget(self.input_text, 1)
        center_layout.addWidget(actions, 0)
        center_layout.addWidget(out_title)
        center_layout.addWidget(self.output_text, 1)

        body_layout.addWidget(left, 0)
        body_layout.addWidget(center, 1)
        self.tabs.add_tab("编码", body, stretch=1)

        self.checksum_input = QTextEdit()
        self.checksum_input.setPlaceholderText("输入十六进制字节，例如 01 03 00 00 00 02")
        self.checksum_output = QTextEdit()
        self.checksum_output.setReadOnly(True)
        self.checksum_button = QPushButton("计算 Modbus CRC16")
        self.checksum_button.clicked.connect(self._run_checksum)
        self.tabs.add_tab("校验", self._tool_panel(
            "Modbus CRC16", "输入十六进制字节，输出 CRC 与完整帧；非法输入在下方错误条显示。",
            self.checksum_input, self.checksum_button, self.checksum_output,
        ), stretch=1)

        self.json_input = QTextEdit()
        self.json_input.setPlaceholderText('输入 JSON，例如 {"b":2,"a":1}')
        self.json_output = QTextEdit()
        self.json_output.setReadOnly(True)
        self.json_button = QPushButton("美化 JSON")
        self.json_button.clicked.connect(self._run_json)
        self.tabs.add_tab("JSON", self._tool_panel(
            "JSON 美化", "按 UTF-8 解析并缩进；解析失败保留原始错误，不修改输入。",
            self.json_input, self.json_button, self.json_output,
        ), stretch=1)

        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.setWordWrap(True)
        outer.addWidget(self.error_label)

        # right rail: result card / error
        self.tools_context = QWidget()
        self.tools_context.setObjectName("DataToolsContext")
        ctx_layout = QVBoxLayout(self.tools_context)
        ctx_layout.setContentsMargins(0, 0, 0, 0)
        ctx_layout.setSpacing(8)
        self.result_detail = DetailPane()
        self.result_detail.title_label.setText("结果 / 错误")
        self.result_detail.copy_requested.connect(lambda _raw: None)
        ctx_layout.addWidget(self.result_detail)
        self.state_view = EmptyState()
        self.state_view.hide()
        ctx_layout.addWidget(self.state_view)
        ctx_layout.addStretch(1)
        self.context_widget = self.tools_context

        self.state_overlay = PageStateOverlay(self, top_widget=self.header)

    def set_state(
        self,
        state: str,
        title: str = "",
        detail: str = "",
        **kwargs,
    ) -> None:
        self.state_overlay.set_state(state, title, detail, **kwargs)

    def _tool_panel(
        self,
        title: str,
        hint: str,
        input_widget: QTextEdit,
        action: QPushButton,
        output_widget: QTextEdit,
    ) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        title_label = QLabel(title)
        title_label.setObjectName("SectionTitle")
        hint_label = QLabel(hint)
        hint_label.setObjectName("MetaLabel")
        hint_label.setWordWrap(True)
        output_title = QLabel("结果")
        output_title.setObjectName("SectionTitle")
        layout.addWidget(title_label)
        layout.addWidget(hint_label)
        layout.addWidget(input_widget, 1)
        layout.addWidget(action, 0)
        layout.addWidget(output_title)
        layout.addWidget(output_widget, 1)
        return panel

    def _run_checksum(self) -> None:
        try:
            self.checksum_output.setPlainText(hex_modbus_crc16(self.checksum_input.toPlainText()))
        except Exception as error:
            self.checksum_output.setPlainText(f"{type(error).__name__}: {error}")

    def _run_json(self) -> None:
        try:
            self.json_output.setPlainText(pretty_json(self.json_input.toPlainText()))
        except Exception as error:
            self.json_output.setPlainText(f"{type(error).__name__}: {error}")

    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def _on_tool_clicked(self, item) -> None:
        mode = item.data(0x0100)
        index = self.mode_combo.findData(mode)
        if index >= 0:
            self.mode_combo.setCurrentIndex(index)

    def refresh(self, snapshot: DataToolsSnapshot) -> None:
        self._syncing = True
        try:
            index = self.mode_combo.findData(snapshot.selected_mode)
            if index >= 0:
                self.mode_combo.setCurrentIndex(index)
            if self.input_text.toPlainText() != snapshot.input_text:
                self.input_text.setPlainText(snapshot.input_text)
        finally:
            self._syncing = False

        selected_text = self.mode_combo.currentText() or snapshot.selected_mode.value
        self.status_label.setText(f"模式: {selected_text}    运行次数: {snapshot.execution_count}")
        self.output_text.setPlainText(snapshot.output_text)
        self.error_label.setText(snapshot.last_error or READY_TEXT)
        self.run_button.setEnabled(bool(snapshot.input_text.strip()))
        # keep list selection in sync with combo
        for row in range(self.tool_list.count()):
            if self.tool_list.item(row).data(0x0100) == snapshot.selected_mode:
                self.tool_list.setCurrentRow(row)
                break
        # right rail
        if snapshot.last_error:
            self.result_detail.set_detail(
                title="错误", badge=selected_text, raw="",
                pairs={"模式": selected_text, "错误": snapshot.last_error},
            )
        else:
            self.result_detail.set_detail(
                title="结果", badge=selected_text,
                raw=snapshot.output_text or "(空)",
                pairs={"模式": selected_text, "运行次数": str(snapshot.execution_count)},
            )

    def _on_mode_changed(self) -> None:
        if self._syncing:
            return
        value = self.mode_combo.currentData()
        if value is not None:
            self.service.set_mode(value)

    def _on_input_changed(self) -> None:
        if self._syncing:
            return
        self.service.set_input_text(self.input_text.toPlainText())

    def _copy_output(self) -> None:
        from PySide6.QtGui import QGuiApplication

        QGuiApplication.clipboard().setText(self.output_text.toPlainText())

    def _clear(self) -> None:
        self.input_text.clear()
        self.output_text.clear()
