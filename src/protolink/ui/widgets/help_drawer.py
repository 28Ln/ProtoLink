from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDockWidget, QTextEdit


class HelpDrawer(QDockWidget):
    """Right-side reference drawer; not a blocking modal and not a fake tour."""

    def __init__(self, parent=None) -> None:
        super().__init__("帮助", parent)
        self.setObjectName("HelpDrawer")
        self.setMinimumWidth(320)
        self.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea)
        self.text = QTextEdit()
        self.text.setObjectName("HelpDrawerText")
        self.text.setReadOnly(True)
        self.text.setPlainText(
            "\n\n".join(
                (
                    "先看状态，再看动作\n状态不是皮肤：正常、空、等待、处理中、异常。异常必须回答“谁、发生了什么、现在能不能操作、下一步是什么、数据会不会丢”。",
                    "长数据\n视图暂停时采集继续；冻结条会显示 +N。加载更早只改变可见窗口，不删除原始证据。",
                    "快捷键\nCtrl+K 打开命令面板；Esc 关闭；? 打开本帮助。",
                    "安全边界\n临时交接只在本机生成，默认脱敏、24h 失效；凭据永不进入交接包。",
                )
            )
        )
        self.setWidget(self.text)
        self.hide()
