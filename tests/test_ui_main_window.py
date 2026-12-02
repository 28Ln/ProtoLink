from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.name == "nt" and "QT_QPA_FONTDIR" not in os.environ:
    # match production/capture font dir so offscreen metrics match real Windows;
    # without this, offscreen falls back to a wider font and layout width checks
    # are measured against a font no real user sees.
    _fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if _fonts.exists():
        os.environ["QT_QPA_FONTDIR"] = str(_fonts)

pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDockWidget, QLabel

from protolink.core.bootstrap import bootstrap_app_context
from protolink.presentation import APPLICATION_TITLE
from protolink.ui.main_window import ProtoLinkMainWindow


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_main_window_exposes_packet_console_as_dock(qapp: QApplication, tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    window = ProtoLinkMainWindow(
        workspace=context.workspace,
        inspector=context.packet_inspector,
        data_tools_service=context.data_tools_service,
        network_tools_service=context.network_tools_service,
        serial_service=context.serial_session_service,
        mqtt_client_service=context.mqtt_client_service,
        mqtt_server_service=context.mqtt_server_service,
        tcp_client_service=context.tcp_client_service,
        tcp_server_service=context.tcp_server_service,
        udp_service=context.udp_service,
        packet_replay_service=context.packet_replay_service,
        register_monitor_service=context.register_monitor_service,
        rule_engine_service=context.rule_engine_service,
        auto_response_runtime_service=context.auto_response_runtime_service,
        script_console_service=context.script_console_service,
        timed_task_service=context.timed_task_service,
        channel_bridge_runtime_service=context.channel_bridge_runtime_service,
    )
    window.show()
    qapp.processEvents()

    dock = window.findChild(QDockWidget, "PacketInspectorDock")

    assert dock is not None
    assert dock.windowTitle().startswith("报文分析台")
    assert dock.widget() is window.packet_console
    labels = [label.text() for label in window.findChildren(QLabel)]
    # v9 dashboard (P7-04) replaces the old "选择模块开始" card + hero for the
    # dashboard; it carries its own PageHeader and 4 metric cards. The hero is
    # hidden on P7 pages to avoid a double title.
    assert window.hero.isVisible() is False
    assert window.dashboard_page.header.title_label.text() == "工作台总览"
    metric_labels = [label.text() for label in window.findChildren(QLabel) if label.objectName() == "MetricStripLabel"]
    assert "活跃会话" in metric_labels and "今日帧" in metric_labels
    assert "今日帧" in metric_labels and "证据完整度" in metric_labels
    assert "当前项目" in labels
    assert "快速导航" in labels
    assert window.workspace_meta_label.text() == "悬停可查看日志、抓包与导出目录。"
    assert "抓包：" in window.workspace_meta_label.toolTip()
    # dashboard context rail supplies quick actions; it does not use the generic
    # 概览/清单 tab pair.
    assert window.module_context_stack.currentWidget() is not window.module_context_tabs
    dash_labels = [label.text() for label in window.dashboard_context.findChildren(QLabel)]
    assert "快捷动作" in dash_labels
    assert "证据保留" in dash_labels
    assert window.windowTitle() == APPLICATION_TITLE
    assert window.windowFlags() & Qt.WindowType.FramelessWindowHint
    assert window.title_bar.context_label.isVisible() is False
    assert window.title_bar.maximize_button.text() == "□"
    assert window.panel_stack.height() >= 180
    assert dock.height() < window.height() // 2
    assert window.module_context_surface.isVisible() is True
    window.context_toggle_button.click()
    qapp.processEvents()
    assert window.module_context_surface.isVisible() is False
    window.context_toggle_button.click()
    qapp.processEvents()
    assert window.module_context_surface.isVisible() is True
    modbus_rtu_index = next(index for index, module in enumerate(window.modules) if module.key == "modbus_rtu_lab")
    window.module_list.setCurrentRow(modbus_rtu_index)
    qapp.processEvents()
    # P7 C page: custom right rail → 运行状态; title bar still shows module name
    assert window.name_label.text() == "运行状态"
    assert window.title_bar.context_label.isVisible() is True
    assert window.title_bar.context_label.text() == "Modbus RTU 调试台"
    assert window.modbus_rtu_panel.isVisible() is True
    assert window.serial_panel.isVisible() is False
    tcp_index = next(index for index, module in enumerate(window.modules) if module.key == "tcp_client")
    window.module_list.setCurrentRow(tcp_index)
    qapp.processEvents()
    # P7 B page: custom right rail, so the rail header reads 运行状态
    assert window.name_label.text() == "运行状态"
    assert window.tcp_client_panel.isVisible() is True
    assert window.modbus_rtu_panel.isVisible() is False
    mqtt_index = next(index for index, module in enumerate(window.modules) if module.key == "mqtt_client")
    window.module_list.setCurrentRow(mqtt_index)
    qapp.processEvents()
    assert window.mqtt_client_panel.isVisible() is True
    assert window.tcp_client_panel.isVisible() is False
    mqtt_server_index = next(index for index, module in enumerate(window.modules) if module.key == "mqtt_server")
    window.module_list.setCurrentRow(mqtt_server_index)
    qapp.processEvents()
    assert window.mqtt_server_panel.isVisible() is True
    assert window.mqtt_client_panel.isVisible() is False
    modbus_tcp_index = next(index for index, module in enumerate(window.modules) if module.key == "modbus_tcp_lab")
    window.module_list.setCurrentRow(modbus_tcp_index)
    qapp.processEvents()
    assert window.modbus_tcp_panel.isVisible() is True
    assert window.mqtt_server_panel.isVisible() is False
    tcp_server_index = next(index for index, module in enumerate(window.modules) if module.key == "tcp_server")
    window.module_list.setCurrentRow(tcp_server_index)
    qapp.processEvents()
    assert window.tcp_server_panel.isVisible() is True
    assert window.modbus_tcp_panel.isVisible() is False
    udp_index = next(index for index, module in enumerate(window.modules) if module.key == "udp_lab")
    window.module_list.setCurrentRow(udp_index)
    qapp.processEvents()
    assert window.udp_panel.isVisible() is True
    assert window.tcp_server_panel.isVisible() is False
    register_index = next(index for index, module in enumerate(window.modules) if module.key == "register_monitor")
    window.module_list.setCurrentRow(register_index)
    qapp.processEvents()
    assert window.register_monitor_panel.isVisible() is True
    assert window.udp_panel.isVisible() is False
    automation_index = next(index for index, module in enumerate(window.modules) if module.key == "automation_rules")
    window.module_list.setCurrentRow(automation_index)
    qapp.processEvents()
    assert window.automation_rules_panel.isVisible() is True
    assert window.register_monitor_panel.isVisible() is False
    data_tools_index = next(index for index, module in enumerate(window.modules) if module.key == "data_tools")
    window.module_list.setCurrentRow(data_tools_index)
    qapp.processEvents()
    assert window.data_tools_panel.isVisible() is True
    assert window.automation_rules_panel.isVisible() is False
    network_tools_index = next(index for index, module in enumerate(window.modules) if module.key == "network_tools")
    window.module_list.setCurrentRow(network_tools_index)
    qapp.processEvents()
    # P7 D page: custom right rail → 运行状态
    assert window.name_label.text() == "运行状态"
    assert window.network_tools_panel.isVisible() is True
    assert window.data_tools_panel.isVisible() is False
    script_index = next(index for index, module in enumerate(window.modules) if module.key == "script_console")
    window.module_list.setCurrentRow(script_index)
    qapp.processEvents()
    # P7 D page: custom right rail → 运行状态
    assert window.name_label.text() == "运行状态"
    assert window.script_console_panel is not None
    assert window.script_console_panel.isVisible() is True
    assert window.network_tools_panel.isVisible() is False
    serial_index = next(index for index, module in enumerate(window.modules) if module.key == "serial_studio")
    window.module_list.setCurrentRow(serial_index)
    qapp.processEvents()
    assert window.name_label.text() == "运行状态"
    assert window.serial_panel.isVisible() is True
    # v9 (P3-01): serial rail is a 状态/帧详情 tab pair, default 帧详情; the
    # shared summary tabs are replaced for this page.
    assert window.module_context_stack.currentWidget() is not window.module_context_tabs
    assert window.serial_rail_tabs.count() == 2
    assert window.serial_rail_tabs.tabText(0) == "状态"
    assert window.serial_rail_tabs.tabText(1) == "帧详情"
    assert window.serial_rail_tabs.currentIndex() == 1
    # status folds live on the 状态 tab; select it to assert they render
    window.serial_rail_tabs.setCurrentIndex(0)
    qapp.processEvents()
    assert window.serial_panel.context_widget.link_fold.isVisible() is True
    window.serial_rail_tabs.setCurrentIndex(1)
    qapp.processEvents()
    panel_height = window.serial_panel.height()
    window.statusBar().hide()
    qapp.processEvents()
    assert window.serial_panel.height() >= panel_height
    assert window.serial_rail_tabs.isVisible() is True
    window.statusBar().show()
    qapp.processEvents()
    window.close()
    qapp.processEvents()

    compact_window = ProtoLinkMainWindow(
        workspace=context.workspace,
        inspector=context.packet_inspector,
        data_tools_service=context.data_tools_service,
        network_tools_service=context.network_tools_service,
        serial_service=context.serial_session_service,
        mqtt_client_service=context.mqtt_client_service,
        mqtt_server_service=context.mqtt_server_service,
        tcp_client_service=context.tcp_client_service,
        tcp_server_service=context.tcp_server_service,
        udp_service=context.udp_service,
        packet_replay_service=context.packet_replay_service,
        register_monitor_service=context.register_monitor_service,
        rule_engine_service=context.rule_engine_service,
        auto_response_runtime_service=context.auto_response_runtime_service,
        script_console_service=context.script_console_service,
        timed_task_service=context.timed_task_service,
        channel_bridge_runtime_service=context.channel_bridge_runtime_service,
    )
    compact_window.resize(1200, 760)
    compact_window.show()
    qapp.processEvents()
    assert compact_window.module_context_surface.isVisible() is True
    assert 220 <= compact_window.module_context_surface.width() <= 250
    assert compact_window.context_toggle_button.text() == "隐藏"
    context.serial_session_service.shutdown()
    context.mqtt_client_service.shutdown()
    context.mqtt_server_service.shutdown()
    context.tcp_client_service.shutdown()
    context.tcp_server_service.shutdown()
    context.udp_service.shutdown()
    context.packet_replay_service.shutdown()
    context.timed_task_service.shutdown()
    context.channel_bridge_runtime_service.shutdown()
    compact_window.close()


def _build_window(context):
    return ProtoLinkMainWindow(
        workspace=context.workspace,
        inspector=context.packet_inspector,
        data_tools_service=context.data_tools_service,
        network_tools_service=context.network_tools_service,
        serial_service=context.serial_session_service,
        mqtt_client_service=context.mqtt_client_service,
        mqtt_server_service=context.mqtt_server_service,
        tcp_client_service=context.tcp_client_service,
        tcp_server_service=context.tcp_server_service,
        udp_service=context.udp_service,
        packet_replay_service=context.packet_replay_service,
        register_monitor_service=context.register_monitor_service,
        rule_engine_service=context.rule_engine_service,
        auto_response_runtime_service=context.auto_response_runtime_service,
        script_console_service=context.script_console_service,
        timed_task_service=context.timed_task_service,
        channel_bridge_runtime_service=context.channel_bridge_runtime_service,
    )


def test_serial_page_rail_widths_and_console_height(qapp: QApplication, tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    window = _build_window(context)
    window.resize(1440, 900)
    window.show()
    qapp.processEvents()
    window._select_module_by_key("serial_studio")
    qapp.processEvents()

    # four-row serial shell: rail is a 状态/帧详情 tab pair, default 帧详情
    assert window.serial_rail_tabs.count() == 2
    assert window.serial_rail_tabs.currentIndex() == 1
    # 1440: Set A rail 300, send workbench 224
    assert 290 <= window.module_context_surface.width() <= 310
    assert window.serial_panel.console.height() == 224
    # serial page compacts the packet console dock to a 34px summary
    assert window.packet_console_dock.maximumHeight() == 32

    window.resize(1280, 800)
    qapp.processEvents()
    # 1280: rail 278, send workbench 198
    assert 270 <= window.module_context_surface.width() <= 286
    assert window.serial_panel.console.height() == 198

    # leaving serial keeps the shared rail and the compact 34px evidence strip:
    # every P7 page now matches the prototype's 32px bottom dock instead of
    # surrendering 132–208px of page height to the packet console.
    window.module_list.setCurrentRow(0)
    qapp.processEvents()
    assert window.packet_console_dock.maximumHeight() == 32
    assert window.packet_console.isVisible() is False
    context.serial_session_service.shutdown()
    window.close()


def test_reduced_motion_disables_animation_but_keeps_state(qapp: QApplication, tmp_path: Path) -> None:
    from protolink.ui.motion import duration, is_reduced_motion, set_reduced_motion
    from protolink.ui.widgets.module_header import FoldPanel

    try:
        set_reduced_motion(True)
        assert is_reduced_motion() is True
        assert duration("page") == 0 and duration("fold") == 0
        # fold jumps to final state with no animation object
        fold = FoldPanel("链路")
        content = QLabel("x")
        fold.set_content(content)
        fold.set_expanded(True, animate=True)
        assert fold.is_expanded() is True
        assert fold._animation is None  # no animation created under reduced motion
    finally:
        set_reduced_motion(None)


def test_motion_toggle_in_title_bar(qapp: QApplication, tmp_path: Path) -> None:
    from protolink.ui.motion import is_reduced_motion, set_reduced_motion

    set_reduced_motion(None)
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    window = _build_window(context)
    window.show()
    qapp.processEvents()
    try:
        window.set_reduced_motion(True)
        assert is_reduced_motion() is True
        assert window.title_bar.motion_button.isChecked() is True
        assert window.title_bar.motion_button.text() == "动效 关"
        window.set_reduced_motion(False)
        assert window.title_bar.motion_button.text() == "动效 开"
    finally:
        set_reduced_motion(None)
        context.serial_session_service.shutdown()
        window.close()


def test_sidebar_width_scales_for_dpi(qapp: QApplication, tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    window = _build_window(context)
    window.resize(1280, 800)
    window.show()
    qapp.processEvents()
    # Set A sidebar widths track the 1180/1280/1440/1920 prototypes
    assert window._sidebar_width() in {176, 182, 200, 220}
    assert window._sidebar.width() == window._sidebar_width()
    context.serial_session_service.shutdown()
    window.close()


def test_escape_closes_top_layer(qapp: QApplication, tmp_path: Path) -> None:
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    window = _build_window(context)
    window.show()
    qapp.processEvents()
    window.toggle_help_drawer()
    qapp.processEvents()
    assert window.help_drawer.isVisible() is True
    window.keyPressEvent(_esc_event())
    qapp.processEvents()
    assert window.help_drawer.isVisible() is False
    context.serial_session_service.shutdown()
    window.close()


def _esc_event():
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtCore import QEvent

    return QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Escape, Qt.KeyboardModifier.NoModifier)


def _max_hoverflow(window) -> int:
    """Worst horizontal overflow across visible QScrollAreas (real layout)."""
    from PySide6.QtWidgets import QScrollArea

    worst = 0
    for sa in window.findChildren(QScrollArea):
        if sa.isVisible() and sa.width() > 50 and sa.height() > 30:
            hb = sa.horizontalScrollBar()
            if hb is not None:
                worst = max(worst, hb.maximum())
    return worst


@pytest.mark.parametrize("key", ["dashboard", "serial_studio"])
@pytest.mark.parametrize("size", [(1440, 900), (1280, 800)])
def test_context_rail_has_no_horizontal_overflow(qapp, tmp_path, key, size):
    """Regression: dashboard/serial right rail must not clip at 1440 or 1280.

    PathLabel (no elision) forced ~34px and FrameDetail nav buttons forced ~30px
    horizontal overflow in the ContextScrollArea before the ElidedLabel +
    tighter nav padding fixes. Serial is checked on its preset (状态) tab, which
    holds the widest content.
    """
    context = bootstrap_app_context(tmp_path, persist_settings=False)
    window = _build_window(context)
    window.resize(*size)
    window.show()
    qapp.processEvents()
    window._select_module_by_key(key)
    qapp.processEvents()
    if key == "serial_studio" and hasattr(window, "serial_rail_tabs"):
        window.serial_rail_tabs.setCurrentIndex(0)
        qapp.processEvents()
    window.resize(*size)
    window.resize(*size)  # force a re-layout pass
    qapp.processEvents()
    assert _max_hoverflow(window) <= 8, f"{key} @ {size} horizontally overflows"
    context.serial_session_service.shutdown()
    window.close()
