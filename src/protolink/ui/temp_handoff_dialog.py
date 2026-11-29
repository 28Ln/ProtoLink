from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from protolink.core.packet_inspector import PacketInspectorState
from protolink.core.temp_handoff import HandoffOptions, write_handoff_bundle
from protolink.core.workspace import WorkspaceLayout


class TempHandoffDialog(QDialog):
    """Local-only handoff export. Credentials are redacted by the core writer."""

    def __init__(
        self,
        workspace: WorkspaceLayout,
        inspector: PacketInspectorState,
        *,
        module_names: tuple[str, ...] = (),
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.workspace = workspace
        self.inspector = inspector
        self.module_names = module_names
        self.setObjectName("TempHandoffDialog")
        self.setWindowTitle("临时交接")
        self.setModal(False)
        self.setMinimumWidth(480)
        self.resize(500, 320)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        title = QLabel("临时交接包")
        title.setObjectName("SectionTitle")
        detail = QLabel(
            "本机生成，不上传云端、不依赖账号；默认脱敏，24 小时后失效。"
            "凭据永不进入交接包。"
        )
        detail.setObjectName("MetaLabel")
        detail.setWordWrap(True)

        self.include_entries = QCheckBox("包含最近 30 条报文摘要")
        self.include_entries.setChecked(True)
        self.include_payload = QCheckBox("包含原始载荷（可能含敏感字节，默认关闭）")
        self.include_payload.setChecked(False)

        safety = QLabel("导出位置：工作区 exports/handoff；只写本机磁盘。")
        safety.setObjectName("MetaLabel")
        safety.setWordWrap(True)

        self.result_label = QLabel("尚未生成。")
        self.result_label.setObjectName("MetaLabel")
        self.result_label.setWordWrap(True)
        self.result_label.setMinimumHeight(54)
        self.result_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        self.generate_button = QPushButton("生成交接包")
        self.generate_button.setObjectName("PrimaryButton")
        self.generate_button.clicked.connect(self._on_generate)
        self.close_button = QPushButton("关闭")
        self.close_button.clicked.connect(self.close)

        actions = QHBoxLayout()
        actions.addStretch(1)
        actions.addWidget(self.close_button)
        actions.addWidget(self.generate_button)

        layout.addWidget(title)
        layout.addWidget(detail)
        layout.addWidget(self.include_entries)
        layout.addWidget(self.include_payload)
        layout.addWidget(safety)
        layout.addWidget(self.result_label)
        layout.addLayout(actions)

    def _on_generate(self) -> None:
        options = HandoffOptions(
            include_recent_entries=self.include_entries.isChecked(),
            include_raw_payload=self.include_payload.isChecked(),
        )
        try:
            bundle = write_handoff_bundle(
                self.workspace,
                self.inspector,
                module_names=self.module_names,
                options=options,
            )
        except Exception as exc:
            self.result_label.setText(f"生成失败：{exc}")
            return
        self.result_label.setText(
            f"已生成：{bundle.path.name}\n"
            f"位置：exports/handoff · 条目 {bundle.entry_count} · 载荷 {bundle.payload_count}\n"
            f"失效：{bundle.expires_at.isoformat()}"
        )
