from __future__ import annotations

from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from protolink.application.packet_replay_service import PacketReplayExecutionService
from protolink.core.app_logging import get_application_logger
from protolink.core.packet_inspector import PacketInspectorState
from protolink.core.workspace import WorkspaceLayout
from protolink.ui.packet_console import PacketConsoleWidget
from protolink.ui.widgets.p7_primitives import DetailPane, EvidenceStrip, WorkbenchPage

logger = get_application_logger("ui.packet_inspector")


class PacketInspectorPanel(QWidget):
    """D · 工具母版: a first-class 报文分析台 page.

    It *embeds* the existing :class:`PacketConsoleWidget` (and therefore its
    ``PacketTableModel``) rather than building a second packet model, so the page
    and the bottom Dock always show the same evidence. Filtering, detail,
    payload view and replay all come from the wrapped widget.
    """

    def __init__(
        self,
        inspector: PacketInspectorState,
        *,
        replay_service: PacketReplayExecutionService | None = None,
        workspace: WorkspaceLayout | None = None,
    ) -> None:
        super().__init__()
        self.inspector = inspector
        self.replay_service = replay_service
        self.workspace = workspace
        self._build_ui()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.page = WorkbenchPage()
        self.page.set_side_visible(False)
        self.page.header.set_page(
            eyebrow="工具 · 报文分析台",
            title="报文分析台",
            subtitle="筛选 → 全宽报文表 → 选中报文详情；与底部 Dock 共用同一份证据。",
        )
        help_button = self.page.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.page.header.add_action("刷新", tooltip="刷新报文表", callback=self._refresh)

        # Reuse the existing console widget (single packet model).
        self.console = PacketConsoleWidget(
            self.inspector,
            replay_service=self.replay_service,
            workspace=self.workspace,
        )
        self.page.add_main(self.console, 1)

        self.evidence = EvidenceStrip()
        self.page.set_evidence(self.evidence)
        self._refresh()

        # right rail: selected entry detail (delegates to the console's payload)
        self.inspector_context = QWidget()
        self.inspector_context.setObjectName("PacketInspectorContext")
        ctx_layout = QVBoxLayout(self.inspector_context)
        ctx_layout.setContentsMargins(0, 0, 0, 0)
        ctx_layout.setSpacing(8)
        self.detail = DetailPane()
        self.detail.title_label.setText("选中报文")
        ctx_layout.addWidget(self.detail)

        card = QFrame()
        card.setObjectName("Panel")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(12, 10, 12, 10)
        cl.setSpacing(3)
        ct = QLabel("证据保留")
        ct.setObjectName("SectionTitle")
        self.retention_label = QLabel("原始字节保留 24h / 500MB；导出不改写原始 HEX。")
        self.retention_label.setObjectName("MetaLabel")
        self.retention_label.setWordWrap(True)
        cl.addWidget(ct)
        cl.addWidget(self.retention_label)
        ctx_layout.addWidget(card)
        ctx_layout.addStretch(1)

        self.context_widget = self.inspector_context

        # keep the rail in sync with the console's selection
        self.console.entry_list.selectionModel().currentRowChanged.connect(self._on_selection_changed)

        outer.addWidget(self.page)

    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def _refresh(self) -> None:
        try:
            self.console.refresh()
        except Exception:
            logger.exception("packet inspector refresh failed")
        total = len(self.inspector)
        self.evidence.set_evidence(
            total=total,
            rendered=total,
            retention="原始字节保留 24h / 500MB",
        )
        if total == 0:
            self.page.set_state(
                "empty",
                "还没有报文",
                "任一链路收发后，报文会自动汇入这里；底部 Dock 与页面共用同一份证据。",
                primary_text="刷新",
                primary=self._refresh,
            )
        else:
            self.page.set_state("normal")

    def _on_selection_changed(self, *_args) -> None:
        try:
            row = self.console.inspector.selected_entry_id
        except Exception:
            logger.exception("packet inspector selected_entry_id failed")
            row = None
        payload = ""
        try:
            payload = self.inspector.selected_payload_text()
        except Exception:
            logger.exception("packet inspector selected_payload_text failed")
            payload = ""
        self.detail.set_detail(
            title="选中报文",
            badge=(row[:8] if row else ""),
            raw=payload,
            pairs={"条目": row or "—"},
        )
