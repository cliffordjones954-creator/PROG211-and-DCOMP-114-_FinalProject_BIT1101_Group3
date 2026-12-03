"""
AuraClinic - shared look & feel for the PyQt6 GUI.
Same palette, fonts, sizes and icons as the original design.
"""
import os

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QPixmap, QFont
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QWidget)

# ── Palette (unchanged) ───────────────────────────────────────────────────────
TEAL        = "#1787AE"
BTN_BLUE    = "#5BBFDE"
BTN_HOVER   = "#3aa8cc"
WHITE       = "#FFFFFF"
SIDEBAR_BG  = "#eaf4f9"
CONTENT_BG  = "#f4f8fb"
TEXT_DARK   = "#1a2e44"
TEXT_MID    = "#4a6070"
INPUT_BD    = "#D0DCE8"
FIELD_BD    = "#8a9aa8"
ROW_ALT     = "#f0f7fb"
DEL_RED     = "#e74c3c"
DEL_HOVER   = "#c0392b"
SAVE_DARK   = "#1e3a5f"
CANCEL_RED  = "#e74c3c"
COMPLETE_GR = "#27ae60"
EDIT_ORANGE = "#e67e22"
TEAL_DARK   = "#0f6080"
GREY        = "#6c757d"

HEADER_H  = 100
SIDEBAR_W = 210
FONT      = "Segoe UI"

_HOVER = {TEAL: TEAL_DARK, DEL_RED: DEL_HOVER, SAVE_DARK: "#162d4a", BTN_BLUE: BTN_HOVER,
          COMPLETE_GR: "#1e8449", EDIT_ORANGE: "#ca6f1e", GREY: "#5a6268"}

APP_STYLESHEET = f"""
* {{ font-family: '{FONT}'; }}
QLineEdit, QComboBox {{
    background: {WHITE}; color: {TEXT_DARK}; border: 1px solid {FIELD_BD};
    padding: 4px 6px; font-size: 10pt; min-height: 20px;
}}
QLineEdit:read-only {{ background: #eef3f7; }}
QComboBox QAbstractItemView {{ background: {WHITE}; color: {TEXT_DARK};
    selection-background-color: {BTN_BLUE}; selection-color: {WHITE}; }}
QGroupBox {{
    background: {WHITE}; border: 1px solid {FIELD_BD}; margin-top: 10px;
    font-size: 9pt; font-weight: bold; color: {TEAL};
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 4px; }}
QTableWidget {{
    background: {WHITE}; alternate-background-color: {ROW_ALT}; color: {TEXT_DARK};
    gridline-color: {INPUT_BD}; font-size: 9pt; border: 1px solid {INPUT_BD};
    selection-background-color: {BTN_BLUE}; selection-color: {WHITE};
}}
QHeaderView::section {{
    background: {TEAL}; color: {WHITE}; font-weight: bold; font-size: 9pt;
    padding: 6px; border: none; border-right: 1px solid {TEAL_DARK};
}}
QScrollArea {{ border: none; background: {WHITE}; }}
QToolTip {{ background: {WHITE}; color: {TEXT_DARK}; border: 1px solid {FIELD_BD}; }}
"""

# ── Icons ─────────────────────────────────────────────────────────────────────
_ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Logo and icons")
_cache = {}


def asset_path(name: str) -> str:
    return os.path.join(_ICON_DIR, name)


def load_icon(name: str):
    """QIcon from the 'Logo and icons' folder, or None when the file is missing."""
    path = asset_path(name)
    if not os.path.exists(path):
        return None
    if name not in _cache:
        _cache[name] = QIcon(path)
    return _cache[name]


def icon_label(name: str, size: int) -> QLabel | None:
    path = asset_path(name)
    if not os.path.exists(path):
        return None
    lbl = QLabel()
    lbl.setPixmap(QPixmap(path).scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation))
    lbl.setStyleSheet("background: transparent;")
    return lbl


# ── Widgets / helpers ─────────────────────────────────────────────────────────
def make_button(text, bg, icon=None, cmd=None, padx=14, pady=8, size=10, icon_px=16) -> QPushButton:
    b = QPushButton(f"  {text}")
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setStyleSheet(
        f"QPushButton {{ background:{bg}; color:{WHITE}; border:none; font-size:{size}pt;"
        f" font-weight:bold; padding:{pady}px {padx}px; }}"
        f"QPushButton:hover {{ background:{_HOVER.get(bg, bg)}; }}"
        f"QPushButton:disabled {{ background:#b8c4cc; }}")
    if icon is not None:
        b.setIcon(icon)
        b.setIconSize(QSize(icon_px, icon_px))
    if cmd:
        b.clicked.connect(lambda _checked=False: cmd())
    return b


def label(text, color=TEXT_MID, size=9, bold=False, align=None) -> QLabel:
    l = QLabel(text)
    l.setStyleSheet(f"color:{color}; font-size:{size}pt; font-weight:{'bold' if bold else 'normal'};"
                    " background: transparent;")
    if align:
        l.setAlignment(align)
    return l


def section_title(text: str) -> QWidget:
    """'PATIENT REGISTRATION ────────' heading used on the Register page."""
    w = QWidget()
    w.setStyleSheet(f"background:{WHITE};")
    lay = QHBoxLayout(w)
    lay.setContentsMargins(18, 14, 18, 6)
    lay.addWidget(label(text, TEAL, 11, True))
    line = QFrame()
    line.setFixedHeight(1)
    line.setStyleSheet(f"background:{INPUT_BD};")
    lay.addWidget(line, 1, Qt.AlignmentFlag.AlignVCenter)
    return w


def page_titlebar(icon_name: str, title: str, subtitle: str, crumb: str) -> QWidget:
    """Title row used by Book / Records / Search pages."""
    bar = QWidget()
    bar.setStyleSheet(f"background:{WHITE};")
    lay = QHBoxLayout(bar)
    lay.setContentsMargins(18, 14, 18, 4)
    ico = icon_label(icon_name, 28)
    if ico:
        lay.addWidget(ico)
    lay.addWidget(label(title, TEXT_DARK, 14, True))
    lay.addSpacing(8)
    lay.addWidget(label(subtitle, TEXT_MID, 9))
    lay.addStretch(1)
    home = icon_label("home icon.png", 16)
    if home:
        lay.addWidget(home)
    lay.addWidget(label(f" / {crumb}", TEXT_MID, 9))
    return bar


def setup_table(table, headers, widths, center=()):
    """Apply the standard AuraClinic table look."""
    from PyQt6.QtWidgets import QAbstractItemView, QHeaderView
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(list(headers))
    table.setAlternatingRowColors(True)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(28)
    table.horizontalHeader().setStretchLastSection(True)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
    for i, w in enumerate(widths):
        table.setColumnWidth(i, w)
    table.setProperty("center_cols", [list(headers).index(c) for c in center])


def fill_table(table, rows):
    """rows = list of tuples; centred columns come from setup_table()."""
    from PyQt6.QtWidgets import QTableWidgetItem
    center = table.property("center_cols") or []
    table.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            item = QTableWidgetItem(str(value))
            if c in center:
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(r, c, item)
