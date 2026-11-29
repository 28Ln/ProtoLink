from pathlib import Path

path = Path(r"C:\Users\Administrator\Desktop\ProtoLink\design\a-ultimate-v2\resources\theme_qt.py")
text = path.read_text(encoding="utf-8")

needle = "def build_stylesheet(theme: ThemeName | str = \"dark\") -> str:"
if needle not in text:
    raise SystemExit("build_stylesheet marker not found")
text = text.replace(needle, "def _build_base_stylesheet(theme: ThemeName | str = \"dark\") -> str:", 1)

appendix = r'''


# ---------------------------------------------------------------------------
# v2 · page component contract
# ---------------------------------------------------------------------------
# These selectors are additive: they assume the existing shell objectNames stay
# intact and pages expose the names in resources/objectname-map.md. The QSS is
# generated from the same palette as the shell. No gradients, no shadows.

_PAGE_QSS = r"""
/* ProtoLink A v2 · page component contract · theme=__THEME__ */
/* border 1px · radius 2–3px · no shadow · mono numerals */

QLabel#PageEyebrow {
    color: __DIM__;
    font-family: __MONO__;
    font-size: 9px;
    padding: 0;
}
QLabel#PageTitle {
    color: __TEXT__;
    font-size: 26px;
    font-weight: 700;
    padding: 0;
}
QLabel#PageSubtitle {
    color: __MUTED__;
    font-size: 11px;
    line-height: 1.55;
    padding: 0;
}
QLabel#PageSession {
    color: __DIM__;
    font-family: __MONO__;
    font-size: 9px;
}
QLabel#ModuleStatusChip {
    color: __MUTED__;
    background: __SURFACE2__;
    border: 1px solid __LINE__;
    border-radius: 2px;
    padding: 3px 7px;
    font-family: __MONO__;
    font-size: 9px;
}
QLabel#ModuleStatusChip[state="normal"] { color: __GREEN__; border-color: __OK_LINE__; background: __OK_SOFT__; }
QLabel#ModuleStatusChip[state="waiting"] { color: __WARN__; border-color: __WARN_LINE__; background: __WARN_SOFT__; }
QLabel#ModuleStatusChip[state="processing"] { color: __BLUE__; border-color: __LINE__; background: __SURFACE2__; }
QLabel#ModuleStatusChip[state="fault"] { color: __RED__; border-color: __BAD_LINE__; background: __BAD_SOFT__; }

QFrame#PageHero {
    background: __BG__;
    border: 0;
    border-bottom: 1px solid __LINE__;
}
QFrame#PageHero QLabel#PageTitle { padding-top: 1px; }
QFrame#PageHero QFrame#HeroActions { background: transparent; border: 0; }

QTabBar#PageTabs {
    background: __TOP__;
    border-bottom: 1px solid __LINE__;
    qproperty-drawBase: 0;
}
QTabBar#PageTabs::tab {
    background: transparent;
    color: __MUTED__;
    border: 0;
    border-bottom: 2px solid transparent;
    min-height: 36px;
    padding: 0 11px;
    font-size: 11px;
}
QTabBar#PageTabs::tab:selected {
    color: __TEXT__;
    border-bottom: 2px solid __ACCENT__;
}
QTabBar#PageTabs::tab:hover { color: __TEXT__; background: __HOVER__; }
QTabBar#PageTabs::tab:disabled { color: __DIM__; }

QFrame#PageCard {
    background: __SURFACE__;
    border: 1px solid __LINE__;
    border-radius: 3px;
}
QFrame#PageCard QFrame#PageCardHeader {
    background: __SURFACE2__;
    border: 0;
    border-bottom: 1px solid __LINE__;
    border-top-left-radius: 3px;
    border-top-right-radius: 3px;
    min-height: 34px;
}
QLabel#PageCardTitle {
    color: __TEXT__;
    font-size: 12px;
    font-weight: 600;
    padding-left: 10px;
}
QLabel#PageCardMeta {
    color: __DIM__;
    font-family: __MONO__;
    font-size: 9px;
    padding-right: 9px;
}

QFrame#MetricCard {
    background: __SURFACE__;
    border: 1px solid __LINE__;
    border-radius: 2px;
    padding: 8px 9px;
}
QLabel#MetricKey {
    color: __DIM__;
    font-family: __MONO__;
    font-size: 8.5px;
}
QLabel#MetricValue {
    color: __TEXT__;
    font-family: __MONO__;
    font-size: 16px;
    font-weight: 500;
}
QLabel#MetricValue[tone="accent"] { color: __ACCENT_HI__; }
QLabel#MetricValue[tone="warn"] { color: __WARN__; }
QLabel#MetricValue[tone="bad"] { color: __RED__; }
QLabel#MetricSub {
    color: __MUTED__;
    font-size: 9.5px;
}

QLabel#StateChip {
    border: 1px solid __LINE__;
    border-radius: 2px;
    padding: 2px 6px;
    font-family: __MONO__;
    font-size: 9px;
    color: __MUTED__;
    background: __SURFACE2__;
}
QLabel#StateChip[state="normal"] { color: __GREEN__; border-color: __OK_LINE__; background: __OK_SOFT__; }
QLabel#StateChip[state="empty"] { color: __MUTED__; border-color: __LINE__; background: __SURFACE2__; }
QLabel#StateChip[state="waiting"] { color: __WARN__; border-color: __WARN_LINE__; background: __WARN_SOFT__; }
QLabel#StateChip[state="processing"] { color: __BLUE__; border-color: __LINE__; background: __SURFACE2__; }
QLabel#StateChip[state="fault"] { color: __RED__; border-color: __BAD_LINE__; background: __BAD_SOFT__; }

QFrame#FaultCard {
    background: __SURFACE__;
    border: 1px solid __BAD_LINE__;
    border-left: 2px solid __RED__;
    border-radius: 3px;
}
QFrame#FaultCard QLabel#FaultCode {
    color: __RED__;
    font-family: __MONO__;
    font-size: 10px;
    font-weight: 600;
}
QLabel#FaultOwner {
    color: __MUTED__;
    font-family: __MONO__;
    font-size: 10px;
}
QLabel#FaultEvidence {
    color: __TEXT__;
    font-family: __MONO__;
    font-size: 10px;
}

QFrame#EmptyState {
    background: __SURFACE__;
    border: 1px solid __LINE__;
    border-radius: 3px;
    padding: 22px;
}
QLabel#EmptyTitle {
    color: __TEXT__;
    font-size: 17px;
    font-weight: 650;
}
QLabel#EmptyLead {
    color: __MUTED__;
    font-size: 11px;
    line-height: 1.6;
}

QFrame#ContextCard {
    background: __SURFACE__;
    border: 1px solid __LINE__;
    border-radius: 3px;
}
QFrame#ContextCard QLabel#ContextTitle {
    color: __TEXT__;
    font-size: 11.5px;
    font-weight: 600;
}

QFrame#EventRow {
    background: transparent;
    border: 0;
    border-bottom: 1px solid __LINE__;
    min-height: 24px;
}
QFrame#EventRow QLabel#EventTime {
    color: __DIM__;
    font-family: __MONO__;
    font-size: 9px;
}
QFrame#EventRow QLabel#EventText {
    color: __MUTED__;
    font-size: 9.5px;
}
QFrame#EventRow[tone="ok"] QLabel#EventText { color: __GREEN__; }
QFrame#EventRow[tone="warn"] QLabel#EventText { color: __WARN__; }
QFrame#EventRow[tone="bad"] QLabel#EventText { color: __RED__; }

QPlainTextEdit#StreamConsole, QTextEdit#StreamConsole, QPlainTextEdit#ScriptOutput {
    background: __HEX_BG__;
    color: __CODE__;
    border: 1px solid __LINE__;
    border-radius: 0;
    font-family: __MONO__;
    font-size: 10px;
    selection-background-color: __ACCENT_SOFT__;
    selection-color: __TEXT__;
}
QLineEdit#ComposerInput, QPlainTextEdit#ComposerInput {
    background: __INPUT_BG__;
    color: __TEXT__;
    border: 1px solid __LINE__;
    border-radius: 2px;
    min-height: 24px;
    font-family: __MONO__;
    font-size: 10px;
    padding: 3px 7px;
}
QLineEdit#ComposerInput:focus, QPlainTextEdit#ComposerInput:focus { border-color: __ACCENT_LINE__; }

QPushButton#PrimaryAction, QToolButton#PrimaryAction {
    background: __ACCENT__;
    color: __ACCENT_INK__;
    border: 1px solid __ACCENT__;
    border-radius: 2px;
    min-height: 26px;
    padding: 3px 11px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton#PrimaryAction:hover, QToolButton#PrimaryAction:hover { background: __ACCENT_HI__; border-color: __ACCENT_HI__; }
QPushButton#PrimaryAction:pressed, QToolButton#PrimaryAction:pressed { background: __ACCENT__; }
QPushButton#PrimaryAction:disabled, QToolButton#PrimaryAction:disabled { background: __SURFACE2__; color: __DIM__; border-color: __LINE__; }

QPushButton#SecondaryAction, QToolButton#SecondaryAction {
    background: __SURFACE2__;
    color: __MUTED__;
    border: 1px solid __LINE__;
    border-radius: 2px;
    min-height: 26px;
    padding: 3px 9px;
    font-size: 11px;
}
QPushButton#SecondaryAction:hover, QToolButton#SecondaryAction:hover { background: __HOVER__; color: __TEXT__; border-color: __LINE_STRONG__; }

QProgressBar#PageProgress {
    background: __SURFACE2__;
    border: 1px solid __LINE__;
    border-radius: 2px;
    max-height: 4px;
    text-align: center;
    color: transparent;
}
QProgressBar#PageProgress::chunk { background: __ACCENT__; }

QTableView#VirtualTable {
    background: __SURFACE__;
    alternate-background-color: __STRIPE__;
    color: __TEXT__;
    border: 1px solid __LINE__;
    border-radius: 0;
    gridline-color: __LINE__;
    selection-background-color: __ACCENT_SOFT__;
    selection-color: __TEXT__;
    font-family: __MONO__;
    font-size: 10px;
}
QTableView#VirtualTable QHeaderView::section {
    background: __TABLE_HEAD__;
    color: __DIM__;
    border: 0;
    border-bottom: 1px solid __LINE__;
    min-height: 24px;
    padding: 0 7px;
    font-family: __MONO__;
    font-size: 8.5px;
}
QTableView#VirtualTable::item { min-height: 24px; padding: 0 7px; }
QTableView#VirtualTable::item:selected { background: __ACCENT_SOFT__; color: __TEXT__; }

QFrame#DataHealth {
    background: __SURFACE2__;
    border: 1px solid __LINE__;
    border-radius: 2px;
}
QLabel#HealthLabel {
    color: __DIM__;
    font-family: __MONO__;
    font-size: 8.5px;
}
QLabel#HealthValue {
    color: __TEXT__;
    font-family: __MONO__;
    font-size: 10px;
}
QLabel#HealthValue[tone="warn"] { color: __WARN__; }
QLabel#HealthValue[tone="bad"] { color: __RED__; }

QPushButton#FilterChip, QToolButton#FilterChip {
    background: __SURFACE2__;
    color: __DIM__;
    border: 1px solid __LINE__;
    border-radius: 2px;
    min-height: 22px;
    padding: 2px 7px;
    font-family: __MONO__;
    font-size: 9px;
}
QPushButton#FilterChip[active="true"], QToolButton#FilterChip[active="true"] {
    color: __ACCENT_HI__;
    background: __ACCENT_SOFT__;
    border-color: __ACCENT_LINE__;
}

QFrame#PageFooter {
    background: __SURFACE2__;
    border: 1px solid __LINE__;
    border-radius: 2px;
}
QLabel#BufferLabel, QLabel#RetentionLabel {
    color: __DIM__;
    font-family: __MONO__;
    font-size: 9px;
}

QFrame#CommandPalette {
    background: __SURFACE__;
    border: 1px solid __LINE_STRONG__;
    border-radius: 3px;
}
QLineEdit#PaletteInput {
    background: __INPUT_BG__;
    color: __TEXT__;
    border: 0;
    border-bottom: 1px solid __LINE__;
    font-family: __MONO__;
    font-size: 11px;
    padding: 9px 10px;
}
QPushButton#PaletteRow {
    background: transparent;
    border: 0;
    border-radius: 0;
    color: __TEXT__;
    text-align: left;
    padding: 8px 10px;
}
QPushButton#PaletteRow:hover { background: __HOVER__; }
QPushButton#PaletteRow:focus { border-left: 2px solid __ACCENT__; }

QFrame#HelpDrawer {
    background: __SURFACE__;
    border-left: 1px solid __LINE__;
    border-radius: 0;
}
QFrame#TempHandoff {
    background: __SURFACE__;
    border: 1px solid __LINE_STRONG__;
    border-radius: 3px;
}
QLabel#Toast {
    background: __SURFACE3__;
    color: __TEXT__;
    border: 1px solid __LINE_STRONG__;
    border-radius: 2px;
    padding: 6px 10px;
    font-family: __MONO__;
    font-size: 9.5px;
}

QSplitter#MainContentSplitter::handle, QSplitter#PacketConsoleInspectorSplitter::handle {
    background: __LINE__;
    width: 1px;
    height: 1px;
}
QDockWidget#PacketInspectorDock {
    background: __TOP__;
    border: 0;
    border-top: 1px solid __LINE_STRONG__;
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
}
QDockWidget#PacketInspectorDock::title {
    background: __SURFACE2__;
    color: __TEXT__;
    border-bottom: 1px solid __LINE__;
    padding: 5px 9px;
    text-align: left;
}
QWidget#PacketConsoleWidget {
    background: __TOP__;
    border: 0;
}
"""


def build_component_qss(theme: ThemeName | str = "dark") -> str:
    p = palette_for(theme)
    values = {
        "THEME": str(theme),
        "BG": p.bg, "TOP": p.top, "SIDE": p.side, "SURFACE": p.surface,
        "SURFACE2": p.surface2, "SURFACE3": p.surface3,
        "LINE": p.line, "LINE_STRONG": p.line_strong,
        "TEXT": p.text, "MUTED": p.muted, "DIM": p.dim,
        "ACCENT": p.accent, "ACCENT_HI": p.accent_hi, "ACCENT_INK": p.accent_ink,
        "ACCENT_SOFT": p.accent_soft, "ACCENT_LINE": p.accent_line,
        "BLUE": p.blue, "GREEN": p.green, "RED": p.red,
        "WARN": p.warn, "WARN_LINE": p.warn_line, "WARN_SOFT": p.warn_soft,
        "OK_LINE": p.ok_line, "OK_SOFT": p.ok_soft, "BAD_LINE": p.bad_line, "BAD_SOFT": p.bad_soft,
        "HOVER": p.hover, "INPUT_BG": p.input_bg, "TABLE_HEAD": p.table_head,
        "STRIPE": p.stripe, "CODE": p.code, "HEX_BG": p.input_bg,
        "MONO": MONO_FONT,
    }
    out = _PAGE_QSS
    for key, value in values.items():
        out = out.replace("__" + key + "__", value)
    return out


def build_stylesheet(theme: ThemeName | str = "dark") -> str:
    """Shell QSS + the v2 page-component contract, for one theme."""
    return _build_base_stylesheet(theme) + "\n" + build_component_qss(theme)
'''

text = text.rstrip() + appendix
path.write_text(text, encoding="utf-8")
print(path, path.stat().st_size)
