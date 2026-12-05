from __future__ import annotations

import os
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from PySide6.QtCore import QEvent, QPoint, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QKeySequence, QPainter, QPalette, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QDockWidget,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QStatusBar,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTabWidget,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
    QApplication,
)

from protolink.application.auto_response_runtime_service import AutoResponseRuntimeService
from protolink.application.channel_bridge_runtime_service import ChannelBridgeRuntimeService
from protolink.application.data_tools_service import DataToolsService
from protolink.application.network_tools_service import NetworkToolsService
from protolink.application.mqtt_client_service import MqttClientSessionService
from protolink.application.mqtt_server_service import MqttServerSessionService
from protolink.application.packet_replay_service import PacketReplayExecutionService
from protolink.application.register_monitor_service import RegisterMonitorService
from protolink.application.rule_engine_service import RuleEngineService
from protolink.application.script_console_service import ScriptConsoleService
from protolink.application.serial_service import SerialSessionService
from protolink.application.tcp_client_service import TcpClientSessionService
from protolink.application.tcp_server_service import TcpServerSessionService
from protolink.application.timed_task_service import TimedTaskService
from protolink.application.udp_service import UdpSessionService
from protolink.catalog import build_module_catalog
from protolink.core.demo_fixture import DemoFixtureError, load_demo_session
from protolink.core.models import FeatureModule
from protolink.core.packet_inspector import PacketInspectorState
from protolink.core.workspace import WorkspaceLayout
from protolink.presentation import (
    APPLICATION_SUBTITLE,
    APPLICATION_TITLE,
    display_module_area,
    display_module_status,
)
from protolink.ui.automation_rules_panel import AutomationRulesPanel
from protolink.ui.command_palette import CommandPalette, PaletteCommand
from protolink.ui.data_tools_panel import DataToolsPanel
from protolink.ui.design_tokens import asset_path, load_icons, load_pages
from protolink.ui.event_waveform_panel import EventWaveformPanel
from protolink.ui.modbus_rtu_panel import ModbusRtuLabPanel
from protolink.ui.modbus_tcp_panel import ModbusTcpLabPanel
from protolink.ui.mqtt_client_panel import MqttClientPanel
from protolink.ui.mqtt_server_panel import MqttServerPanel
from protolink.ui.network_tools_panel import NetworkToolsPanel
from protolink.ui.packet_console import PacketConsoleWidget
from protolink.ui.packet_inspector_panel import PacketInspectorPanel
from protolink.ui.register_monitor_panel import RegisterMonitorPanel
from protolink.ui.script_console_panel import ScriptConsolePanel
from protolink.ui.serial_panel import SerialStudioPanel
from protolink.ui.serial_context import SerialRailCard
from protolink.ui.tcp_client_panel import TcpClientPanel
from protolink.ui.tcp_server_panel import TcpServerPanel
from protolink.ui.temp_handoff_dialog import TempHandoffDialog
from protolink.ui.udp_panel import UdpPanel
from protolink.ui.widgets.help_drawer import HelpDrawer
from protolink.ui.widgets.elided_label import ElidedLabel
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EmptyState,
    PageHeader,
    PageTabs,
    RecordTable,
    WorkbenchPage,
)
from protolink.ui.widgets.set_a_dashboard import MiniBars, ThroughputChart, chart_card
from protolink.ui.widgets.state_chip import StateChip
from protolink.ui.widgets.toast import Toast


WINDOW_EDGE_MARGIN = 0
WINDOW_RESIZE_MARGIN = 6
CONTENT_SPLITTER_DETAIL_WIDTH = 390
PACKET_DOCK_TARGET_HEIGHT = 208
PACKET_DOCK_COMPACT_HEIGHT = 32

# Pages that render their own PageHeader and therefore hide the global hero
# (DESIGN_SPEC §3.1 in the P7 brief: one page head, no double title).
P7_HEADER_PAGES: set[str] = {
    "dashboard",
    "serial_studio",
    "tcp_client",
    "tcp_server",
    "udp_lab",
    "mqtt_client",
    "mqtt_server",
    "modbus_rtu_lab",
    "modbus_tcp_lab",
    "register_monitor",
    "automation_rules",
    "script_console",
    "packet_inspector",
    "event_waveform",
    "data_tools",
    "network_tools",
}

NAV_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("工作台", ("dashboard",)),
    (
        "传输链路",
        (
            "serial_studio",
            "tcp_client",
            "tcp_server",
            "udp_lab",
            "mqtt_client",
            "mqtt_server",
        ),
    ),
    ("协议调试", ("modbus_rtu_lab", "modbus_tcp_lab", "register_monitor")),
    ("自动化", ("automation_rules", "script_console")),
    (
        "共享能力",
        ("packet_inspector", "event_waveform", "data_tools", "network_tools"),
    ),
)
NAV_GROUP_BY_KEY = {
    module_key: group_name
    for group_name, module_keys in NAV_GROUPS
    for module_key in module_keys
}
NAV_FIRST_BY_GROUP = {
    module_keys[0]: group_name
    for group_name, module_keys in NAV_GROUPS
    if module_keys
}
NAV_ORDER = tuple(
    module_key
    for _group_name, module_keys in NAV_GROUPS
    for module_key in module_keys
)


class ModuleNavDelegate(QStyledItemDelegate):
    """Draw group eyebrows and Set A icon glyphs without extra rows.

    The 15 module rows must stay index-compatible with ``self.modules`` so
    existing selection and acceptance tests remain valid. Group headings are
    painted into the first row of each group instead of becoming list items.
    Icon glyphs come from ``assets/set-a/icons.json`` and are drawn with a
    symbol-capable font so the original prototype characters do not degrade
    into tofu boxes in the UI font.
    """

    def __init__(self, parent=None) -> None:  # noqa: ANN001
        super().__init__(parent)
        self._group_labels = NAV_FIRST_BY_GROUP
        self._icons = load_icons()

    def sizeHint(self, option: QStyleOptionViewItem, index) -> object:  # noqa: N802
        size = super().sizeHint(option, index)
        if index.data(Qt.ItemDataRole.UserRole) in self._group_labels:
            size.setHeight(size.height() + 8)
        return size

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802
        module_key = index.data(Qt.ItemDataRole.UserRole)
        group_name = self._group_labels.get(module_key)
        if group_name:
            painter.save()
            header = option.rect.adjusted(11, 1, -8, -(option.rect.height() - 13))
            font = QFont(option.font)
            font.setPixelSize(9)
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(option.palette.color(QPalette.ColorRole.Mid))
            painter.drawText(header, int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), group_name)
            painter.restore()
            option = QStyleOptionViewItem(option)
            option.rect = option.rect.adjusted(0, 10, 0, 0)

        # Draw the item background ourselves so icon and text share one
        # predictable content box; QSS padding is not applied to delegate text.
        opt = QStyleOptionViewItem(option)
        style = opt.widget.style() if opt.widget is not None else QApplication.style()
        style.drawPrimitive(QStyle.PrimitiveElement.PE_PanelItemViewItem, opt, painter, opt.widget)

        selected = bool(opt.state & QStyle.StateFlag.State_Selected)
        color = opt.palette.color(QPalette.ColorRole.Text)
        icon = self._icons.get(str(module_key), "")
        text = str(index.data(Qt.ItemDataRole.DisplayRole) or "")

        painter.save()
        painter.setPen(color)
        icon_font = QFont("Segoe UI Symbol")
        icon_font.setPixelSize(12)
        painter.setFont(icon_font)
        icon_rect = opt.rect.adjusted(8, 0, 0, 0)
        icon_rect.setWidth(18)
        painter.drawText(
            icon_rect,
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            icon,
        )

        painter.setFont(QFont(opt.font))
        text_rect = opt.rect.adjusted(32, 0, -8, 0)
        metrics = painter.fontMetrics()
        painter.drawText(
            text_rect,
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            metrics.elidedText(text, Qt.TextElideMode.ElideRight, text_rect.width()),
        )
        painter.restore()


def order_modules_for_nav(modules: list[FeatureModule]) -> list[FeatureModule]:
    """Stable v7 navigation order while keeping catalog keys untouched."""
    by_key = {module.key: module for module in modules}
    ordered = [by_key[key] for key in NAV_ORDER if key in by_key]
    seen = {module.key for module in ordered}
    ordered.extend(module for module in modules if module.key not in seen)
    return ordered




class WindowTitleBar(QFrame):
    def __init__(self, window: "ProtoLinkMainWindow") -> None:
        super().__init__(window)
        self._window = window
        self.setObjectName("TitleBar")

        self.setFixedHeight(38)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        brand_layout = QHBoxLayout()
        brand_layout.setContentsMargins(14, 0, 0, 0)
        brand_layout.setSpacing(8)

        self.title_label = QLabel("ProtoLink")
        self.title_label.setObjectName("TitleBarTitle")
        self.brand_mark = QLabel("PL")
        self.brand_mark.setObjectName("TitleBarMark")
        self.brand_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.brand_mark.setFixedSize(24, 24)
        logo = QPixmap(str(asset_path("logo-pl.svg")))
        if not logo.isNull():
            self.brand_mark.setText("")
            self.brand_mark.setPixmap(
                logo.scaled(
                    20,
                    20,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
            self.brand_mark.setToolTip("ProtoLink · Set A")
        self.subtitle_label = QLabel("LOCAL WORKBENCH")
        self.subtitle_label.setObjectName("TitleBarSubtitle")
        self.context_label = QLabel()
        self.context_label.setObjectName("TitleBarContext")
        self.context_label.setVisible(False)
        self.context_label.setMaximumWidth(260)

        brand_layout.addWidget(self.brand_mark)
        brand_layout.addWidget(self.title_label)
        brand_layout.addWidget(self.subtitle_label)
        brand_layout.addWidget(self.context_label)
        brand_layout.addStretch(1)

        layout.addLayout(brand_layout, 1)

        self.link_status = QLabel("LINK —")
        self.link_status.setObjectName("TopStatus")
        self.mem_status = QLabel("MEM —")
        self.mem_status.setObjectName("TopStatusWarn")
        self.theme_dark_button = self._build_theme_button("暗", "dark")
        self.theme_light_button = self._build_theme_button("亮", "light")
        self.theme_dark_button.setChecked(True)

        layout.addWidget(self.link_status)
        layout.addWidget(self.mem_status)
        layout.addWidget(self.theme_dark_button)
        layout.addWidget(self.theme_light_button)

        self.motion_button = QToolButton(self)
        self.motion_button.setObjectName("ThemeToggle")
        self.motion_button.setProperty("motion", True)
        self.motion_button.setCheckable(True)
        self.motion_button.setToolTip("减少动效：关闭页面/折叠/提示/行高亮/状态点动画，保留状态色")
        self._sync_motion_button()
        self.motion_button.toggled.connect(self._on_motion_toggled)
        layout.addWidget(self.motion_button)

        self.minimize_button = self._build_button("-", "最小化窗口", self._window.showMinimized)
        self.maximize_button = self._build_button("□", "最大化窗口", self._window.toggle_maximized)
        self.close_button = self._build_button("×", "关闭窗口", self._window.close, close_button=True)

        layout.addWidget(self.minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(self.close_button)

        self._sync_theme_buttons()

    def _build_theme_button(self, text: str, theme: str) -> QToolButton:
        button = QToolButton(self)
        button.setText(text)
        button.setToolTip(f"切换 {theme} 主题")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setObjectName("ThemeToggle")
        button.setCheckable(True)
        button.setAutoExclusive(True)
        button.clicked.connect(lambda: self._window.set_theme(theme))
        return button

    def _sync_theme_buttons(self) -> None:
        app = QApplication.instance()
        manager = getattr(app, "_protolink_theme_manager", None) if app is not None else None
        current = manager.theme if manager is not None else "dark"
        self.theme_dark_button.setChecked(current == "dark")
        self.theme_light_button.setChecked(current == "light")

    def _sync_motion_button(self) -> None:
        from protolink.ui.motion import is_reduced_motion

        reduced = is_reduced_motion()
        self.motion_button.blockSignals(True)
        self.motion_button.setChecked(reduced)
        self.motion_button.setText("动效 关" if reduced else "动效 开")
        self.motion_button.blockSignals(False)

    def _on_motion_toggled(self, reduced: bool) -> None:
        self.motion_button.setText("动效 关" if reduced else "动效 开")
        self._window.set_reduced_motion(reduced)

    def _build_button(
        self,
        text: str,
        tooltip: str,
        callback,
        *,
        close_button: bool = False,
    ) -> QToolButton:
        button = QToolButton(self)
        button.setText(text)
        button.setToolTip(tooltip)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setObjectName("WindowCloseButton" if close_button else "WindowButton")
        button.setFixedSize(32, 30)
        button.clicked.connect(callback)
        return button

    def set_context_text(self, text: str | None) -> None:
        normalized = (text or "").strip()
        if normalized:
            self.context_label.setText(normalized)
            self.context_label.show()
            return
        self.context_label.clear()
        self.context_label.hide()

    def sync_window_state(self, maximized: bool) -> None:
        self.maximize_button.setText("❐" if maximized else "□")
        self.maximize_button.setToolTip("还原窗口" if maximized else "最大化窗口")

    def mouseDoubleClickEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._window.toggle_maximized()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and not self._window.isMaximized():
            handle = self._window.windowHandle()
            if handle is not None and handle.startSystemMove():
                event.accept()
                return
        super().mousePressEvent(event)


class ProtoLinkMainWindow(QMainWindow):
    def __init__(
        self,
        workspace: WorkspaceLayout,
        inspector: PacketInspectorState,
        data_tools_service: DataToolsService,
        network_tools_service: NetworkToolsService,
        serial_service: SerialSessionService,
        mqtt_client_service: MqttClientSessionService,
        mqtt_server_service: MqttServerSessionService,
        tcp_client_service: TcpClientSessionService,
        tcp_server_service: TcpServerSessionService,
        udp_service: UdpSessionService,
        packet_replay_service: PacketReplayExecutionService,
        register_monitor_service: RegisterMonitorService,
        rule_engine_service: RuleEngineService,
        auto_response_runtime_service: AutoResponseRuntimeService | None = None,
        script_console_service: ScriptConsoleService | None = None,
        timed_task_service: TimedTaskService | None = None,
        channel_bridge_runtime_service: ChannelBridgeRuntimeService | None = None,
    ) -> None:
        super().__init__()
        self.workspace = workspace
        self.inspector = inspector
        self.data_tools_service = data_tools_service
        self.network_tools_service = network_tools_service
        self.serial_service = serial_service
        self.mqtt_client_service = mqtt_client_service
        self.mqtt_server_service = mqtt_server_service
        self.tcp_client_service = tcp_client_service
        self.tcp_server_service = tcp_server_service
        self.udp_service = udp_service
        self.packet_replay_service = packet_replay_service
        self.register_monitor_service = register_monitor_service
        self.rule_engine_service = rule_engine_service
        self.auto_response_runtime_service = auto_response_runtime_service
        self.script_console_service = script_console_service
        self.timed_task_service = timed_task_service
        self.channel_bridge_runtime_service = channel_bridge_runtime_service
        self.modules = order_modules_for_nav(build_module_catalog())
        self._panel_pages: dict[str, QWidget] = {}
        self._module_context_pages: dict[str, QWidget] = {}
        self._fixture_applied_pages: set[str] = set()
        self._set_a_pages = {page["key"]: page for page in load_pages()}
        self._initial_layout_applied = False
        self._module_context_visible = True
        self._module_context_auto_collapsed = False
        self._last_context_splitter_sizes: list[int] | None = None
        self._setup_window()
        self._build_ui()
        self._populate_modules()
        self.module_list.setCurrentRow(0)

    def _apply_ui_fixture_from_env(self) -> bool:
        """Demo/verification-only fixture entry; production env is untouched."""
        page = os.environ.get("PROTOLINK_FIXTURE_PAGE", "").strip()
        if page != "serial_studio":
            return False
        configured = os.environ.get("PROTOLINK_FIXTURE_PATH", "").strip()
        candidates = []
        if configured:
            candidates.append(Path(configured).expanduser())
        candidates.append(
            Path(__file__).resolve().parents[3]
            / "design"
            / "p8"
            / "fixtures"
            / "serial_studio.normal.json"
        )
        path = next((candidate for candidate in candidates if candidate.exists()), None)
        if path is None:
            return False
        import json

        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return False
        panel = getattr(self, "serial_panel", None)
        if panel is not None and hasattr(panel, "apply_ui_fixture"):
            panel.apply_ui_fixture(payload)
            return True
        return False

    def _setup_window(self) -> None:
        self.setWindowTitle(APPLICATION_TITLE)
        self.resize(1480, 920)
        self.setMinimumSize(1180, 760)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setDockOptions(
            QMainWindow.DockOption.AnimatedDocks
            | QMainWindow.DockOption.AllowNestedDocks
            | QMainWindow.DockOption.AllowTabbedDocks
        )
        self.setMouseTracking(True)

    def set_theme(self, theme: str) -> None:
        app = QApplication.instance()
        if app is None:
            return
        manager = getattr(app, "_protolink_theme_manager", None)
        if manager is None:
            from protolink.ui.theme_qt import ThemeManager

            manager = ThemeManager(app, theme=theme, persist=False)
            manager.apply()
            app._protolink_theme_manager = manager
        else:
            manager.apply(theme)
        self.title_bar._sync_theme_buttons()
        if hasattr(self, "toast"):
            self.toast.show_message(f"已切换到{'亮色' if theme == 'light' else '暗色'}主题", tone="ok")

    def set_reduced_motion(self, reduced: bool) -> None:
        """Toggle reduced motion, persist it, and refresh the title-bar toggle."""
        from protolink.ui.motion import set_reduced_motion

        set_reduced_motion(reduced)
        try:
            from PySide6.QtCore import QSettings

            QSettings("ProtoLink", "ProtoLink").setValue("ui/reduced_motion", bool(reduced))
        except Exception:
            pass
        if hasattr(self, "title_bar"):
            self.title_bar._sync_motion_button()
        if hasattr(self, "toast"):
            self.toast.show_message("已开启减少动效" if reduced else "已关闭减少动效（恢复动效）", tone="ok")

    def _build_ui(self) -> None:
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(WINDOW_EDGE_MARGIN, WINDOW_EDGE_MARGIN, WINDOW_EDGE_MARGIN, WINDOW_EDGE_MARGIN)
        root_layout.setSpacing(0)

        surface = QFrame()
        surface.setObjectName("WindowSurface")
        surface_layout = QVBoxLayout(surface)
        surface_layout.setContentsMargins(0, 0, 0, 0)
        surface_layout.setSpacing(0)

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        # Prototype: sidebar 0–200, shell 200–1440 with no gutter between them.
        body_layout.setSpacing(0)

        sidebar = self._build_sidebar()
        content = self._build_content_area()

        # Reference: the 200px sidebar runs the full 900px height; the 38px
        # topbar only spans the shell (x=200..1440). Mounting the title bar
        # inside the content column reproduces that split.
        self.title_bar = WindowTitleBar(self)
        content_layout = content.layout()
        content_layout.insertWidget(0, self.title_bar)

        body_layout.addWidget(sidebar)
        body_layout.addWidget(content, 1)

        surface_layout.addWidget(body, 1)
        root_layout.addWidget(surface, 1)

        self.setCentralWidget(root)
        self._build_packet_console_dock()
        self._build_help_drawer()
        self._build_status_bar()
        self.toast = Toast(self)
        self.command_palette = CommandPalette(self, self._palette_commands)
        self.command_shortcut = QShortcut(QKeySequence("Ctrl+K"), self)
        self.command_shortcut.activated.connect(self.show_command_palette)
        self.title_bar.sync_window_state(self.isMaximized())

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(self._sidebar_width())
        self._sidebar = sidebar

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 10, 10, 10)
        sidebar_layout.setSpacing(6)

        title = QLabel("快速导航")
        title.setObjectName("SectionTitle")
        subtitle = QLabel("按业务链路切换模块。")
        subtitle.setObjectName("MetaLabel")
        subtitle.setWordWrap(True)
        self.nav_subtitle = subtitle

        workspace_card = QFrame()
        workspace_card.setObjectName("WorkspaceCard")
        self.workspace_card = workspace_card
        workspace_layout = QVBoxLayout(workspace_card)
        workspace_layout.setContentsMargins(12, 12, 12, 12)
        workspace_layout.setSpacing(4)

        workspace_title = QLabel("当前项目")
        workspace_title.setObjectName("WorkspaceEyebrow")
        workspace_name = QLabel(self._format_workspace_name(self.workspace.root))
        workspace_name.setObjectName("WorkspaceTitle")
        self.workspace_label = QLabel(self._format_sidebar_path(self.workspace.root, keep_segments=2))
        self.workspace_label.setObjectName("PathLabel")
        self.workspace_label.setWordWrap(True)
        self.workspace_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.workspace_label.setToolTip(str(self.workspace.root))

        self.workspace_meta_label = QLabel("悬停可查看日志、抓包与导出目录。")
        self.workspace_meta_label.setObjectName("MetaLabel")
        self.workspace_meta_label.setWordWrap(True)
        self.workspace_meta_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.workspace_meta_label.setToolTip(self._workspace_paths_tooltip())

        workspace_layout.addWidget(workspace_title)
        workspace_layout.addWidget(workspace_name)
        workspace_layout.addWidget(self.workspace_label)
        workspace_layout.addWidget(self.workspace_meta_label)

        module_header = QHBoxLayout()
        module_header.setContentsMargins(0, 0, 0, 0)
        module_header.setSpacing(8)
        module_title = QLabel("全部模块")
        module_title.setObjectName("SectionTitle")
        module_count = QLabel(f"{len(self.modules)} 项")
        module_count.setObjectName("SidebarPill")
        module_header.addWidget(module_title)
        module_header.addStretch(1)
        module_header.addWidget(module_count)

        self.module_list = QListWidget()
        self.module_list.setObjectName("ModuleList")
        self.module_list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.module_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.module_list.setItemDelegate(ModuleNavDelegate(self.module_list))
        self.module_list.currentRowChanged.connect(self._on_module_changed)

        sidebar_layout.addWidget(title)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addWidget(workspace_card)
        sidebar_layout.addLayout(module_header)
        sidebar_layout.addWidget(self.module_list, 1)
        return sidebar

    def _build_content_area(self) -> QWidget:
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        # Zero spacing: the prototype shell stacks topbar / pagehead / tabs /
        # linkbar / content / evidence edge to edge (pagehead→tabs and
        # linkbar→content touch directly), so the page chrome and body must not
        # inherit the old 8px band.
        content_layout.setSpacing(0)

        hero = QFrame()
        hero.setObjectName("Hero")
        hero.setFixedHeight(74)
        self.hero = hero
        hero_layout = QHBoxLayout(hero)
        hero_layout.setContentsMargins(12, 8, 12, 8)
        hero_layout.setSpacing(10)

        hero_copy = QVBoxLayout()
        hero_copy.setContentsMargins(0, 0, 0, 0)
        hero_copy.setSpacing(2)

        hero_title_row = QHBoxLayout()
        hero_title_row.setContentsMargins(0, 0, 0, 0)
        hero_title_row.setSpacing(8)
        hero_title = QLabel("连接、调试与分析")
        hero_title.setObjectName("HeroTitle")
        hero_state = StateChip("LOCAL", "normal")
        hero_state.setToolTip("本地工作区；无账号、无云同步")
        self.hero_title_label = hero_title
        self.hero_state = hero_state
        hero_title_row.addWidget(hero_title)
        hero_title_row.addWidget(hero_state)
        self.help_button = QToolButton()
        self.help_button.setObjectName("HelpButton")
        self.help_button.setText("?")
        self.help_button.setToolTip("打开帮助：状态、长数据、快捷键与安全边界")
        self.help_button.clicked.connect(self.toggle_help_drawer)
        hero_title_row.addWidget(self.help_button)
        hero_title_row.addStretch(1)

        hero_subtitle = QLabel("在同一桌面工作区内完成连接配置、协议验证、数据记录与自动化处理。")
        hero_subtitle.setObjectName("HeroSubtitle")
        hero_subtitle.setWordWrap(True)
        self.hero_subtitle_label = hero_subtitle

        hero_copy.addLayout(hero_title_row)
        hero_copy.addWidget(hero_subtitle)

        hero_layout.addLayout(hero_copy, 1)
        hero_layout.addWidget(self._build_stats_panel(), 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        panel_surface = QFrame()
        panel_surface.setObjectName("Panel")
        panel_layout = QVBoxLayout(panel_surface)
        panel_layout.setContentsMargins(0, 0, 0, 0)
        panel_layout.setSpacing(0)

        # Pages that own a cross-content top zone (Set A serial: 页头 / 页签 /
        # 链路条 across the 1240px main column) mount their chrome here, above
        # the splitter, so the right rail starts *below* the link bar exactly
        # as the reference does.
        self.page_chrome_host = QWidget()
        self.page_chrome_host.setObjectName("PageChromeHost")
        self.page_chrome_host.setVisible(False)
        page_chrome_layout = QVBoxLayout(self.page_chrome_host)
        page_chrome_layout.setContentsMargins(0, 0, 0, 0)
        page_chrome_layout.setSpacing(0)

        self.panel_stack = QStackedWidget()
        self.panel_stack.setObjectName("PanelStack")

        # Pages that own a cross-content top zone (Set A serial: 页头 / 页签 /
        # 链路条 across the 1240px main column) use this host *outside* the
        # splitter, so the right rail starts below the link bar exactly as the
        # reference does. The host joins the splitter's left column when a
        # serial page is active and detaches otherwise.
        self.page_chrome_host = QWidget()
        self.page_chrome_host.setObjectName("PageChromeHost")
        self.page_chrome_host.setVisible(False)
        page_chrome_layout = QVBoxLayout(self.page_chrome_host)
        page_chrome_layout.setContentsMargins(0, 0, 0, 0)
        page_chrome_layout.setSpacing(0)

        panel_layout.addWidget(self.panel_stack, 1)

        context_surface = QFrame()
        context_surface.setObjectName("Panel")
        context_surface.setMinimumWidth(340)
        context_surface.setMaximumWidth(430)
        context_layout = QVBoxLayout(context_surface)
        context_layout.setContentsMargins(0, 0, 0, 0)
        context_layout.setSpacing(6)

        section_header = QHBoxLayout()
        section_header.setContentsMargins(0, 0, 0, 0)
        section_header.setSpacing(8)
        self.name_label = QLabel()
        self.name_label.setObjectName("ModuleTitle")
        self.name_label.setWordWrap(True)
        self.context_toggle_button = QToolButton()
        self.context_toggle_button.setObjectName("SubtleButton")
        self.context_toggle_button.setText("隐藏")
        self.context_toggle_button.setToolTip("隐藏或显示右侧概览")
        self.context_toggle_button.setAutoRaise(False)
        self.context_toggle_button.clicked.connect(self.toggle_module_context)
        section_header.addWidget(self.name_label, 1)
        section_header.addWidget(self.context_toggle_button)
        self.meta_label = QLabel()
        self.meta_label.setObjectName("MetaLabel")
        self.meta_label.setWordWrap(True)
        self._section_header_widget = QWidget()
        section_header_host = QVBoxLayout(self._section_header_widget)
        section_header_host.setContentsMargins(0, 0, 0, 0)
        section_header_host.setSpacing(0)
        section_header_host.addLayout(section_header)
        section_header_host.addWidget(self.meta_label)

        self.module_context_tabs = QTabWidget()
        self.module_context_tabs.setObjectName("MainContentTabs")
        self.module_context_tabs.setDocumentMode(True)

        self.summary_text = QTextEdit()
        self.summary_text.setReadOnly(True)
        self.summary_text.setPlaceholderText("这里会显示模块的主要能力、适用场景与使用边界。")

        self.acceptance_text = QTextEdit()
        self.acceptance_text.setReadOnly(True)
        self.acceptance_text.setPlaceholderText("这里会显示建议的操作清单与验证要点。")

        summary_page = QWidget()
        summary_layout = QVBoxLayout(summary_page)
        summary_layout.setContentsMargins(0, 0, 0, 0)
        summary_layout.addWidget(self.summary_text, 1)

        acceptance_page = QWidget()
        acceptance_layout = QVBoxLayout(acceptance_page)
        acceptance_layout.setContentsMargins(0, 0, 0, 0)
        acceptance_layout.addWidget(self.acceptance_text, 1)

        self.module_context_tabs.addTab(summary_page, "概览")
        self.module_context_tabs.addTab(acceptance_page, "清单")

        context_layout.addWidget(self._section_header_widget)
        self.module_context_stack = QStackedWidget()
        self.module_context_stack.setObjectName("ModuleContextStack")
        self.module_context_stack.addWidget(self.module_context_tabs)
        context_layout.addWidget(self.module_context_stack, 1)

        self.content_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.content_splitter.setObjectName("MainContentSplitter")
        self.content_splitter.setChildrenCollapsible(False)
        # Reference `.content` gap is 10px between main and rail.
        self.content_splitter.setHandleWidth(10)
        self.content_splitter.addWidget(panel_surface)
        self.content_splitter.addWidget(context_surface)
        self.content_splitter.setStretchFactor(0, 4)
        self.content_splitter.setStretchFactor(1, 1)
        self.module_context_surface = context_surface

        # Reference `.content` insets the main/rail row by 12px either side and
        # 10px above / 8px below, matching the prototype's
        # `padding:10px 12px 8px` grid.
        content_row = QWidget()
        content_row.setObjectName("PageContentRow")
        content_row_layout = QVBoxLayout(content_row)
        content_row_layout.setContentsMargins(12, 10, 12, 8)
        content_row_layout.setSpacing(0)
        content_row_layout.addWidget(self.content_splitter, 1)
        self.page_content_row = content_row

        self._content_row_layout = content_row_layout

        # Bottom evidence strip host: full main-column width below the splitter
        # (reference y=842, w=1240), same rationale as page_chrome_host.
        self.page_evidence_host = QWidget()
        self.page_evidence_host.setObjectName("PageEvidenceHost")
        self.page_evidence_host.setVisible(False)
        page_evidence_layout = QVBoxLayout(self.page_evidence_host)
        page_evidence_layout.setContentsMargins(0, 0, 0, 0)
        page_evidence_layout.setSpacing(0)

        content_layout.addWidget(hero)
        content_layout.addWidget(self.page_chrome_host, 0)
        content_layout.addWidget(content_row, 1)
        content_layout.addWidget(self.page_evidence_host, 0)

        self._build_module_panels()
        return content

    def _build_dashboard_panel(self) -> QWidget:
        """A · 总览母版: metrics → recent sessions → module health → 24h throughput.

        Right rail (context_widget): quick actions / runtime state / evidence.
        Uses live inspector data; empty when no sessions have been recorded.
        """
        page = WorkbenchPage()
        page.set_side_visible(False)  # host owns the rail
        page.header.set_page(
            eyebrow="WORKBENCH · OVERVIEW",
            title="工作台总览",
            subtitle="一屏判断：链路是否健康、最近会话发生了什么、下一步该点哪里。",
        )
        page.header.set_state("normal", "可用")
        help_button = page.header.add_action(
            "?", tooltip="打开帮助：状态、长数据、快捷键与安全边界", callback=self.toggle_help_drawer
        )
        help_button.setObjectName("HelpButton")
        page.header.add_action("刷新", tooltip="刷新最近会话与模块健康", callback=self._refresh_dashboard)
        self.dashboard_page = page

        self.dashboard_tabs = PageTabs(("总览", "最近会话", "模块健康"))
        page.add_main(self.dashboard_tabs, 1)

        overview = QWidget()
        overview_layout = QVBoxLayout(overview)
        overview_layout.setContentsMargins(0, 0, 0, 0)
        overview_layout.setSpacing(8)

        status_strip = QFrame()
        status_strip.setObjectName("P7LinkBar")
        status_strip.setFixedHeight(24)
        status_layout = QHBoxLayout(status_strip)
        status_layout.setContentsMargins(10, 0, 10, 0)
        status_layout.setSpacing(6)
        local_dot = QLabel("●")
        local_dot.setObjectName("P7LinkDot")
        local_dot.setProperty("state", "normal")
        local_text = QLabel("LOCAL · 本机优先 · 无云同步")
        local_text.setObjectName("P7LinkState")
        status_layout.addWidget(local_dot)
        status_layout.addWidget(local_text)
        status_layout.addStretch(1)
        legend = QLabel("状态")
        legend.setObjectName("MetaLabel")
        status_layout.addWidget(legend)
        for state in ("正常", "空态", "等待", "加载", "异常", "故障"):
            chip = QLabel(state)
            chip.setObjectName("HeroBadge")
            status_layout.addWidget(chip)
        overview_layout.addWidget(status_strip)

        # 4 metric cards -------------------------------------------------------
        self.dashboard_metric_row = QFrame()
        self.dashboard_metric_row.setObjectName("MetricStrip")
        self.dashboard_metric_row.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
        )
        self.dashboard_metric_row.setFixedHeight(104)
        metric_layout = QHBoxLayout(self.dashboard_metric_row)
        metric_layout.setContentsMargins(0, 0, 0, 0)
        metric_layout.setSpacing(8)
        self._dashboard_metrics: dict[str, QLabel] = {}
        for key, label in (
            ("sessions", "活跃会话"),
            ("frames", "今日帧"),
            ("errors", "异常"),
            ("integrity", "证据完整度"),
        ):
            cell = QFrame()
            cell.setObjectName("MetricCell")
            cell.setProperty("state", "normal")
            cell.setSizePolicy(
                QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
            )
            cl = QVBoxLayout(cell)
            cl.setContentsMargins(10, 7, 10, 7)
            cl.setSpacing(1)
            name = QLabel(label)
            name.setObjectName("MetricStripLabel")
            value = QLabel("0")
            value.setObjectName("MetricStripValue")
            unit = QLabel("")
            unit.setObjectName("MetricStripUnit")
            value_row = QHBoxLayout()
            value_row.setContentsMargins(0, 0, 0, 0)
            value_row.setSpacing(3)
            value_row.addWidget(value)
            value_row.addWidget(unit)
            value_row.addStretch(1)
            cl.addWidget(name)
            cl.addLayout(value_row)
            metric_layout.addWidget(cell, 1)
            self._dashboard_metrics[key] = value
            setattr(self, f"_metric_cell_{key}", cell)
        overview_layout.addWidget(self.dashboard_metric_row)

        # 24h throughput chart -------------------------------------------------
        self.dashboard_chart = ThroughputChart()
        self.dashboard_chart_card = chart_card(
            self.dashboard_chart,
            subtitle="按分钟聚合 · 峰值 — · 合计 —",
        )
        overview_layout.addWidget(self.dashboard_chart_card)

        # preview row: recent sessions 2fr + module health 1fr ---------------
        preview_row = QWidget()
        preview_layout = QHBoxLayout(preview_row)
        preview_layout.setContentsMargins(0, 0, 0, 0)
        preview_layout.setSpacing(8)

        recent_col = QWidget()
        recent_layout = QVBoxLayout(recent_col)
        recent_layout.setContentsMargins(0, 0, 0, 0)
        recent_layout.setSpacing(4)
        recent_heading = QLabel("最近会话")
        recent_heading.setObjectName("SectionTitle")
        recent_layout.addWidget(recent_heading)
        self.dashboard_recent_preview = RecordTable()
        self.dashboard_recent_preview.set_columns(
            [
                {"key": "target", "label": "会话 / 目标"},
                {"key": "state", "label": "状态", "width": 64},
                {"key": "time", "label": "最近", "width": 76},
                {"key": "frames", "label": "帧", "width": 52},
            ]
        )
        self.dashboard_recent_preview.setMinimumHeight(168)
        self.dashboard_recent_preview.record_selected.connect(
            self._on_dashboard_session_selected
        )
        recent_layout.addWidget(self.dashboard_recent_preview, 1)

        health_col = QWidget()
        health_layout = QVBoxLayout(health_col)
        health_layout.setContentsMargins(0, 0, 0, 0)
        health_layout.setSpacing(4)
        health_heading = QLabel("模块健康")
        health_heading.setObjectName("SectionTitle")
        health_layout.addWidget(health_heading)
        self.dashboard_health_preview = QFrame()
        self.dashboard_health_preview.setObjectName("Panel")
        self._health_preview_grid = QGridLayout(self.dashboard_health_preview)
        self._health_preview_grid.setContentsMargins(10, 7, 10, 7)
        self._health_preview_grid.setHorizontalSpacing(8)
        self._health_preview_grid.setVerticalSpacing(2)
        self.dashboard_health_preview.setMinimumHeight(168)
        health_layout.addWidget(self.dashboard_health_preview, 1)

        preview_layout.addWidget(recent_col, 2)
        preview_layout.addWidget(health_col, 1)
        overview_layout.addWidget(preview_row)

        # risk table -----------------------------------------------------------
        risk_heading = QLabel("待处理风险")
        risk_heading.setObjectName("SectionTitle")
        overview_layout.addWidget(risk_heading)
        self.dashboard_risk_preview = RecordTable()
        self.dashboard_risk_preview.set_columns(
            [
                {"key": "time", "label": "时间", "width": 82},
                {"key": "category", "label": "类别", "width": 132},
                {"key": "detail", "label": "事件"},
            ]
        )
        self.dashboard_risk_preview.setMinimumHeight(126)
        overview_layout.addWidget(self.dashboard_risk_preview, 1)
        self.dashboard_tabs.add_tab("总览", overview, stretch=1)

        # recent sessions (1fr) -----------------------------------------------
        recent_title = QLabel("最近会话")
        recent_title.setObjectName("SectionTitle")
        self.dashboard_tabs.add_tab("最近会话", recent_title, stretch=0)
        self.dashboard_sessions = RecordTable()
        self.dashboard_sessions.set_columns(
            [
                {"key": "target", "label": "会话 / 目标"},
                {"key": "state", "label": "状态", "width": 80},
                {"key": "time", "label": "最近时间", "width": 92},
                {"key": "frames", "label": "帧数", "width": 64},
            ]
        )
        self.dashboard_sessions.record_selected.connect(self._on_dashboard_session_selected)
        self.dashboard_tabs.add_tab("最近会话", self.dashboard_sessions, stretch=1)

        # module health matrix ------------------------------------------------
        health_title = QLabel("模块健康")
        health_title.setObjectName("SectionTitle")
        self.dashboard_tabs.add_tab("模块健康", health_title, stretch=0)
        self.dashboard_health = QFrame()
        self.dashboard_health.setObjectName("Panel")
        self._health_grid = QGridLayout(self.dashboard_health)
        self._health_grid.setContentsMargins(10, 8, 10, 8)
        self._health_grid.setHorizontalSpacing(10)
        self._health_grid.setVerticalSpacing(4)
        self.dashboard_tabs.add_tab("模块健康", self.dashboard_health, stretch=0)

        # right rail context --------------------------------------------------
        self.dashboard_context = QWidget()
        self.dashboard_context.setObjectName("DashboardContext")
        ctx_layout = QVBoxLayout(self.dashboard_context)
        ctx_layout.setContentsMargins(0, 0, 0, 0)
        ctx_layout.setSpacing(8)

        quick = QFrame()
        quick.setObjectName("WorkspaceCard")
        self.dashboard_quick_card = quick
        quick_layout = QVBoxLayout(quick)
        quick_layout.setContentsMargins(12, 10, 12, 10)
        quick_layout.setSpacing(6)
        quick_title = QLabel("快捷动作")
        quick_title.setObjectName("SectionTitle")
        quick_layout.addWidget(quick_title)
        for text, key in (
            ("新建会话", "serial_studio"),
            ("解析一帧", "packet_inspector"),
            ("运行脚本", "script_console"),
            ("网络诊断", "network_tools"),
        ):
            button = QPushButton(text)
            button.setObjectName("ModuleAction")
            button.clicked.connect(lambda _c=False, k=key: self._select_module_by_key(k))
            quick_layout.addWidget(button)
        ctx_layout.addWidget(quick)

        waveform_card = QFrame()
        waveform_card.setObjectName("Panel")
        self.dashboard_waveform_card = waveform_card
        waveform_layout = QVBoxLayout(waveform_card)
        waveform_layout.setContentsMargins(12, 10, 12, 10)
        waveform_layout.setSpacing(5)
        waveform_head = QHBoxLayout()
        waveform_head.setContentsMargins(0, 0, 0, 0)
        waveform_head.setSpacing(6)
        waveform_title = QLabel("事件波形")
        waveform_title.setObjectName("SectionTitle")
        waveform_meta = QLabel("最近 60s")
        waveform_meta.setObjectName("MetaLabel")
        waveform_open = QPushButton("打开")
        waveform_open.setObjectName("ModuleAction")
        waveform_open.clicked.connect(
            lambda _c=False: self._select_module_by_key("event_waveform")
        )
        waveform_head.addWidget(waveform_title)
        waveform_head.addWidget(waveform_meta)
        waveform_head.addStretch(1)
        waveform_head.addWidget(waveform_open)
        waveform_layout.addLayout(waveform_head)
        self.dashboard_mini_bars = MiniBars()
        waveform_layout.addWidget(self.dashboard_mini_bars)
        ctx_layout.addWidget(waveform_card)

        runtime_card = QFrame()
        runtime_card.setObjectName("Panel")
        self.dashboard_runtime_card = runtime_card
        runtime_layout = QVBoxLayout(runtime_card)
        runtime_layout.setContentsMargins(12, 10, 12, 10)
        runtime_layout.setSpacing(4)
        runtime_head = QHBoxLayout()
        runtime_head.setContentsMargins(0, 0, 0, 0)
        runtime_title = QLabel("运行状态")
        runtime_title.setObjectName("SectionTitle")
        runtime_badge = QLabel("LIVE")
        runtime_badge.setObjectName("HeroBadge")
        runtime_head.addWidget(runtime_title)
        runtime_head.addStretch(1)
        runtime_head.addWidget(runtime_badge)
        runtime_layout.addLayout(runtime_head)
        self.dashboard_link_value = QLabel("—")
        self.dashboard_rtt_value = QLabel("—")
        self.dashboard_rx_tx_value = QLabel("0 / 0")
        self.dashboard_last_error = QLabel("—")
        for label, value in (
            ("链路", self.dashboard_link_value),
            ("RTT", self.dashboard_rtt_value),
            ("RX / TX", self.dashboard_rx_tx_value),
            ("最后错误", self.dashboard_last_error),
        ):
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            key = QLabel(label)
            key.setObjectName("ContextKey")
            value.setObjectName("ContextValue")
            value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            row.addWidget(key)
            row.addStretch(1)
            row.addWidget(value)
            runtime_layout.addLayout(row)
        ctx_layout.addWidget(runtime_card)

        state_card = QFrame()
        state_card.setObjectName("Panel")
        self.dashboard_state_card = state_card
        state_layout = QVBoxLayout(state_card)
        state_layout.setContentsMargins(12, 10, 12, 10)
        state_layout.setSpacing(4)
        ws_eyebrow = QLabel("当前项目")
        ws_eyebrow.setObjectName("WorkspaceEyebrow")
        ws_name = QLabel(self._format_workspace_name(self.workspace.root))
        ws_name.setObjectName("WorkspaceTitle")
        ws_path = ElidedLabel(self._format_sidebar_path(self.workspace.root, keep_segments=2))
        ws_path.setObjectName("PathLabel")
        ws_path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        ws_path.setToolTip(self._workspace_paths_tooltip())
        self.dashboard_workspace_name = ws_name
        self.dashboard_workspace_path = ws_path
        self.dashboard_runtime = QLabel("本地优先 · 无账号 · 无云同步")
        self.dashboard_runtime.setObjectName("MetaLabel")
        self.dashboard_runtime.setWordWrap(True)
        state_layout.addWidget(ws_eyebrow)
        state_layout.addWidget(ws_name)
        state_layout.addWidget(ws_path)
        state_layout.addWidget(self.dashboard_runtime)
        ctx_layout.addWidget(state_card)

        evidence_card = QFrame()
        evidence_card.setObjectName("Panel")
        self.dashboard_evidence_card = evidence_card
        ev_layout = QVBoxLayout(evidence_card)
        ev_layout.setContentsMargins(12, 10, 12, 10)
        ev_layout.setSpacing(3)
        ev_title = QLabel("证据保留")
        ev_title.setObjectName("SectionTitle")
        self.dashboard_evidence = QLabel("原始字节保留 24h / 500MB；底部报文台可筛选、解析、回放。")
        self.dashboard_evidence.setObjectName("MetaLabel")
        self.dashboard_evidence.setWordWrap(True)
        ev_layout.addWidget(ev_title)
        ev_layout.addWidget(self.dashboard_evidence)
        ctx_layout.addWidget(evidence_card)
        ctx_layout.addStretch(1)

        page.context_widget = self.dashboard_context
        self._refresh_dashboard()
        return page

    def _refresh_dashboard(self) -> None:
        if not hasattr(self, "dashboard_sessions"):
            return
        if os.environ.get("PROTOLINK_DEMO") == "1":
            try:
                fixture = load_demo_session()
            except DemoFixtureError:
                pass
            else:
                self._apply_demo_dashboard(fixture)
                return
        rows = self.inspector.all_rows()
        levels = self.inspector.counts_by_level()
        from protolink.core.logging import LogLevel

        errors = levels.get(LogLevel.ERROR, 0) + levels.get(LogLevel.WARNING, 0)
        sessions = self.inspector.available_session_ids()
        self._dashboard_metrics["sessions"].setText(f"{len(sessions):,}")
        self._dashboard_metrics["frames"].setText(f"{len(rows):,}")
        self._dashboard_metrics["errors"].setText(f"{errors:,}")
        self._dashboard_metrics["integrity"].setText("100%" if rows else "—")
        self._metric_cell_errors.setProperty("state", "fault" if errors else "normal")
        for key in ("sessions", "frames", "errors", "integrity"):
            cell = getattr(self, f"_metric_cell_{key}")
            style = cell.style()
            if style is not None:
                style.unpolish(cell)
                style.polish(cell)

        # 24h throughput: real timestamps, no synthetic bars.
        now = datetime.now()
        buckets = [0] * 24
        for row in rows:
            timestamp = getattr(row, "timestamp", None)
            if timestamp is None:
                continue
            if timestamp.tzinfo is not None:
                timestamp = timestamp.replace(tzinfo=None)
            age = now - timestamp
            if timedelta(0) <= age < timedelta(hours=24):
                index = 23 - int(age.total_seconds() // 3600)
                if 0 <= index < 24:
                    buckets[index] += 1
        self.dashboard_chart.set_buckets(buckets, total=sum(buckets))
        if hasattr(self.dashboard_chart_card, "meta_label"):
            self.dashboard_chart_card.meta_label.setText(
                f"按分钟聚合 · 峰值 {max(buckets):,} · 合计 {sum(buckets):,}"
            )
        if hasattr(self, "dashboard_mini_bars"):
            self.dashboard_mini_bars.set_values(buckets[-12:])
        if hasattr(self, "dashboard_link_value"):
            self.dashboard_link_value.setText("已连接" if sessions else "未连接")
            self.dashboard_rtt_value.setText("—")
            self.dashboard_rx_tx_value.setText(f"{len(rows):,} / 0")
            last_error = next(
                (row.message for row in reversed(rows) if row.level == LogLevel.ERROR),
                "—",
            )
            self.dashboard_last_error.setText(last_error[:22])

        # recent sessions from real inspector rows (last 6 sessions)
        recent = []
        seen_sessions = set()
        for row in reversed(rows[-400:]):
            sid = row.session_id or "本地会话"
            if sid in seen_sessions:
                continue
            seen_sessions.add(sid)
            recent.append(
                {
                    "target": f"{sid[:8] if row.session_id else '本地'} · {row.category}",
                    "state": "异常" if row.level == LogLevel.ERROR else "正常",
                    "time": row.timestamp.strftime("%H:%M:%S"),
                    "frames": str(len([r for r in rows if (r.session_id or '本地会话') == sid])),
                }
            )
            if len(recent) >= 6:
                break
        if recent:
            self.dashboard_sessions.set_rows(recent)
            self.dashboard_recent_preview.set_rows(recent[:4])
        else:
            self.dashboard_sessions.set_empty(
                True,
                "还没有会话记录",
                "在左侧选择模块并开始一次连接，最近的会话会出现在这里。",
                action_text="新建会话",
                action=lambda: self._select_module_by_key("serial_studio"),
            )
            self.dashboard_recent_preview.set_empty(
                True,
                "还没有会话记录",
                "连接一个端点后，最近会话会出现在这里。",
                action_text="新建会话",
                action=lambda: self._select_module_by_key("serial_studio"),
            )

        # risk preview: real warnings/errors only, never invented incidents.
        risk_rows = [
            {
                "time": row.timestamp.strftime("%H:%M:%S"),
                "category": row.category,
                "detail": row.message,
            }
            for row in rows
            if row.level in (LogLevel.ERROR, LogLevel.WARNING)
        ][-6:]
        if risk_rows:
            self.dashboard_risk_preview.set_rows(risk_rows)
        else:
            self.dashboard_risk_preview.set_empty(
                True,
                "暂无待处理风险",
                "出现异常帧、解析失败或链路告警后会进入这里。",
            )

        # module health grouped by catalog area, status from module.status
        while self._health_grid.count():
            item = self._health_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        area_groups: dict[str, list] = {}
        for module in self.modules:
            if module.key == "dashboard":
                continue
            area = display_module_area(module.area)
            area_groups.setdefault(area, []).append(module)
        row = 0
        for area, mods in area_groups.items():
            area_label = QLabel(area)
            area_label.setObjectName("ContextKey")
            self._health_grid.addWidget(area_label, row, 0)
            names = "　".join(f"{m.name}" for m in mods)
            values = QLabel(f"{len(mods)} 项 · {display_module_status(mods[0].status)}")
            values.setObjectName("ContextValue")
            self._health_grid.addWidget(values, row, 1)
            self._health_grid.setColumnStretch(1, 1)
            row += 1

        while self._health_preview_grid.count():
            item = self._health_preview_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        for index, (area, mods) in enumerate(list(area_groups.items())[:7]):
            label = QLabel(f"●  {area}")
            label.setObjectName("ContextKey")
            count = QLabel(f"{len(mods)} 项")
            count.setObjectName("ContextValue")
            count.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._health_preview_grid.addWidget(label, index, 0)
            self._health_preview_grid.addWidget(count, index, 1)
            self._health_preview_grid.setColumnStretch(1, 1)
        self._health_preview_grid.setRowStretch(len(area_groups), 1)

        self.dashboard_runtime.setText(
            f"本地优先 · 无账号 · 无云同步\n会话 {len(sessions)} · 帧 {len(rows):,} · 异常 {errors}"
        )

    def _apply_demo_dashboard(self, fixture) -> None:
        """Render the same demo session as the HTML prototype, never as real data."""
        metrics = fixture.metrics
        self.dashboard_page.header.subtitle_label.setText(
            "演示数据 · 一屏判断：链路是否健康、最近会话发生了什么、下一步该点哪里。"
        )
        self._dashboard_metrics["sessions"].setText(f"{metrics.active_sessions:,}")
        self._dashboard_metrics["frames"].setText(f"{metrics.today_frames:,}")
        self._dashboard_metrics["errors"].setText(f"{metrics.anomalies:,}")
        self._dashboard_metrics["integrity"].setText(f"{metrics.evidence_percent}%")
        self._metric_cell_errors.setProperty("state", "fault" if metrics.anomalies else "normal")
        for key in ("sessions", "frames", "errors", "integrity"):
            cell = getattr(self, f"_metric_cell_{key}")
            style = cell.style()
            if style is not None:
                style.unpolish(cell)
                style.polish(cell)

        buckets = list(fixture.chart_buckets)
        total = sum(buckets)
        self.dashboard_chart.set_buckets(buckets, total=total)
        if hasattr(self.dashboard_chart_card, "meta_label"):
            self.dashboard_chart_card.meta_label.setText(
                f"按分钟聚合 · 峰值 {max(buckets):,} · 合计 {total:,}"
            )
        self.dashboard_mini_bars.set_values(list(fixture.waveform))

        session_rows = [
            {
                "target": row.target,
                "state": row.state,
                "time": row.time,
                "frames": row.frames,
            }
            for row in fixture.sessions
        ]
        self.dashboard_sessions.set_rows(session_rows)
        self.dashboard_recent_preview.set_rows(session_rows[:4])

        self.dashboard_risk_preview.set_rows(
            [
                {
                    "time": risk.time,
                    "category": f"{risk.level} · {risk.category}",
                    "detail": f"{risk.detail}（{risk.source}）",
                }
                for risk in fixture.risks
            ]
        )

        while self._health_preview_grid.count():
            item = self._health_preview_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        for index, group in enumerate(fixture.module_health):
            label = QLabel(f"●  {group.area}")
            label.setObjectName("ContextKey")
            count = QLabel(f"{group.count} 项")
            count.setObjectName("ContextValue")
            count.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._health_preview_grid.addWidget(label, index, 0)
            self._health_preview_grid.addWidget(count, index, 1)
            self._health_preview_grid.setColumnStretch(1, 1)
        self._health_preview_grid.setRowStretch(len(fixture.module_health), 1)

        while self._health_grid.count():
            item = self._health_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        for index, group in enumerate(fixture.module_health):
            label = QLabel(group.area)
            label.setObjectName("ContextKey")
            count = QLabel(f"{group.count} 项 · 已落地")
            count.setObjectName("ContextValue")
            self._health_grid.addWidget(label, index, 0)
            self._health_grid.addWidget(count, index, 1)
            self._health_grid.setColumnStretch(1, 1)

        self.dashboard_link_value.setText(fixture.runtime.link)
        self.dashboard_rtt_value.setText(fixture.runtime.rtt)
        self.dashboard_rx_tx_value.setText(fixture.runtime.rx_tx)
        self.dashboard_last_error.setText(fixture.runtime.last_error)
        self.dashboard_workspace_name.setText(fixture.workspace_name)
        self.dashboard_workspace_path.set_full_text(fixture.workspace_path)
        self.workspace_label.setText(fixture.workspace_path)
        self.workspace_label.setToolTip(fixture.workspace_path)
        self.dashboard_runtime.setText(
            f"本地优先 · 无账号 · 无云同步\n"
            f"会话 {metrics.active_sessions} · 帧 {metrics.today_frames:,} · 异常 {metrics.anomalies}"
        )
        self.dashboard_evidence.setText(
            f"演示夹具 · {fixture.evidence.retention} · 已用 {fixture.evidence.used_mb} MB · "
            f"条数 {fixture.evidence.records:,} · 采样 {fixture.evidence.sampling}；"
            "导出不改写原始 HEX。"
        )

    def _on_dashboard_session_selected(self, _row: dict) -> None:
        # jump to the packet inspector evidence for the chosen session
        self._select_module_by_key("packet_inspector")

    def _build_module_panels(self) -> None:
        self.dashboard_panel = self._build_dashboard_panel()
        self._register_panel_page(
            "dashboard",
            self.dashboard_panel,
            context_widget=self.dashboard_panel.context_widget,
        )

        self.serial_panel = SerialStudioPanel(self.serial_service)
        self.serial_panel.enable_page_chrome()
        self._register_panel_page(
            "serial_studio",
            self.serial_panel,
            context_widget=self._build_serial_context_surface(),
        )

        self.mqtt_client_panel = MqttClientPanel(self.mqtt_client_service)
        self._register_panel_page(
            "mqtt_client",
            self._wrap_panel(self.mqtt_client_panel),
            context_widget=self.mqtt_client_panel.context_widget,
        )

        self.mqtt_server_panel = MqttServerPanel(self.mqtt_server_service)
        self._register_panel_page(
            "mqtt_server",
            self._wrap_panel(self.mqtt_server_panel),
            context_widget=self.mqtt_server_panel.context_widget,
        )

        self.tcp_client_panel = TcpClientPanel(self.tcp_client_service)
        self._register_panel_page(
            "tcp_client",
            self._wrap_panel(self.tcp_client_panel),
            context_widget=self.tcp_client_panel.context_widget,
        )

        self.tcp_server_panel = TcpServerPanel(self.tcp_server_service)
        self._register_panel_page(
            "tcp_server",
            self._wrap_panel(self.tcp_server_panel),
            context_widget=self.tcp_server_panel.context_widget,
        )

        self.udp_panel = UdpPanel(self.udp_service)
        self._register_panel_page(
            "udp_lab",
            self._wrap_panel(self.udp_panel),
            context_widget=self.udp_panel.context_widget,
        )

        self.register_monitor_panel = RegisterMonitorPanel(self.register_monitor_service)
        self._register_panel_page(
            "register_monitor",
            self._wrap_panel(self.register_monitor_panel),
            context_widget=self.register_monitor_panel.context_widget,
        )

        self.modbus_rtu_panel = ModbusRtuLabPanel(
            self.serial_service,
            self.register_monitor_service,
            self.inspector,
            replay_service=self.packet_replay_service,
            workspace=self.workspace,
        )
        self._register_panel_page(
            "modbus_rtu_lab",
            self._wrap_panel(self.modbus_rtu_panel),
            context_widget=self.modbus_rtu_panel.context_widget,
        )

        self.modbus_tcp_panel = ModbusTcpLabPanel(
            self.tcp_client_service,
            self.register_monitor_service,
            self.inspector,
            replay_service=self.packet_replay_service,
            workspace=self.workspace,
        )
        self._register_panel_page(
            "modbus_tcp_lab",
            self._wrap_panel(self.modbus_tcp_panel),
            context_widget=self.modbus_tcp_panel.context_widget,
        )

        self.automation_rules_panel = AutomationRulesPanel(
            self.rule_engine_service,
            auto_response_service=self.auto_response_runtime_service,
            timed_task_service=self.timed_task_service,
            channel_bridge_service=self.channel_bridge_runtime_service,
        )
        self._register_panel_page(
            "automation_rules",
            self._wrap_panel(self.automation_rules_panel),
            context_widget=self.automation_rules_panel.context_widget,
        )

        self.data_tools_panel = DataToolsPanel(self.data_tools_service)
        self._register_panel_page(
            "data_tools",
            self._wrap_panel(self.data_tools_panel),
            context_widget=self.data_tools_panel.context_widget,
        )

        # packet_inspector: first-class page (no longer falls back to dashboard)
        self.packet_inspector_panel = PacketInspectorPanel(
            self.inspector,
            replay_service=self.packet_replay_service,
            workspace=self.workspace,
        )
        self._register_panel_page(
            "packet_inspector",
            self._wrap_panel(self.packet_inspector_panel),
            context_widget=self.packet_inspector_panel.context_widget,
        )

        self.event_waveform_panel = EventWaveformPanel(
            self.inspector,
            self.register_monitor_service,
        )
        self._register_panel_page(
            "event_waveform",
            self._wrap_panel(self.event_waveform_panel),
            context_widget=self.event_waveform_panel.context_widget,
        )

        self.network_tools_panel = NetworkToolsPanel(self.network_tools_service)
        self._register_panel_page(
            "network_tools",
            self._wrap_panel(self.network_tools_panel),
            context_widget=self.network_tools_panel.context_widget,
        )

        self.script_console_panel = ScriptConsolePanel(self.script_console_service) if self.script_console_service else None
        if self.script_console_panel is not None:
            self._register_panel_page(
                "script_console",
                self._wrap_panel(self.script_console_panel),
                context_widget=self.script_console_panel.context_widget,
            )

    def _register_panel_page(
        self,
        module_name: str,
        widget: QWidget,
        *,
        context_widget: QWidget | None = None,
    ) -> None:
        self.panel_stack.addWidget(widget)
        self._panel_pages[module_name] = widget
        self._apply_set_a_header(module_name, widget)
        if context_widget is not None:
            wrapped = self._wrap_context(context_widget)
            self._module_context_pages[module_name] = wrapped
            self.module_context_stack.addWidget(wrapped)

    def _apply_set_a_header(self, module_name: str, widget: QWidget) -> None:
        """Use the Set A page metadata as the canonical page copy."""
        spec = self._set_a_pages.get(module_name)
        if not spec:
            return
        header = None
        if isinstance(widget, WorkbenchPage):
            header = widget.header
        else:
            page = widget.findChild(WorkbenchPage)
            if page is not None:
                header = page.header
            else:
                header = widget.findChild(PageHeader)
        if header is None or not hasattr(header, "set_page"):
            return
        header.set_page(
            eyebrow=str(spec.get("eyebrow", "")),
            title=str(spec.get("title", "")),
            subtitle=str(spec.get("sub", "")),
        )

    def _wrap_context(self, context_widget: QWidget) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setObjectName("ContextScrollArea")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(context_widget)
        return scroll

    def _build_serial_context_surface(self) -> QWidget:
        """Serial rail: 运行状态 / 最近事件 / 选中帧, all persistent cards."""
        panel = self.serial_panel.context_widget
        surface = QWidget()
        surface.setObjectName("SerialRail")
        layout = QVBoxLayout(surface)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        run_card = SerialRailCard("运行状态", chip_text="LIVE", chip_state="normal")
        run_card.setFixedHeight(150)
        run_card.body.addWidget(panel.run_summary)
        run_card.body.addStretch(1)

        events_card = SerialRailCard("最近事件", chip_text="保留 24h", chip_state="normal")
        events_card.setFixedHeight(150)
        events_card.body.addWidget(panel.rail_events_label)
        events_card.body.addStretch(1)

        frame_card = panel.frame_detail
        frame_card.setFixedHeight(220)

        layout.addSpacing(55)
        layout.addWidget(run_card)
        layout.addWidget(events_card)
        layout.addWidget(frame_card)
        layout.addStretch(1)
        self.serial_rail_run_card = run_card
        self.serial_rail_events_card = events_card
        self.serial_rail_frame_card = frame_card
        return surface

    def _wrap_panel(self, panel: QWidget) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setObjectName("PanelScrollArea")
        scroll.setWidget(panel)
        return scroll

    def _build_stats_panel(self) -> QWidget:
        stats_panel = QWidget()
        stats_layout = QGridLayout(stats_panel)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setHorizontalSpacing(8)
        stats_layout.setVerticalSpacing(6)

        area_counts = Counter(display_module_area(module.area) for module in self.modules if module.key != "dashboard")
        badges = [
            f"连接链路 {area_counts.get('传输链路', 0)}",
            f"协议与分析 {area_counts.get('协议调试', 0) + area_counts.get('共享能力', 0)}",
            f"自动化与诊断 {area_counts.get('自动化', 0) + area_counts.get('运维诊断', 0)}",
        ]

        for index, text in enumerate(badges):
            badge = QLabel(text)
            badge.setObjectName("HeroBadge")
            badge.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            stats_layout.addWidget(badge, 0, index)
            stats_layout.setColumnStretch(index, 1)
        return stats_panel

    def _populate_modules(self) -> None:
        for module in self.modules:
            item = QListWidgetItem(module.name)
            item.setData(Qt.ItemDataRole.UserRole, module.key)
            item.setToolTip(module.summary)
            self.module_list.addItem(item)

    def _on_module_changed(self, index: int) -> None:
        if index < 0 or index >= len(self.modules):
            return
        self._render_module(self.modules[index])

    def _render_module(self, module: FeatureModule) -> None:
        module_title = module.name
        custom_context = self._module_context_pages.get(module.key)
        self.name_label.setText("运行状态" if custom_context is not None else module_title)
        self.meta_label.setText(f"{display_module_area(module.area)} · {display_module_status(module.status)}")
        self.summary_text.setPlainText(module.summary)
        self.acceptance_text.setPlainText("\n".join(f"• {item}" for item in module.acceptance))
        self.panel_stack.setCurrentWidget(self._panel_pages.get(module.key, self.dashboard_panel))
        self.module_context_stack.setCurrentWidget(custom_context or self.module_context_tabs)
        self._sync_page_chrome(module.key)
        self.title_bar.set_context_text(None if module.key == "dashboard" else module_title)
        if module.key == "dashboard":
            self.hero_title_label.setText("连接、调试与分析")
            self.hero_subtitle_label.setText("在同一桌面工作区内完成连接配置、协议验证、数据记录与自动化处理。")
        else:
            self.hero_title_label.setText(module_title)
            self.hero_subtitle_label.setText(module.summary)
        self.hero_state.setText("LOCAL" if module.key == "dashboard" else display_module_status(module.status))
        # P7 pages carry their own PageHeader; hide the global hero to avoid a
        # double title. Unmigrated pages keep the hero (behaviour unchanged).
        if hasattr(self, "hero"):
            self.hero.setVisible(module.key not in P7_HEADER_PAGES)
        self._current_module_key = module.key
        if module.key not in self._fixture_applied_pages and self._apply_ui_fixture_from_env():
            self._fixture_applied_pages.add(module.key)
        self._apply_compact_rail(module.key == "serial_studio" or module.key in P7_HEADER_PAGES)

    def _sync_page_chrome(self, module_key: str) -> None:
        """Mount the serial top zone above the splitter only on serial_studio.

        The reference draws 页头 / 页签 / 链路条 across the full 1240px main
        column with the right rail starting *below* the link bar, and the
        evidence strip across the same 1240px at the bottom. Keeping the chrome
        inside the splitter's left pane caps it at 908px, so the host owns both
        full-width rows and the panel hands them over. Every other page keeps
        its chrome inside its panel (behaviour unchanged).
        """
        panel = getattr(self, "serial_panel", None)
        if panel is None or not hasattr(panel, "mount_page_chrome"):
            return
        hosted = module_key == "serial_studio"
        if hosted:
            if panel.page_chrome.parentWidget() is not self.page_chrome_host:
                panel.mount_page_chrome(self.page_chrome_host.layout())
            if panel.evidence_strip.parentWidget() is not self.page_evidence_host:
                panel.mount_evidence_strip(self.page_evidence_host.layout())
            self.page_chrome_host.setVisible(True)
            self.page_evidence_host.setVisible(True)
            # The reference shell has no status bar: the 32px evidence dock is
            # the last row of the 900px canvas. Hide it on serial so the
            # evidence strip lands at y=842 and the dock at y=868.
            self.statusBar().setVisible(False)
            # Reference rail starts at the link bar's bottom edge, with no
            # module title band above it.
            self._section_header_widget.setVisible(False)
        else:
            self.page_chrome_host.setVisible(False)
            self.page_evidence_host.setVisible(False)
            self._section_header_widget.setVisible(True)
            if panel.page_chrome.parentWidget() is self.page_chrome_host:
                panel.unmount_page_chrome()
            if panel.evidence_strip.parentWidget() is self.page_evidence_host:
                panel.unmount_evidence_strip()
            self.statusBar().setVisible(True)

    def _apply_compact_rail(self, active: bool) -> None:
        if not hasattr(self, "packet_console") or not hasattr(self, "module_context_surface"):
            return
        compact = self.width() < 1366
        if active:
            width = self.width()
            if width >= 1920:
                rail = 360
            elif width >= 1440:
                rail = 300
            elif width >= 1280:
                rail = 278
            else:
                rail = 238
            self.module_context_surface.setMinimumWidth(rail)
            self.module_context_surface.setMaximumWidth(rail)
            if getattr(self, "_current_module_key", None) == "dashboard":
                show_extra = self.width() >= 1280
                for name in (
                    "dashboard_runtime_card",
                    "dashboard_state_card",
                    "dashboard_evidence_card",
                ):
                    card = getattr(self, name, None)
                    if card is not None:
                        card.setVisible(show_extra)
        else:
            self.module_context_surface.setMinimumWidth(340)
            self.module_context_surface.setMaximumWidth(430)

        compact_dock = active and getattr(self, "_current_module_key", None) in (
            P7_HEADER_PAGES | {"serial_studio"}
        )
        if compact_dock:
            if getattr(self, "_current_module_key", None) == "serial_studio" and hasattr(self, "serial_panel"):
                self.serial_panel.set_console_height(198 if compact else 224)
            self.packet_console.setVisible(False)
            self.packet_console_dock.setMinimumHeight(PACKET_DOCK_COMPACT_HEIGHT)
            self.packet_console_dock.setMaximumHeight(PACKET_DOCK_COMPACT_HEIGHT)
            self.resizeDocks(
                [self.packet_console_dock], [PACKET_DOCK_COMPACT_HEIGHT], Qt.Orientation.Vertical
            )
            self.packet_console_dock.setWindowTitle(self._compact_dock_title())
        else:
            self.packet_console.setVisible(True)
            self.packet_console_dock.setMinimumHeight(132)
            self.packet_console_dock.setMaximumHeight(16777215)
            self.packet_console_dock.setWindowTitle("报文分析台")

    def _compact_dock_title(self) -> str:
        count = 0
        if getattr(self, "_current_module_key", None) == "serial_studio" and hasattr(self, "serial_panel"):
            count = self.serial_panel.receive_view.record_count()
        return f"报文分析台 · {count} 条 · 分析摘要"

    # Backwards-compatible alias (serial page used _apply_serial_rail).
    def _apply_serial_rail(self, active: bool) -> None:
        self._apply_compact_rail(active)

    def _build_packet_console_dock(self) -> None:
        self.packet_console = PacketConsoleWidget(
            self.inspector,
            replay_service=self.packet_replay_service,
            workspace=self.workspace,
        )
        self.packet_console_dock = QDockWidget("报文分析台", self)
        self.packet_console_dock.setObjectName("PacketInspectorDock")
        self.packet_console_dock.setAllowedAreas(
            Qt.DockWidgetArea.BottomDockWidgetArea
            | Qt.DockWidgetArea.RightDockWidgetArea
            | Qt.DockWidgetArea.LeftDockWidgetArea
        )
        self.packet_console_dock.setFeatures(
            QDockWidget.DockWidgetFeature.DockWidgetMovable
            | QDockWidget.DockWidgetFeature.DockWidgetFloatable
        )
        self.packet_console_dock.setMinimumHeight(132)
        self.packet_console_dock.setWidget(self.packet_console)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.packet_console_dock)

    def _build_help_drawer(self) -> None:
        self.help_drawer = HelpDrawer(self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.help_drawer)
        self.help_drawer.hide()

    def toggle_help_drawer(self) -> None:
        self.help_drawer.setVisible(not self.help_drawer.isVisible())

    def show_command_palette(self) -> None:
        self.command_palette.open_near_parent()

    def _palette_commands(self) -> list[PaletteCommand]:
        commands = [
            PaletteCommand(
                "切换亮/暗主题",
                "当前主题：" + self._current_theme_label(),
                "theme 主题 dark light 亮 暗",
                self._toggle_theme,
            ),
            PaletteCommand(
                "打开帮助",
                "状态、长数据、快捷键与安全边界",
                "help 帮助 快捷键 ?",
                self.toggle_help_drawer,
            ),
            PaletteCommand(
                "切换减少动效",
                "减少动效：关闭动画，保留状态色",
                "motion 动效 reduced 减少",
                self._toggle_reduced_motion,
            ),
            PaletteCommand(
                "生成临时交接包",
                "本机、脱敏、24h 失效；凭据不进入包",
                "handoff 交接 export 导出",
                self._open_temp_handoff,
            ),
        ]
        for module in self.modules:
            commands.append(
                PaletteCommand(
                    f"转到：{module.name}",
                    f"{display_module_area(module.area)} · {display_module_status(module.status)}",
                    f"module 模块 {module.key} {module.name}",
                    lambda key=module.key: self._select_module_by_key(key),
                )
            )
        return commands

    def _current_theme_label(self) -> str:
        app = QApplication.instance()
        manager = getattr(app, "_protolink_theme_manager", None) if app is not None else None
        return "亮色" if getattr(manager, "theme", "dark") == "light" else "暗色"

    def _toggle_theme(self) -> None:
        self.set_theme("light" if self._current_theme_label() == "暗色" else "dark")

    def _toggle_reduced_motion(self) -> None:
        from protolink.ui.motion import is_reduced_motion

        self.set_reduced_motion(not is_reduced_motion())

    def _select_module_by_key(self, key: str) -> None:
        for index, module in enumerate(self.modules):
            if module.key == key:
                self.module_list.setCurrentRow(index)
                return

    def _open_temp_handoff(self) -> None:
        dialog = TempHandoffDialog(
            self.workspace,
            self.inspector,
            module_names=tuple(module.name for module in self.modules if module.key != "dashboard"),
            parent=self,
        )
        dialog.exec()

    def keyPressEvent(self, event) -> None:  # type: ignore[override]
        if event.key() == Qt.Key.Key_Escape:
            closed = False
            if hasattr(self, "help_drawer") and self.help_drawer.isVisible():
                self.help_drawer.hide()
                closed = True
            if hasattr(self, "toast") and self.toast.isVisible():
                self.toast.dismiss()
                closed = True
            if closed:
                event.accept()
                return
        super().keyPressEvent(event)

    def _build_status_bar(self) -> None:
        status = QStatusBar()
        status.setObjectName("StatusBar")
        status.setSizeGripEnabled(False)
        status.setFixedHeight(24)

        self.status_path = QLabel(f"workspace / {self._format_workspace_name(self.workspace.root)}")
        self.status_path.setObjectName("StatusPath")
        self.status_state = QLabel("就绪 · 本地优先 · 原始字节保留")
        self.status_state.setObjectName("StatusState")
        self.status_right = QLabel("MEM — · 会话 0 · v0.2.5")
        self.status_right.setObjectName("StatusRight")

        status.addWidget(self.status_path)
        status.addWidget(self.status_state, 1)
        status.addPermanentWidget(self.status_right)
        self.setStatusBar(status)

    def _apply_initial_workspace_layout(self) -> None:
        if self._initial_layout_applied:
            return

        self._initial_layout_applied = True
        compact_nav = self.height() < 800
        if hasattr(self, "workspace_card"):
            self.workspace_card.setVisible(not compact_nav)
        if hasattr(self, "nav_subtitle"):
            self.nav_subtitle.setVisible(not compact_nav)
        splitter_width = max(self.content_splitter.width(), 960)
        detail_width = min(CONTENT_SPLITTER_DETAIL_WIDTH, max(340, splitter_width // 3))
        self.content_splitter.setSizes([splitter_width - detail_width, detail_width])
        target_dock_height = PACKET_DOCK_TARGET_HEIGHT if self.width() >= 1366 else PACKET_DOCK_TARGET_HEIGHT + 8
        self.resizeDocks(
            [self.packet_console_dock],
            [max(132, min(target_dock_height, int(self.height() * 0.28)))],
            Qt.Orientation.Vertical,
        )
        if self.width() < 1180 and self._module_context_visible:
            self._set_module_context_visible(False, manual=False)
        if getattr(self, "_current_module_key", None) in (P7_HEADER_PAGES | {"serial_studio"}):
            self._apply_compact_rail(True)

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        if not self._initial_layout_applied:
            QTimer.singleShot(0, self._apply_initial_workspace_layout)

    def toggle_maximized(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
        self.title_bar.sync_window_state(self.isMaximized())

    def changeEvent(self, event) -> None:  # noqa: N802
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange:
            self.title_bar.sync_window_state(self.isMaximized())

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        if hasattr(self, "_sidebar") and self._sidebar.width() != self._sidebar_width():
            self._sidebar.setFixedWidth(self._sidebar_width())
        if not self._initial_layout_applied:
            return
        compact_nav = self.height() < 800
        if hasattr(self, "workspace_card"):
            self.workspace_card.setVisible(not compact_nav)
        if hasattr(self, "nav_subtitle"):
            self.nav_subtitle.setVisible(not compact_nav)
        if self.width() >= 1180 and self._module_context_auto_collapsed and not self._module_context_visible:
            self._set_module_context_visible(True, manual=False)
        if getattr(self, "_current_module_key", None) in (P7_HEADER_PAGES | {"serial_studio"}):
            self._apply_compact_rail(True)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            edges = self._resize_edges_for_pos(event.position().toPoint())
            handle = self.windowHandle()
            if handle is not None and edges != Qt.Edge(0) and not self.isMaximized() and handle.startSystemResize(edges):
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if not self.isMaximized():
            edges = self._resize_edges_for_pos(event.position().toPoint())
            self.setCursor(self._cursor_for_edges(edges))
        else:
            self.unsetCursor()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self.unsetCursor()
        super().leaveEvent(event)

    def _resize_edges_for_pos(self, position: QPoint):
        if self.isMaximized():
            return Qt.Edge(0)

        x = position.x()
        y = position.y()
        width = self.width()
        height = self.height()
        edges = Qt.Edge(0)

        if x <= WINDOW_RESIZE_MARGIN:
            edges |= Qt.Edge.LeftEdge
        elif x >= width - WINDOW_RESIZE_MARGIN:
            edges |= Qt.Edge.RightEdge

        if y <= WINDOW_RESIZE_MARGIN:
            edges |= Qt.Edge.TopEdge
        elif y >= height - WINDOW_RESIZE_MARGIN:
            edges |= Qt.Edge.BottomEdge

        return edges

    def _cursor_for_edges(self, edges):
        if edges == Qt.Edge(0):
            return Qt.CursorShape.ArrowCursor
        if edges in (Qt.Edge.LeftEdge, Qt.Edge.RightEdge):
            return Qt.CursorShape.SizeHorCursor
        if edges in (Qt.Edge.TopEdge, Qt.Edge.BottomEdge):
            return Qt.CursorShape.SizeVerCursor
        if edges in (
            Qt.Edge.LeftEdge | Qt.Edge.TopEdge,
            Qt.Edge.RightEdge | Qt.Edge.BottomEdge,
        ):
            return Qt.CursorShape.SizeFDiagCursor
        return Qt.CursorShape.SizeBDiagCursor

    def toggle_module_context(self) -> None:
        self._set_module_context_visible(not self._module_context_visible, manual=True)

    def _set_module_context_visible(self, visible: bool, *, manual: bool) -> None:
        if visible == self._module_context_visible:
            return

        if not visible:
            self._last_context_splitter_sizes = self.content_splitter.sizes()
            self.module_context_surface.hide()
            self.content_splitter.setSizes([max(1, self.content_splitter.width()), 0])
            self.context_toggle_button.setText("显示")
            self._module_context_visible = False
            self._module_context_auto_collapsed = not manual
            return

        self.module_context_surface.show()
        restore_sizes = self._last_context_splitter_sizes
        if restore_sizes is None or len(restore_sizes) != 2:
            splitter_width = max(self.content_splitter.width(), 960)
            detail_width = min(CONTENT_SPLITTER_DETAIL_WIDTH, max(340, splitter_width // 3))
            restore_sizes = [splitter_width - detail_width, detail_width]
        self.content_splitter.setSizes(restore_sizes)
        self.context_toggle_button.setText("隐藏")
        self._module_context_visible = True
        self._module_context_auto_collapsed = False

    def _sidebar_width(self) -> int:
        """Set A CSS widths: 200@1440, 182@1280, 220@1920, 176@1180."""
        width = self.width()
        if width >= 1920:
            return 220
        if width >= 1440:
            return 200
        if width >= 1280:
            return 182
        return 176

    def _format_workspace_name(self, path) -> str:
        return path.name or str(path)

    def _workspace_paths_tooltip(self) -> str:
        return "\n".join(
            (
                f"工作区：{self.workspace.root}",
                f"日志：{self.workspace.logs}",
                f"抓包：{self.workspace.captures}",
                f"导出：{self.workspace.exports}",
            )
        )

    def _format_sidebar_path(self, path, *, keep_segments: int) -> str:
        parts = list(path.parts)
        if len(parts) <= keep_segments:
            return str(path)
        tail = "\\".join(parts[-keep_segments:])
        return f"...\\{tail}"
