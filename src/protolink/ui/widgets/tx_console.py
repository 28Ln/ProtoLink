from __future__ import annotations

import binascii
from collections.abc import Mapping

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from protolink.core.serial_sequence import (
    CONTINUE,
    RETRY,
    STOP,
    SequenceConfig,
    SequenceStep,
    example_sequence,
)

LINE_ENDINGS: dict[str, bytes] = {
    "none": b"",
    "cr": b"\r",
    "lf": b"\n",
    "crlf": b"\r\n",
}
LINE_ENDING_LABELS = {"none": "无", "cr": "CR", "lf": "LF", "crlf": "CRLF"}
CHECKSUMS = ("none", "crc16", "crc32")
MODES = ("hex", "text", "dual")
ENCODINGS = ("utf-8", "ascii", "gbk")


class PayloadError(ValueError):
    """A user-facing validation error; never send partial bytes."""


def parse_hex(text: str) -> bytes:
    cleaned = text.replace("0x", "").replace("0X", "")
    cleaned = cleaned.replace(",", " ").replace("\n", " ").replace("\r", " ").replace("\t", " ")
    compact = cleaned.replace(" ", "")
    if not compact:
        raise PayloadError("发送前请输入报文内容。")
    if len(compact) % 2:
        raise PayloadError("HEX 报文必须是完整字节，当前位数为奇数。")
    try:
        return bytes.fromhex(compact)
    except ValueError as exc:
        raise PayloadError("HEX 报文只能包含 0–9、A–F 和分隔符。") from exc


def crc16_modbus(payload: bytes) -> bytes:
    crc = 0xFFFF
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return bytes((crc & 0xFF, (crc >> 8) & 0xFF))


def checksum_bytes(payload: bytes, checksum: str) -> bytes:
    if checksum == "none":
        return b""
    if checksum == "crc16":
        return crc16_modbus(payload)
    if checksum == "crc32":
        return (binascii.crc32(payload) & 0xFFFFFFFF).to_bytes(4, "big")
    raise PayloadError(f"未知校验类型：{checksum}")


def encode_text(text: str, encoding: str, line_ending: str, checksum: str) -> bytes:
    if not text:
        raise PayloadError("发送前请输入报文内容。")
    if encoding not in ENCODINGS:
        raise PayloadError(f"未知编码：{encoding}")
    if line_ending not in LINE_ENDINGS:
        raise PayloadError(f"未知行尾：{line_ending}")
    try:
        payload = text.encode(encoding)
    except UnicodeEncodeError as exc:
        raise PayloadError(f"{encoding.upper()} 无法编码当前文本，请改用 UTF-8。") from exc
    return payload + checksum_bytes(payload, checksum) + LINE_ENDINGS[line_ending]


def encode_hex(text: str, line_ending: str, checksum: str) -> bytes:
    if line_ending not in LINE_ENDINGS:
        raise PayloadError(f"未知行尾：{line_ending}")
    payload = parse_hex(text)
    return payload + checksum_bytes(payload, checksum) + LINE_ENDINGS[line_ending]


def _hex_format(payload: bytes) -> str:
    return " ".join(f"{byte:02X}" for byte in payload)


class TxConsole(QFrame):
    """Shared write console for serial, TCP, UDP and MQTT pages.

    v9 upgrades this into a real send workbench: the text and HEX panes are both
    editable and stay in sync (text→hex by the current encoding, hex→text by
    decoding), invalid HEX is flagged inline and blocks sending, a live final-byte
    preview tracks encoding / line ending / checksum, and Ctrl+Enter sends.

    The console owns formatting and scheduling only; it emits bytes through
    ``sendRequested`` and never touches a transport or service directly.
    """

    sendRequested = Signal(bytes)
    statusMessage = Signal(str, str)
    sequenceRequested = Signal(object)  # SequenceConfig
    sequenceStopRequested = Signal()
    fileSendRequested = Signal(object)  # dict: path/chunk_size/interval/close_after
    fileSendControl = Signal(str)  # pause | resume | cancel

    def __init__(self, parent: QWidget | None = None, *, compact: bool = False) -> None:
        super().__init__(parent)
        self.setObjectName("TxConsole")
        self._compact = compact
        self._sent_count = 0
        self._sequence_remaining = 0
        self._syncing = False
        self._hex_invalid = False
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timer_tick)

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(6)

        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(0, 0, 0, 0)
        toolbar.setSpacing(6)

        self.mode_combo = QComboBox()
        self.mode_combo.setObjectName("TxMode")
        self.mode_combo.addItem("HEX", "hex")
        self.mode_combo.addItem("文本", "text")
        self.mode_combo.addItem("双栏", "dual")
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)

        self.encoding_combo = QComboBox()
        self.encoding_combo.setObjectName("TxEncoding")
        self.encoding_combo.addItem("UTF-8", "utf-8")
        self.encoding_combo.addItem("ASCII", "ascii")
        self.encoding_combo.addItem("GBK", "gbk")
        self.encoding_combo.currentIndexChanged.connect(self._on_encoding_params_changed)

        self.line_ending_combo = QComboBox()
        self.line_ending_combo.setObjectName("TxLineEnding")
        self.line_ending_combo.addItem("行尾 无", "none")
        self.line_ending_combo.addItem("行尾 CR", "cr")
        self.line_ending_combo.addItem("行尾 LF", "lf")
        self.line_ending_combo.addItem("行尾 CRLF", "crlf")
        self.line_ending_combo.setCurrentIndex(3)
        self.line_ending_combo.currentIndexChanged.connect(self._on_encoding_params_changed)

        self.checksum_combo = QComboBox()
        self.checksum_combo.setObjectName("TxChecksum")
        self.checksum_combo.addItem("校验 无", "none")
        self.checksum_combo.addItem("校验 CRC16", "crc16")
        self.checksum_combo.addItem("校验 CRC32", "crc32")
        self.checksum_combo.currentIndexChanged.connect(self._on_encoding_params_changed)

        self.timer_check = QToolButton()
        self.timer_check.setObjectName("TxTimerToggle")
        self.timer_check.setText("定时 关")
        self.timer_check.setCheckable(True)
        self.timer_check.setToolTip("开启后按间隔重复发送，直到停止或序列次数用完")
        self.timer_check.toggled.connect(self._on_timer_toggled)

        self.interval_spin = QSpinBox()
        self.interval_spin.setObjectName("TxInterval")
        self.interval_spin.setRange(100, 60_000)
        self.interval_spin.setSingleStep(100)
        self.interval_spin.setValue(1000)
        self.interval_spin.setSuffix(" ms")
        self.interval_spin.setFixedWidth(92)

        self.sequence_spin = QSpinBox()
        self.sequence_spin.setObjectName("TxSequence")
        self.sequence_spin.setRange(1, 999)
        self.sequence_spin.setValue(1)
        self.sequence_spin.setPrefix("序列 ")
        self.sequence_spin.setToolTip("定时开启时重复发送的次数；1 表示只发一次")
        self.sequence_spin.setFixedWidth(84)

        self.preset_combo = QComboBox()
        self.preset_combo.setObjectName("TxPreset")
        self.preset_combo.addItem("当前草稿", None)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)

        self.save_preset_button = QToolButton()
        self.save_preset_button.setObjectName("TxPresetSave")
        self.save_preset_button.setText("＋")
        self.save_preset_button.setToolTip("把当前输入存为快捷预设")
        self.save_preset_button.clicked.connect(self._on_save_preset)

        for widget in (
            self.mode_combo,
            self.encoding_combo,
            self.line_ending_combo,
            self.checksum_combo,
            self.timer_check,
            self.interval_spin,
            self.sequence_spin,
            self.preset_combo,
            self.save_preset_button,
        ):
            toolbar.addWidget(widget)
        self.sequence_button = QToolButton()
        self.sequence_button.setObjectName("TxSequenceDrawerToggle")
        self.sequence_button.setText("序列")
        self.sequence_button.setCheckable(True)
        self.sequence_button.setToolTip("打开步骤序列抽屉：步骤/间隔/等待响应/失败策略")
        self.sequence_button.toggled.connect(self._on_sequence_drawer_toggled)
        toolbar.addWidget(self.sequence_button)
        self.file_button = QToolButton()
        self.file_button.setObjectName("TxFileDrawerToggle")
        self.file_button.setText("文件")
        self.file_button.setCheckable(True)
        self.file_button.setToolTip("打开文件分块发送抽屉：分块/进度/暂停/重试/SHA-256")
        self.file_button.toggled.connect(self._on_file_drawer_toggled)
        toolbar.addWidget(self.file_button)
        toolbar.addStretch(1)

        # editors: text on the left, HEX on the right; both editable
        self.editor_stack = QStackedWidget()
        self.editor_stack.setObjectName("TxEditorStack")
        self.hex_editor = self._build_editor("HEX：01 03 00 01 00 02")
        self.text_editor = self._build_editor("文本：HELLO 或 你好")
        self.dual_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.dual_splitter.setObjectName("TxDualSplitter")
        self.dual_text_editor = self._build_editor("文本")
        self.dual_hex_editor = self._build_editor("HEX")
        self.dual_splitter.addWidget(self.dual_text_editor)
        self.dual_splitter.addWidget(self.dual_hex_editor)
        self.dual_splitter.setSizes([440, 440])
        self.hex_editor.textChanged.connect(self._on_hex_editor_changed)
        self.text_editor.textChanged.connect(self._on_text_editor_changed)
        self.dual_text_editor.textChanged.connect(self._on_dual_text_changed)
        self.dual_hex_editor.textChanged.connect(self._on_dual_hex_changed)
        self.editor_stack.addWidget(self.hex_editor)
        self.editor_stack.addWidget(self.text_editor)
        self.editor_stack.addWidget(self.dual_splitter)

        # final byte preview (footer left) — tracks text/hex/encoding/ending/checksum
        self.final_preview = QLabel("最终 —")
        self.final_preview.setObjectName("TxFinalBytes")
        self.final_preview.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        bottom = QHBoxLayout()
        bottom.setContentsMargins(0, 0, 0, 0)
        bottom.setSpacing(6)
        self.status_label = QLabel("0 B · 已发送 0 次")
        self.status_label.setObjectName("TxStatus")
        self.stop_button = QPushButton("停止")
        self.stop_button.setObjectName("TxStop")
        self.stop_button.clicked.connect(self.stop)
        self.copy_button = QPushButton("复制")
        self.copy_button.setObjectName("TxCopy")
        self.copy_button.setToolTip("复制最终字节（含校验与行尾），不是编辑器原文")
        self.copy_button.clicked.connect(self._copy_current)
        self.send_button = QPushButton("发送")
        self.send_button.setObjectName("TxSend")
        self.send_button.setProperty("role", "primary")
        self.send_button.setToolTip("发送当前最终字节（Ctrl+Enter）")
        self.send_button.clicked.connect(self._start_send)
        bottom.addWidget(self.final_preview, 2)
        bottom.addWidget(self.status_label, 1)
        bottom.addWidget(self.copy_button)
        bottom.addWidget(self.stop_button)
        bottom.addWidget(self.send_button)

        root.addLayout(toolbar)
        root.addWidget(self.editor_stack, 1)
        root.addLayout(bottom)
        root.addWidget(self._build_sequence_drawer())
        root.addWidget(self._build_file_drawer())

        self._send_shortcut = QShortcut(QKeySequence("Ctrl+Return"), self)
        self._send_shortcut.activated.connect(self._start_send)
        self._send_shortcut2 = QShortcut(QKeySequence("Ctrl+Enter"), self)
        self._send_shortcut2.activated.connect(self._start_send)

        self._sync_mode_visibility()
        self._refresh_final_preview()

    def _build_editor(self, placeholder: str) -> QPlainTextEdit:
        editor = QPlainTextEdit()
        editor.setObjectName("TxEditor")
        editor.setPlaceholderText(placeholder)
        editor.setMinimumHeight(56 if self._compact else 58)
        if self._compact:
            editor.setMaximumHeight(56)
        editor.setTabChangesFocus(True)
        return editor

    # --------------------------------------------------------------- properties
    @property
    def mode(self) -> str:
        return str(self.mode_combo.currentData())

    @property
    def encoding(self) -> str:
        return str(self.encoding_combo.currentData())

    @property
    def line_ending(self) -> str:
        return str(self.line_ending_combo.currentData())

    @property
    def checksum(self) -> str:
        return str(self.checksum_combo.currentData())

    # ------------------------------------------------------------------- input
    def set_mode(self, mode: str) -> None:
        index = self.mode_combo.findData(mode)
        if index >= 0:
            self.mode_combo.setCurrentIndex(index)

    def set_input_text(self, text: str) -> None:
        self._syncing = True
        try:
            if self.mode == "text":
                self.text_editor.setPlainText(text)
            elif self.mode == "dual":
                self.dual_hex_editor.setPlainText(text)
                self._sync_text_from_hex(self.dual_hex_editor.toPlainText())
            else:
                self.hex_editor.setPlainText(text)
        finally:
            self._syncing = False
        self._validate_and_refresh()

    def input_text(self) -> str:
        if self.mode == "text":
            return self.text_editor.toPlainText()
        if self.mode == "dual":
            return self.dual_hex_editor.toPlainText()
        return self.hex_editor.toPlainText()

    def payload_bytes(self) -> bytes:
        if self.mode == "text":
            return encode_text(self.text_editor.toPlainText(), self.encoding, self.line_ending, self.checksum)
        if self.mode == "dual":
            return encode_hex(self.dual_hex_editor.toPlainText(), self.line_ending, self.checksum)
        return encode_hex(self.input_text(), self.line_ending, self.checksum)

    # ----------------------------------------------------------------- presets
    def set_presets(self, presets: Mapping[str, str]) -> None:
        current = self.preset_combo.currentText()
        self.preset_combo.blockSignals(True)
        self.preset_combo.clear()
        self.preset_combo.addItem("当前草稿", None)
        for name, text in presets.items():
            self.preset_combo.addItem(str(name), str(text))
        self._set_combo_text_safe(current)
        self.preset_combo.blockSignals(False)

    def _set_combo_text_safe(self, text: str) -> None:
        for index in range(self.preset_combo.count()):
            if self.preset_combo.itemText(index) == text:
                self.preset_combo.setCurrentIndex(index)
                return
        self.preset_combo.setCurrentIndex(0)

    # ------------------------------------------------------------- mode / sync
    def _on_mode_changed(self) -> None:
        self._syncing = True
        try:
            if self.mode == "dual":
                source = self.hex_editor.toPlainText()
                self.dual_hex_editor.setPlainText(source)
                self._sync_text_from_hex(source)
            elif self.mode == "text":
                self.text_editor.setPlainText(self._decode_hex_quiet(self.hex_editor.toPlainText()))
        finally:
            self._syncing = False
        self._sync_mode_visibility()
        self._validate_and_refresh()

    def _sync_mode_visibility(self) -> None:
        index = {"hex": 0, "text": 1, "dual": 2}[self.mode]
        self.editor_stack.setCurrentIndex(index)
        self.timer_check.setVisible(True)
        self.interval_spin.setVisible(self.timer_check.isChecked())
        self.sequence_spin.setVisible(self.timer_check.isChecked())

    def _on_encoding_params_changed(self, *_args) -> None:
        if self.mode == "dual" and not self._syncing:
            # re-derive text from hex under the new encoding
            self._syncing = True
            try:
                self._sync_text_from_hex(self.dual_hex_editor.toPlainText())
            finally:
                self._syncing = False
        self._validate_and_refresh()

    def _on_hex_editor_changed(self) -> None:
        if self._syncing:
            return
        self._validate_and_refresh()

    def _on_text_editor_changed(self) -> None:
        if self._syncing:
            return
        self._validate_and_refresh()

    def _on_dual_hex_changed(self) -> None:
        if self._syncing:
            return
        self._syncing = True
        try:
            self._sync_text_from_hex(self.dual_hex_editor.toPlainText())
        finally:
            self._syncing = False
        self._validate_and_refresh()

    def _on_dual_text_changed(self) -> None:
        if self._syncing:
            return
        self._syncing = True
        try:
            self._sync_hex_from_text(self.dual_text_editor.toPlainText())
        finally:
            self._syncing = False
        self._validate_and_refresh()

    def _sync_text_from_hex(self, hex_text: str) -> None:
        try:
            payload = parse_hex(hex_text) if hex_text.strip() else b""
        except PayloadError:
            # invalid hex: leave the text pane untouched, preview flags the error
            return
        try:
            decoded = payload.decode(self.encoding, errors="replace")
        except LookupError:
            decoded = payload.decode("utf-8", errors="replace")
        self.dual_text_editor.blockSignals(True)
        self.dual_text_editor.setPlainText(decoded)
        self.dual_text_editor.blockSignals(False)

    def _sync_hex_from_text(self, text: str) -> None:
        try:
            payload = text.encode(self.encoding)
        except (UnicodeEncodeError, LookupError):
            return
        self.dual_hex_editor.blockSignals(True)
        self.dual_hex_editor.setPlainText(_hex_format(payload))
        self.dual_hex_editor.blockSignals(False)

    def _decode_hex_quiet(self, hex_text: str) -> str:
        try:
            payload = parse_hex(hex_text) if hex_text.strip() else b""
        except PayloadError:
            return ""
        try:
            return payload.decode(self.encoding, errors="replace")
        except LookupError:
            return payload.decode("utf-8", errors="replace")

    @staticmethod
    def _looks_like_text(text: str) -> bool:
        return any(ch not in "0123456789abcdefABCDEF xX,;\n\r\t" for ch in text)

    # --------------------------------------------------------------- validation
    def _validate_and_refresh(self) -> None:
        target_hex = None
        if self.mode == "hex":
            target_hex = self.hex_editor
        elif self.mode == "dual":
            target_hex = self.dual_hex_editor
        invalid = False
        message = ""
        if target_hex is not None and target_hex.toPlainText().strip():
            try:
                parse_hex(target_hex.toPlainText())
            except PayloadError as exc:
                invalid = True
                message = str(exc)
        self._hex_invalid = invalid
        if target_hex is not None:
            target_hex.setProperty("invalid", invalid)
            style = target_hex.style()
            if style is not None:
                style.unpolish(target_hex)
                style.polish(target_hex)
        writable = not invalid
        self.send_button.setEnabled(writable)
        self.send_button.setToolTip(
            "HEX 非法，无法发送" if invalid else "发送当前最终字节（Ctrl+Enter）"
        )
        self._refresh_status()
        self._refresh_final_preview()
        if invalid:
            # keep the concrete parse error visible (e.g. 奇数 / 0–9)
            self.status_label.setText(message)

    def _refresh_final_preview(self) -> None:
        try:
            payload = self.payload_bytes()
        except PayloadError:
            self.final_preview.setText("最终 —")
            return
        if not payload:
            self.final_preview.setText("最终 —")
            return
        preview = _hex_format(payload[:48])
        if len(payload) > 48:
            preview += " …"
        ending = LINE_ENDING_LABELS.get(self.line_ending, "无")
        self.final_preview.setText(f"最终 {preview} · {len(payload)} B · 行尾 {ending}")
        self.final_preview.setToolTip(_hex_format(payload))

    # ------------------------------------------------------------------ timer
    def _on_timer_toggled(self, enabled: bool) -> None:
        self.timer_check.setText("定时 开" if enabled else "定时 关")
        self.interval_spin.setVisible(enabled)
        self.sequence_spin.setVisible(enabled)
        if enabled:
            self._sequence_remaining = self.sequence_spin.value()
            self._timer.start(self.interval_spin.value())
        else:
            self._timer.stop()
            self._sequence_remaining = 0

    def _on_timer_tick(self) -> None:
        self._emit_current_payload()
        if self._sequence_remaining > 0:
            self._sequence_remaining -= 1
            if self._sequence_remaining <= 0:
                self.stop()

    def _start_send(self) -> None:
        if self._hex_invalid:
            return
        if self.timer_check.isChecked():
            self._sequence_remaining = self.sequence_spin.value()
            self._timer.start(self.interval_spin.value())
            self._emit_current_payload()
            self._sequence_remaining -= 1
            if self._sequence_remaining <= 0:
                self.stop()
            return
        self._emit_current_payload()

    def _emit_current_payload(self) -> None:
        try:
            payload = self.payload_bytes()
        except PayloadError as exc:
            self.status_label.setText(str(exc))
            self.statusMessage.emit(str(exc), "fault")
            self.stop()
            return
        if not payload:
            self.status_label.setText("报文为空，未发送。")
            self.statusMessage.emit("报文为空，未发送。", "fault")
            return
        self._sent_count += 1
        self._refresh_status(payload)
        self.sendRequested.emit(payload)

    def _refresh_status(self, payload: bytes | None = None) -> None:
        try:
            current = payload if payload is not None else self.payload_bytes()
            size_text = f"{len(current)} B"
        except PayloadError:
            size_text = "格式未完成"
        self.status_label.setText(f"{size_text} · 已发送 {self._sent_count} 次")

    def _copy_current(self) -> None:
        try:
            payload = self.payload_bytes()
        except PayloadError:
            self.status_label.setText("当前报文格式未完成，无法复制最终字节。")
            return
        QGuiApplication.clipboard().setText(_hex_format(payload))
        self.status_label.setText("已复制最终字节")

    def _on_preset_selected(self) -> None:
        value = self.preset_combo.currentData()
        if value is not None:
            self.set_input_text(str(value))

    def _on_save_preset(self) -> None:
        from PySide6.QtWidgets import QInputDialog

        name, ok = QInputDialog.getText(self, "保存预设", "预设名称：")
        name = name.strip()
        if not ok or not name:
            return
        self.preset_combo.addItem(name, self.input_text())
        self.preset_combo.setCurrentIndex(self.preset_combo.count() - 1)
        self.statusMessage.emit(f"已保存预设：{name}", "ok")

    def stop(self) -> None:
        self._timer.stop()
        self._sequence_remaining = 0
        if self.timer_check.isChecked():
            self.timer_check.setChecked(False)

    def sent_count(self) -> int:
        return self._sent_count

    # ------------------------------------------------------------- quick presets
    def apply_quick_preset(self, payload: str, mode: str = "hex") -> None:
        if mode == "text":
            self.set_mode("text")
            self.text_editor.setPlainText(payload)
        else:
            self.set_mode("hex")
            self.hex_editor.setPlainText(payload)
        self._validate_and_refresh()

    # ------------------------------------------------------------ sequence
    def _build_sequence_drawer(self) -> QWidget:
        self.sequence_drawer = QFrame()
        self.sequence_drawer.setObjectName("TxSequenceDrawer")
        self.sequence_drawer.setVisible(False)
        layout = QVBoxLayout(self.sequence_drawer)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(4)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(6)
        title = QLabel("序列步骤")
        title.setObjectName("FieldLabel")
        head.addWidget(title)
        self.seq_loops_spin = QSpinBox()
        self.seq_loops_spin.setRange(1, 999)
        self.seq_loops_spin.setValue(1)
        self.seq_loops_spin.setPrefix("循环 ")
        self.seq_loops_spin.setFixedWidth(80)
        self.seq_interval_spin = QSpinBox()
        self.seq_interval_spin.setRange(0, 60_000)
        self.seq_interval_spin.setValue(20)
        self.seq_interval_spin.setSuffix(" ms 步间隔")
        self.seq_interval_spin.setFixedWidth(120)
        self.seq_timeout_spin = QSpinBox()
        self.seq_timeout_spin.setRange(10, 60_000)
        self.seq_timeout_spin.setValue(500)
        self.seq_timeout_spin.setSuffix(" ms 响应超时")
        self.seq_timeout_spin.setFixedWidth(130)
        self.seq_status = QLabel("空闲")
        self.seq_status.setObjectName("TxSeqStatus")
        self.seq_run_button = QPushButton("开始序列")
        self.seq_run_button.setObjectName("TxSeqRun")
        self.seq_run_button.clicked.connect(self._start_sequence)
        self.seq_stop_button = QPushButton("停止")
        self.seq_stop_button.setObjectName("TxSeqStop")
        self.seq_stop_button.clicked.connect(self._stop_sequence)
        for w in (self.seq_loops_spin, self.seq_interval_spin, self.seq_timeout_spin):
            head.addWidget(w)
        head.addStretch(1)
        head.addWidget(self.seq_status)
        head.addWidget(self.seq_run_button)
        head.addWidget(self.seq_stop_button)

        self.seq_table = QTableWidget(0, 4)
        self.seq_table.setObjectName("TxSeqTable")
        self.seq_table.setHorizontalHeaderLabels(("帧 / 内容", "间隔 ms", "等待响应", "失败策略"))
        self.seq_table.verticalHeader().setVisible(False)
        self.seq_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for column in (1, 2, 3):
            self.seq_table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.seq_table.setColumnWidth(column, 96)
        self.seq_table.setFixedHeight(132)

        layout.addLayout(head)
        layout.addWidget(self.seq_table)
        self.load_example_sequence()
        return self.sequence_drawer

    def load_example_sequence(self) -> None:
        config = example_sequence()
        self.seq_table.setRowCount(len(config.steps))
        policy_labels = {RETRY: "重试 2", STOP: "停止", CONTINUE: "继续"}
        for row, step in enumerate(config.steps):
            self.seq_table.setItem(row, 0, QTableWidgetItem(f"{step.label} · {_hex_format(step.payload)}"))
            self.seq_table.setItem(row, 1, QTableWidgetItem(str(step.interval_ms)))
            self.seq_table.setItem(row, 2, QTableWidgetItem("是" if step.wait_response else "否"))
            self.seq_table.setItem(row, 3, QTableWidgetItem(policy_labels.get(step.failure_policy, "停止")))

    def sequence_config(self) -> SequenceConfig:
        steps: list[SequenceStep] = []
        policy_map = {"重试 2": RETRY, "停止": STOP, "继续": CONTINUE}
        for row in range(self.seq_table.rowCount()):
            content_item = self.seq_table.item(row, 0)
            content = content_item.text() if content_item else ""
            # keep only the HEX part after the last " · "
            hex_part = content.rsplit(" · ", 1)[-1]
            try:
                payload = parse_hex(hex_part)
            except PayloadError:
                payload = b""
            try:
                interval = int(self.seq_table.item(row, 1).text())
            except (AttributeError, ValueError):
                interval = 0
            wait = (self.seq_table.item(row, 2).text() if self.seq_table.item(row, 2) else "是") == "是"
            policy_text = self.seq_table.item(row, 3).text() if self.seq_table.item(row, 3) else "停止"
            steps.append(
                SequenceStep(
                    payload=payload,
                    interval_ms=interval,
                    wait_response=wait,
                    response_timeout_ms=self.seq_timeout_spin.value(),
                    failure_policy=policy_map.get(policy_text, STOP),
                )
            )
        return SequenceConfig(
            steps=steps,
            loops=self.seq_loops_spin.value(),
            step_interval_ms=self.seq_interval_spin.value(),
            default_response_timeout_ms=self.seq_timeout_spin.value(),
        )

    def _on_sequence_drawer_toggled(self, checked: bool) -> None:
        self.sequence_drawer.setVisible(checked)

    def _start_sequence(self) -> None:
        config = self.sequence_config()
        if not config.steps:
            self.statusMessage.emit("序列没有步骤。", "fault")
            return
        self.seq_status.setText("运行中")
        self.sequenceRequested.emit(config)

    def _stop_sequence(self) -> None:
        self.seq_status.setText("已停止")
        self.sequenceStopRequested.emit()

    def set_sequence_status(self, text: str) -> None:
        self.seq_status.setText(text)

    # ---------------------------------------------------------------- file send
    def _build_file_drawer(self) -> QWidget:
        self.file_drawer = QFrame()
        self.file_drawer.setObjectName("TxFileDrawer")
        self.file_drawer.setVisible(False)
        layout = QVBoxLayout(self.file_drawer)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(4)

        row1 = QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        row1.setSpacing(6)
        self.file_path_label = QLabel("未选择文件")
        self.file_path_label.setObjectName("TxFilePath")
        self.file_pick_button = QPushButton("选择文件")
        self.file_pick_button.setObjectName("TxFilePick")
        self.file_pick_button.clicked.connect(self._on_pick_file)
        self.file_meta_label = QLabel("—")
        self.file_meta_label.setObjectName("TxFileMeta")
        row1.addWidget(self.file_path_label, 1)
        row1.addWidget(self.file_pick_button)
        row1.addWidget(self.file_meta_label)

        row2 = QHBoxLayout()
        row2.setContentsMargins(0, 0, 0, 0)
        row2.setSpacing(6)
        self.file_chunk_spin = QSpinBox()
        self.file_chunk_spin.setRange(16, 65536)
        self.file_chunk_spin.setValue(256)
        self.file_chunk_spin.setSuffix(" B/块")
        self.file_chunk_spin.setFixedWidth(110)
        self.file_interval_spin = QSpinBox()
        self.file_interval_spin.setRange(0, 60_000)
        self.file_interval_spin.setValue(20)
        self.file_interval_spin.setSuffix(" ms/块")
        self.file_interval_spin.setFixedWidth(110)
        self.file_close_check = QCheckBox("发送后关闭端口")
        self.file_progress = QLabel("0% · 0 B / 0 B")
        self.file_progress.setObjectName("TxFileProgress")
        self.file_start_button = QPushButton("开始")
        self.file_start_button.setObjectName("TxFileStart")
        self.file_start_button.clicked.connect(self._on_file_start)
        self.file_pause_button = QPushButton("暂停")
        self.file_pause_button.setObjectName("TxFilePause")
        self.file_pause_button.clicked.connect(self._on_file_pause_toggle)
        self.file_cancel_button = QPushButton("取消")
        self.file_cancel_button.setObjectName("TxFileCancel")
        self.file_cancel_button.clicked.connect(lambda: self.fileSendControl.emit("cancel"))
        for w in (self.file_chunk_spin, self.file_interval_spin, self.file_close_check):
            row2.addWidget(w)
        row2.addStretch(1)
        row2.addWidget(self.file_progress)
        row2.addWidget(self.file_start_button)
        row2.addWidget(self.file_pause_button)
        row2.addWidget(self.file_cancel_button)

        layout.addLayout(row1)
        layout.addLayout(row2)
        self._selected_file: str | None = None
        self._file_paused = False
        return self.file_drawer

    def _on_file_drawer_toggled(self, checked: bool) -> None:
        self.file_drawer.setVisible(checked)

    def _on_pick_file(self) -> None:
        from PySide6.QtWidgets import QFileDialog

        path, _ = QFileDialog.getOpenFileName(self, "选择要发送的文件", "", "全部文件 (*)")
        if path:
            self.set_selected_file(path)

    def set_selected_file(self, path: str) -> None:
        from pathlib import Path as _Path

        self._selected_file = path
        p = _Path(path)
        if p.exists():
            import datetime

            size = p.stat().st_size
            mtime = datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            self.file_path_label.setText(p.name)
            self.file_meta_label.setText(f"{size:,} B · 修改 {mtime} · 可发送")
        else:
            self.file_path_label.setText(p.name)
            self.file_meta_label.setText("文件不可用")

    def _on_file_start(self) -> None:
        if not self._selected_file:
            self.statusMessage.emit("请先选择文件。", "fault")
            return
        self.file_progress.setText("0% · 0 B / 0 B")
        self.fileSendRequested.emit(
            {
                "path": self._selected_file,
                "chunk_size": self.file_chunk_spin.value(),
                "interval_ms": self.file_interval_spin.value(),
                "close_after": self.file_close_check.isChecked(),
            }
        )

    def _on_file_pause_toggle(self) -> None:
        self._file_paused = not self._file_paused
        self.file_pause_button.setText("继续" if self._file_paused else "暂停")
        self.fileSendControl.emit("pause" if self._file_paused else "resume")

    def set_file_progress(self, status) -> None:
        pct = int(status.progress_ratio * 100)
        self.file_progress.setText(
            f"{pct}% · {status.confirmed_bytes:,} B / {status.total_bytes:,} B · "
            f"{status.rate_bytes_per_s/1024:.1f} KB/s"
        )
