from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

class FaultCard(QFrame):
    """Bounded fault surface: code, owner, boundary, evidence, last success, recovery."""

    recovery_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("FaultCard")
        self._code = QLabel("FAULT —")
        self._code.setObjectName("FaultCode")
        self._owner = QLabel("owner: —")
        self._owner.setObjectName("FaultOwner")
        self._summary = QLabel("对象故障；其他链路仍在线。")
        self._summary.setWordWrap(True)
        self._evidence = QLabel("evidence: —")
        self._evidence.setObjectName("FaultOwner")
        self._last_success = QLabel("上次成功: —")
        self._last_success.setObjectName("FaultOwner")
        self._recovery = QPushButton("恢复动作")
        self._recovery.setObjectName("PrimaryButton")
        self._recovery.clicked.connect(self.recovery_requested.emit)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.addWidget(self._code, 1)
        head.addWidget(self._owner)

        details = QHBoxLayout()
        details.setContentsMargins(0, 0, 0, 0)
        details.addWidget(self._evidence, 1)
        details.addWidget(self._last_success)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(11, 9, 11, 9)
        layout.setSpacing(5)
        layout.addLayout(head)
        layout.addWidget(self._summary)
        layout.addLayout(details)
        layout.addWidget(self._recovery, 0, Qt.AlignmentFlag.AlignLeft)

    def set_fault(
        self,
        *,
        code: str,
        owner: str,
        boundary: str,
        evidence: str,
        last_success: str,
        recovery: str,
    ) -> None:
        self._code.setText(code)
        self._owner.setText(f"owner: {owner}")
        self._summary.setText(boundary)
        self._evidence.setText(f"evidence: {evidence}")
        self._last_success.setText(f"上次成功: {last_success}")
        self._recovery.setText(recovery)
