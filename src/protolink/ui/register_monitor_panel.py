from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from protolink.application.register_monitor_service import RegisterMonitorService, RegisterMonitorSnapshot
from protolink.core.register_monitor import RegisterByteOrder, RegisterDataType
from protolink.ui.text import READY_TEXT, register_byte_order_text, register_data_type_text
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EvidenceStrip,
    FormDrawer,
    LinkBar,
    PageTabs,
    RecordTable,
    WorkbenchPage,
)


class _RegisterContext(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("RegisterMonitorContext")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        card = QFrame()
        card.setObjectName("Panel")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(12, 10, 12, 10)
        cl.setSpacing(3)
        title = QLabel("点位概览")
        title.setObjectName("SectionTitle")
        self.point_count = QLabel("点位 0")
        self.point_count.setObjectName("ContextValue")
        self.selected_label = QLabel("选中 —")
        self.selected_label.setObjectName("ContextKey")
        self.source_label = QLabel("来源 —")
        self.source_label.setObjectName("ContextKey")
        cl.addWidget(title)
        cl.addWidget(self.point_count)
        cl.addWidget(self.selected_label)
        cl.addWidget(self.source_label)
        layout.addWidget(card)

        self.detail = DetailPane()
        self.detail.title_label.setText("点位详情")
        layout.addWidget(self.detail)
        layout.addStretch(1)


class RegisterMonitorPanel(QWidget):
    """C · 协议调试母版 for the register monitor: virtual register table first,
    request assembly demoted to a toolbar + drawer, right rail byte-order detail."""

    def __init__(self, service: RegisterMonitorService) -> None:
        super().__init__()
        self.service = service
        self._syncing_controls = False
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
            eyebrow="协议调试 · 寄存器监视",
            title="寄存器监视",
            subtitle="以寄存器表为主；点位定义降级为工具条与抽屉，原始值与解码值可对照。",
        )
        help_button = self.page.header.add_action("?", tooltip="打开帮助", callback=self._open_help)
        help_button.setObjectName("HelpButton")
        self.page.header.add_action("点位定义", tooltip="展开点位定义", callback=self._toggle_form)

        self.link_bar = LinkBar()
        self.page.add_main(self.link_bar, 0)

        self.tabs = PageTabs(("点位表", "字节序", "导入导出"))
        self.page.add_main(self.tabs, 1)

        # toolbar: current point + decode input
        bar = QWidget()
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(0, 0, 0, 0)
        bar_layout.setSpacing(6)
        self.point_combo = QComboBox()
        self.point_combo.addItem("选择点位", None)
        self.point_combo.currentIndexChanged.connect(self._on_point_selected)
        self.register_words_input = QLineEdit()
        self.register_words_input.setPlaceholderText("寄存器字（例如 0x0000 0x3FC0）")
        self.register_words_input.textChanged.connect(self.service.set_register_words_text)
        self.decode_button = QPushButton("解码")
        self.decode_button.clicked.connect(self.service.decode_current_words)
        self.delete_button = QPushButton("删除点位")
        self.delete_button.clicked.connect(self._on_delete_point)
        bar_layout.addWidget(QLabel("点位"))
        bar_layout.addWidget(self.point_combo, 1)
        bar_layout.addWidget(self.register_words_input, 1)
        bar_layout.addWidget(self.decode_button)
        bar_layout.addWidget(self.delete_button)
        self.tabs.add_tab("点位表", bar, stretch=0)

        # point definition drawer
        self.form = FormDrawer()
        self.form.set_title("点位定义", "名称 / 地址 / 类型 / 字节序 / 缩放 / 偏移 / 单位")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("点位名称")
        self.address_input = QSpinBox()
        self.address_input.setRange(0, 65535)
        self.data_type_combo = QComboBox()
        for data_type in RegisterDataType:
            self.data_type_combo.addItem(register_data_type_text(data_type), data_type)
        self.byte_order_combo = QComboBox()
        for byte_order in RegisterByteOrder:
            self.byte_order_combo.addItem(register_byte_order_text(byte_order), byte_order)
        self.scale_input = QLineEdit("1.0")
        self.offset_input = QLineEdit("0.0")
        self.unit_input = QLineEdit()
        self.unit_input.setPlaceholderText("单位")
        self.upsert_button = QPushButton("保存点位")
        self.upsert_button.clicked.connect(self._on_upsert_point)
        self.form.add_field("name", "名称", self.name_input)
        self.form.add_field("addr", "地址", self.address_input)
        self.form.add_field("type", "类型", self.data_type_combo)
        self.form.add_field("order", "字节序", self.byte_order_combo)
        self.form.add_field("scale", "缩放", self.scale_input)
        self.form.add_field("offset", "偏移", self.offset_input)
        self.form.add_field("unit", "单位", self.unit_input)
        self.form.add_field("save", "操作", self.upsert_button)
        self.form.save_requested.connect(self._on_upsert_point)
        self.form.cancel_requested.connect(lambda: self.form.setVisible(False))
        self.form.setVisible(False)
        self.tabs.add_tab("字节序", self.form, stretch=0)

        # register table
        table_title = QLabel("寄存器表")
        table_title.setObjectName("SectionTitle")
        self.tabs.add_tab("点位表", table_title, stretch=0)
        self.records = RecordTable()
        self.records.set_columns(
            [
                {"key": "addr", "label": "地址", "width": 80},
                {"key": "name", "label": "名称", "width": 150},
                {"key": "raw", "label": "原始值", "width": 130},
                {"key": "decoded", "label": "解码值", "width": 130},
                {"key": "unit", "label": "单位", "width": 60},
                {"key": "status", "label": "状态", "width": 60},
            ]
        )
        self.records.record_selected.connect(self._on_record_selected)
        self.tabs.add_tab("点位表", self.records, stretch=1)

        # decode result (compat label)
        self.decoded_value_label = QLabel("解码：-")
        self.decoded_value_label.setObjectName("MetaLabel")
        self.tabs.add_tab("点位表", self.decoded_value_label, stretch=0)

        # real point-definition exchange (JSON), no fabricated defaults
        self.io_panel = QFrame()
        self.io_panel.setObjectName("Panel")
        io_layout = QVBoxLayout(self.io_panel)
        io_layout.setContentsMargins(12, 10, 12, 10)
        io_layout.setSpacing(6)
        io_title = QLabel("点位定义交换")
        io_title.setObjectName("SectionTitle")
        io_hint = QLabel(
            "导出当前点位定义为 JSON；导入时逐项走服务校验，非法项保留错误码与原文，不覆盖已有点位。"
        )
        io_hint.setObjectName("MetaLabel")
        io_hint.setWordWrap(True)
        io_actions = QHBoxLayout()
        io_actions.setContentsMargins(0, 0, 0, 0)
        io_actions.setSpacing(6)
        self.export_points_button = QPushButton("导出点位 JSON")
        self.export_points_button.clicked.connect(self._export_points_json)
        self.import_points_button = QPushButton("导入点位 JSON")
        self.import_points_button.clicked.connect(self._import_points_json)
        io_actions.addWidget(self.export_points_button)
        io_actions.addWidget(self.import_points_button)
        io_actions.addStretch(1)
        self.io_log = QLabel("尚未导出或导入。")
        self.io_log.setObjectName("MetaLabel")
        self.io_log.setWordWrap(True)
        io_layout.addWidget(io_title)
        io_layout.addWidget(io_hint)
        io_layout.addLayout(io_actions)
        io_layout.addWidget(self.io_log)
        io_layout.addStretch(1)
        self.tabs.add_tab("导入导出", self.io_panel, stretch=1)

        self.evidence = EvidenceStrip()
        self.page.set_evidence(self.evidence)

        self.status_label = QLabel()
        self.status_label.setObjectName("MetaLabel")
        self.status_label.setWordWrap(True)
        self.status_label.hide()
        self.error_label = QLabel()
        self.error_label.setObjectName("MetaLabel")
        self.error_label.setWordWrap(True)
        self.error_label.hide()

        self.context_widget = _RegisterContext()
        outer.addWidget(self.page)

    def _open_help(self) -> None:
        window = self.window()
        if hasattr(window, "toggle_help_drawer"):
            window.toggle_help_drawer()

    def _export_points_json(self) -> None:
        points = self.service.points
        if not points:
            self.io_log.setText("没有可导出的点位定义；先保存一个点位。")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "导出点位 JSON", str(Path.home() / "protolink-points.json"), "JSON (*.json)"
        )
        if not path:
            return
        payload = [
            {
                "name": point.name,
                "address": point.address,
                "data_type": point.data_type.value,
                "byte_order": point.byte_order.value,
                "scale": point.scale,
                "offset": point.offset,
                "unit": point.unit,
            }
            for point in points
        ]
        try:
            Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as error:
            self.io_log.setText(f"导出失败：{error}")
            return
        self.io_log.setText(f"已导出 {len(payload)} 个点位到 {path}")

    def _import_points_json(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "导入点位 JSON", str(Path.home()), "JSON (*.json)")
        if not path:
            return
        try:
            raw = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.io_log.setText(f"导入失败：{error}")
            return
        if not isinstance(raw, list):
            self.io_log.setText("导入失败：顶层必须是点位数组。")
            return
        existing = {point.name for point in self.service.points}
        imported = 0
        skipped: list[str] = []
        errors: list[str] = []
        for index, item in enumerate(raw):
            if not isinstance(item, dict):
                errors.append(f"第 {index + 1} 项不是对象")
                continue
            try:
                name = " ".join(str(item["name"]).strip().split())
                if not name:
                    raise ValueError("点位名称为空")
                if name in existing:
                    skipped.append(name)
                    continue
                data_type = RegisterDataType(str(item["data_type"]))
                byte_order = RegisterByteOrder(str(item.get("byte_order", "AB")))
                self.service.upsert_point(
                    name=name,
                    address=int(item["address"]),
                    data_type=data_type,
                    byte_order=byte_order,
                    scale=float(item.get("scale", 1.0)),
                    offset=float(item.get("offset", 0.0)),
                    unit=str(item.get("unit", "")),
                )
                existing.add(name)
                imported += 1
            except (KeyError, TypeError, ValueError) as error:
                errors.append(f"第 {index + 1} 项：{error}")
        detail = f"已导入 {imported} 个点位"
        if skipped:
            detail += f"；跳过同名 {len(skipped)} 个"
        if errors:
            detail += f"；失败 {len(errors)} 项：" + " | ".join(errors[:3])
            if len(errors) > 3:
                detail += f" 等 {len(errors)} 项"
        self.io_log.setText(detail)

    def _toggle_form(self) -> None:
        self.form.setVisible(not self.form.isVisible())
        if self.form.isVisible():
            self.tabs.set_current("字节序")

    def refresh(self, snapshot: RegisterMonitorSnapshot) -> None:
        self._syncing_controls = True
        try:
            self._rebuild_point_combo(snapshot)
            self._set_text(self.register_words_input, snapshot.register_words_text)
            self._set_text(self.name_input, snapshot.selected_point_name or "")
        finally:
            self._syncing_controls = False

        selected = snapshot.selected_point_name or "-"
        live_source = snapshot.last_live_source or "-"
        self.status_label.setText(f"点位：{len(snapshot.point_names)}    选中：{selected}    来源：{live_source}")
        self.decoded_value_label.setText(f"解码：{snapshot.decoded_value or '-'}")
        self.error_label.setText(snapshot.last_error or READY_TEXT)
        self.delete_button.setEnabled(bool(snapshot.selected_point_name))
        self._apply_state(snapshot)
        self._render_table(snapshot)

    def _apply_state(self, snapshot: RegisterMonitorSnapshot) -> None:
        live = bool(snapshot.last_live_source)
        self.link_bar.set_link(
            "normal" if live else "empty",
            snapshot.last_live_source or "未接收",
            endpoint=f"{len(snapshot.point_names)} 点位",
            params=snapshot.selected_point_name or "—",
            metrics=snapshot.decoded_value or "—",
        )
        if not snapshot.point_names:
            self.page.set_state(
                "empty",
                "还没有寄存器点位",
                "打开点位定义保存一个点位，或在 Modbus 调试台发送请求后自动采集。",
                primary_text="点位定义",
                primary=self._toggle_form,
                secondary_text="解码",
                secondary=self.service.decode_current_words,
            )
        elif snapshot.last_error:
            self.page.set_state(
                "fault",
                "解码或采集异常",
                f"{snapshot.last_error} · 原始寄存器值保留。",
                primary_text="重试解码",
                primary=self.service.decode_current_words,
                secondary_text="点位定义",
                secondary=self._toggle_form,
            )
        else:
            self.page.set_state("normal")
        self.context_widget.point_count.setText(f"点位 {len(snapshot.point_names)}")
        self.context_widget.selected_label.setText(f"选中 {snapshot.selected_point_name or '—'}")
        self.context_widget.source_label.setText(f"来源 {snapshot.last_live_source or '—'}")

    def _render_table(self, snapshot: RegisterMonitorSnapshot) -> None:
        rows = []
        for name in snapshot.point_names:
            decoded = snapshot.decoded_value if name == snapshot.selected_point_name else "—"
            rows.append(
                {
                    "addr": "—",
                    "name": name,
                    "raw": snapshot.register_words_text or "—",
                    "decoded": decoded,
                    "unit": "—",
                    "status": "OK",
                }
            )
        if rows:
            self.records.set_rows(rows)
        else:
            self.records.set_empty(
                True,
                "暂无寄存器点位",
                "在点位定义中保存一个点位，或发送一次请求后采集。",
                action_text="点位定义",
                action=self._toggle_form,
            )
        self.evidence.set_evidence(
            total=len(snapshot.point_names),
            rendered=len(rows),
            retention="原始值 / 解码值对照保留 24h / 500MB",
            note=snapshot.last_live_source or "",
        )

    def _on_record_selected(self, row: dict) -> None:
        self.context_widget.detail.set_detail(
            title="点位详情",
            badge=row.get("name", ""),
            raw=row.get("raw", ""),
            pairs={
                "地址": row.get("addr", ""),
                "解码值": row.get("decoded", ""),
                "字节序": self.byte_order_combo.currentText(),
                "单位": row.get("unit", ""),
            },
        )

    def _on_point_selected(self) -> None:
        if self._syncing_controls:
            return
        self.service.select_point(self.point_combo.currentData())

    def _on_upsert_point(self) -> None:
        data_type = self.data_type_combo.currentData()
        byte_order = self.byte_order_combo.currentData()
        if not isinstance(data_type, RegisterDataType):
            data_type = RegisterDataType(str(data_type))
        if not isinstance(byte_order, RegisterByteOrder):
            byte_order = RegisterByteOrder(str(byte_order))
        self.service.upsert_point(
            name=self.name_input.text(),
            address=self.address_input.value(),
            data_type=data_type,
            byte_order=byte_order,
            scale=self.scale_input.text(),
            offset=self.offset_input.text(),
            unit=self.unit_input.text(),
        )

    def _on_delete_point(self) -> None:
        self.service.remove_point(self.point_combo.currentData())

    def _rebuild_point_combo(self, snapshot: RegisterMonitorSnapshot) -> None:
        current_data = [self.point_combo.itemData(index) for index in range(self.point_combo.count())]
        desired_data = [None, *snapshot.point_names]
        if current_data != desired_data:
            self.point_combo.blockSignals(True)
            self.point_combo.clear()
            self.point_combo.addItem("选择点位", None)
            for point_name in snapshot.point_names:
                self.point_combo.addItem(point_name, point_name)
            self.point_combo.blockSignals(False)
        self._set_combo_to_data(self.point_combo, snapshot.selected_point_name)

    def _set_combo_to_data(self, combo: QComboBox, value: object | None) -> None:
        index = combo.findData(value)
        if index >= 0 and combo.currentIndex() != index:
            combo.blockSignals(True)
            combo.setCurrentIndex(index)
            combo.blockSignals(False)

    def _set_text(self, widget: QLineEdit, text: str) -> None:
        if widget.text() == text:
            return
        widget.blockSignals(True)
        widget.setText(text)
        widget.blockSignals(False)
