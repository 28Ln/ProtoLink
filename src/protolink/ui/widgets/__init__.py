"""Small, reusable UI primitives for the A shell."""

from protolink.ui.widgets.module_header import FoldPanel, MetricStrip, ModuleHeader
from protolink.ui.widgets.elided_label import ElidedLabel
from protolink.ui.widgets.p7_primitives import (
    DetailPane,
    EmptyState,
    EvidenceStrip,
    FormDrawer,
    LinkBar,
    PageHeader,
    RecordTable,
    WorkbenchPage,
)
from protolink.ui.widgets.serial_primitives import InlineNotice, SamplingChip, WindowCountChip
from protolink.ui.widgets.state_chip import StateChip
from protolink.ui.widgets.tx_console import TxConsole

__all__ = [
    "DetailPane",
    "ElidedLabel",
    "EmptyState",
    "EvidenceStrip",
    "FoldPanel",
    "FormDrawer",
    "InlineNotice",
    "LinkBar",
    "MetricStrip",
    "ModuleHeader",
    "PageHeader",
    "RecordTable",
    "SamplingChip",
    "StateChip",
    "TxConsole",
    "WindowCountChip",
    "WorkbenchPage",
]
