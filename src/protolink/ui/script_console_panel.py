from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from protolink.application.script_console_service import ScriptConsoleService, ScriptConsoleSnapshot
from protolink.core.script_host import ScriptLanguage
from protolink.ui.text import READY_TEXT, script_language_text
from protolink.ui.widgets.p7_primitives import DetailPane, EvidenceStrip, PageTabs, WorkbenchPage

_TEMPLATES = (
    ("回声", "result = payload"),
    ("上下文加一", "result = value + 1"),
    ("打印", "print(value)\nresult = value"),
    ("十六进制", "result = payload.hex()"),
)


class ScriptConsolePanel(QWidget):
    """D · 工具母版 for the script console: left templates, center editor + output,
    right rail error stack / timing / workspace path."""

    def __init__(self, service: ScriptConsoleService) -> None:
        super().__init__()
        self.service = service
        self._syncing = False
        self._build_ui()
        self.service.subscribe(self.refresh)
        self.refresh(self.service.snapshot)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.page = WorkbenchPage()
        self.page.set_side_visible(False)
        self.page.header.set_page(
            eyebrow="工具 · 脚本控制台",
            title="脚本控制台",
            subtitle="左侧模板 → 中间编辑器与输出 → 右侧错误/耗时/工作区路径。",
        )
        help_button = self.page.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")

        # status/notice strip (compat labels)
        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.notice_label = QLabel("受控执行中，脚本运行在脚本主机内且自动归档到工作区。")
        self.notice_label.setObjectName("MetaLabel")
        self.notice_label.setWordWrap(True)
        strip = QWidget()
        sl = QVBoxLayout(strip)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.setSpacing(2)
        sl.addWidget(self.status_label)
        sl.addWidget(self.notice_label)
        self.page.add_main(strip, 0)

        # controls
        self.language_combo = QComboBox()
        self.language_combo.currentIndexChanged.connect(self._on_language_changed)
        self.timeout_spin = QDoubleSpinBox()
        self.timeout_spin.setRange(0.1, 30.0)
        self.timeout_spin.setSingleStep(0.1)
        self.timeout_spin.valueChanged.connect(self.service.set_timeout_seconds)
        self.context_input = QLineEdit()
        self.context_input.setPlaceholderText('JSON 上下文，例如 {"value": 21}')
        self.context_input.textChanged.connect(self.service.set_context_text)
        self.run_button = QPushButton("运行脚本")
        self.run_button.clicked.connect(self.service.run_script)

        controls = QWidget()
        cl = QHBoxLayout(controls)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(6)
        cl.addWidget(QLabel("语言"))
        cl.addWidget(self.language_combo)
        cl.addWidget(QLabel("超时(s)"))
        cl.addWidget(self.timeout_spin)
        cl.addWidget(QLabel("上下文"))
        cl.addWidget(self.context_input, 1)
        cl.addWidget(self.run_button)
        self.page.add_main(controls, 0)

        self.tabs = PageTabs(("编辑器", "输出", "错误证据"))
        self.page.add_main(self.tabs, 1)

        # editor tab: templates + code
        editor = QWidget()
        editor_layout = QHBoxLayout(editor)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        editor_layout.setSpacing(10)

        left = QFrame()
        left.setObjectName("Panel")
        left.setFixedWidth(170)
        ll = QVBoxLayout(left)
        ll.setContentsMargins(10, 8, 10, 8)
        ll.setSpacing(4)
        lt = QLabel("脚本模板")
        lt.setObjectName("SectionTitle")
        module_title = QLabel("脚本控制台")
        module_title.setObjectName("SectionTitle")
        self.template_list = QListWidget()
        self.template_list.setObjectName("ScriptTemplateList")
        for name, _code in _TEMPLATES:
            self.template_list.addItem(name)
        self.template_list.itemClicked.connect(self._on_template_clicked)
        ll.addWidget(module_title)
        ll.addWidget(lt)
        ll.addWidget(self.template_list, 1)

        code_column = QWidget()
        code_layout = QVBoxLayout(code_column)
        code_layout.setContentsMargins(0, 0, 0, 0)
        code_layout.setSpacing(4)
        code_title = QLabel("脚本")
        code_title.setObjectName("SectionTitle")
        self.code_input = QTextEdit()
        self.code_input.textChanged.connect(self._on_code_changed)
        code_layout.addWidget(code_title)
        code_layout.addWidget(self.code_input, 1)

        editor_layout.addWidget(left, 0)
        editor_layout.addWidget(code_column, 1)
        self.tabs.add_tab("编辑器", editor, stretch=1)

        # output tab
        output = QWidget()
        output_layout = QVBoxLayout(output)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.setSpacing(4)
        out_title = QLabel("输出")
        out_title.setObjectName("SectionTitle")
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        output_layout.addWidget(out_title)
        output_layout.addWidget(self.output_text, 1)
        self.tabs.add_tab("输出", output, stretch=1)

        # compat labels (result / script file / error)
        self.result_label = QLabel()
        self.result_label.setObjectName("MetaLabel")
        self.script_file_label = QLabel()
        self.script_file_label.setObjectName("MetaLabel")
        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.setWordWrap(True)
        error_panel = QWidget()
        error_layout = QVBoxLayout(error_panel)
        error_layout.setContentsMargins(0, 0, 0, 0)
        error_layout.setSpacing(4)
        error_title = QLabel("错误证据")
        error_title.setObjectName("SectionTitle")
        error_layout.addWidget(error_title)
        error_layout.addWidget(self.result_label)
        error_layout.addWidget(self.script_file_label)
        error_layout.addWidget(self.error_label)
        error_layout.addStretch(1)
        self.tabs.add_tab("错误证据", error_panel, stretch=1)

        self.evidence = EvidenceStrip()
        self.page.set_evidence(self.evidence)

        # right rail
        self.console_context = QWidget()
        self.console_context.setObjectName("ScriptConsoleContext")
        ctx_layout = QVBoxLayout(self.console_context)
        ctx_layout.setContentsMargins(0, 0, 0, 0)
        ctx_layout.setSpacing(8)
        self.error_detail = DetailPane()
        self.error_detail.title_label.setText("错误与耗时")
        ctx_layout.addWidget(self.error_detail)
        card = QFrame()
        card.setObjectName("Panel")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 10, 12, 10)
        card_layout.setSpacing(3)
        ct = QLabel("工作区")
        ct.setObjectName("SectionTitle")
        self.workspace_label = QLabel("—")
        self.workspace_label.setObjectName("MetaLabel")
        self.workspace_label.setWordWrap(True)
        card_layout.addWidget(ct)
        card_layout.addWidget(self.workspace_label)
        ctx_layout.addWidget(card)
        ctx_layout.addStretch(1)
        self.context_widget = self.console_context

        outer.addWidget(self.page)

    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def _on_template_clicked(self, item) -> None:
        for name, code in _TEMPLATES:
            if name == item.text():
                self.code_input.setPlainText(code)
                break

    def refresh(self, snapshot: ScriptConsoleSnapshot) -> None:
        self._syncing = True
        try:
            self._rebuild_languages(snapshot)
            self.timeout_spin.setValue(snapshot.timeout_seconds)
            if self.context_input.text() != snapshot.context_text:
                self.context_input.setText(snapshot.context_text)
            if self.code_input.toPlainText() != snapshot.code:
                self.code_input.setPlainText(snapshot.code)
        finally:
            self._syncing = False

        lang_text = script_language_text(snapshot.selected_language) if snapshot.selected_language else "-"
        self.status_label.setText(f"执行次数: {snapshot.execution_count}    语言: {lang_text}")
        self.output_text.setPlainText(snapshot.last_output)
        self.result_label.setText(snapshot.last_result_text or "-")
        self.script_file_label.setText(snapshot.last_script_file or "-")
        self.error_label.setText(snapshot.last_error or READY_TEXT)
        self.run_button.setEnabled(snapshot.selected_language is not None and bool(snapshot.code.strip()))

        # right rail + state
        self.error_detail.set_detail(
            title="最近执行",
            badge=lang_text,
            raw="",
            pairs={
                "执行次数": str(snapshot.execution_count),
                "结果": snapshot.last_result_text or "—",
                "错误": snapshot.last_error or "无",
            },
        )
        self.workspace_label.setText(snapshot.last_script_file or "运行后脚本会归档到工作区")
        self.evidence.set_evidence(
            total=snapshot.execution_count,
            rendered=snapshot.execution_count,
            retention="脚本归档保留在工作区",
        )
        if snapshot.last_error:
            self.page.set_state(
                "fault",
                "脚本执行失败",
                f"{snapshot.last_error} · 输出与脚本文件保留，可修正后重试。",
                primary_text="重试",
                primary=self.service.run_script,
                secondary_text="复制错误",
                secondary=lambda: self._copy_error(snapshot.last_error or ""),
            )
        elif not snapshot.code.strip():
            self.page.set_state(
                "empty",
                "还没有脚本",
                "从左侧模板选择一个开始，或直接输入代码后运行。",
                primary_text="选择模板",
                primary=self._focus_templates,
                secondary_text="运行",
                secondary=self.service.run_script,
            )
        else:
            self.page.set_state("normal")

    def _focus_templates(self) -> None:
        self.template_list.setFocus()

    def _copy_error(self, text: str) -> None:
        from PySide6.QtGui import QGuiApplication

        QGuiApplication.clipboard().setText(text)

    def _rebuild_languages(self, snapshot: ScriptConsoleSnapshot) -> None:
        current = [self.language_combo.itemData(index) for index in range(self.language_combo.count())]
        desired = [language for language in snapshot.available_languages]
        if current != desired:
            self.language_combo.blockSignals(True)
            self.language_combo.clear()
            for language in snapshot.available_languages:
                self.language_combo.addItem(script_language_text(language), language)
            self.language_combo.blockSignals(False)
        if snapshot.selected_language is not None:
            index = self.language_combo.findData(snapshot.selected_language)
            if index >= 0:
                self.language_combo.setCurrentIndex(index)

    def _on_language_changed(self) -> None:
        if self._syncing:
            return
        value = self.language_combo.currentData()
        if value is None:
            return
        if not isinstance(value, ScriptLanguage):
            value = ScriptLanguage(str(value))
        self.service.set_language(value)

    def _on_code_changed(self) -> None:
        if self._syncing:
            return
        self.service.set_code(self.code_input.toPlainText())
