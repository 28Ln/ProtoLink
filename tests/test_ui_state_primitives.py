import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtWidgets import QApplication

from protolink.ui.command_palette import CommandPalette, PaletteCommand
from protolink.ui.widgets.fault_card import FaultCard
from protolink.ui.widgets.state_chip import StateChip
from protolink.ui.widgets.state_view import StateView


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_state_chip_and_state_view_expose_five_state_contract(qapp: QApplication) -> None:
    chip = StateChip("READY", "normal")
    for state in ("normal", "empty", "waiting", "processing", "fault"):
        chip.set_state(state, state.upper())
        assert chip.property("state") == state
        assert chip.text() == state.upper()

    invoked: list[bool] = []
    view = StateView(kind="empty", title="空", detail="没有数据")
    view.set_state(
        "fault",
        "故障",
        "证据保留",
        action_text="重试",
        action=lambda: invoked.append(True),
    )
    assert view.property("state") == "fault"
    view._action.click()
    assert invoked == [True]


def test_fault_card_fields_and_recovery_signal(qapp: QApplication) -> None:
    card = FaultCard()
    card.set_fault(
        code="MODBUS_EX_02",
        owner="modbus_tcp",
        boundary="仅当前请求失败",
        evidence="exception 0x02",
        last_success="上次成功 10:00:00",
        recovery="重试",
    )
    assert card._code.text() == "MODBUS_EX_02"
    assert card._owner.text() == "owner: modbus_tcp"
    assert "仅当前请求失败" in card._summary.text()
    assert "exception 0x02" in card._evidence.text()
    assert card._recovery.text() == "重试"

    seen: list[bool] = []
    card.recovery_requested.connect(lambda: seen.append(True))
    card._recovery.click()
    assert seen == [True]


def test_command_palette_filters_and_runs_command(qapp: QApplication) -> None:
    invoked: list[str] = []
    commands = [
        PaletteCommand("转到：Modbus", "协议调试", "modbus 模块", lambda: invoked.append("modbus")),
        PaletteCommand("打开帮助", "快捷键与状态", "help 帮助", lambda: invoked.append("help")),
    ]
    parent = StateView()
    parent.resize(800, 600)
    parent.show()
    palette = CommandPalette(parent, lambda: commands)
    palette.open_near_parent()
    qapp.processEvents()

    assert palette.isVisible()
    assert palette.list.count() == 2
    palette.input.setText("帮助")
    qapp.processEvents()
    assert palette.list.count() == 1
    palette._activate_current()
    assert invoked == ["help"]
    assert palette.isVisible() is False
    palette.close()
    parent.close()
