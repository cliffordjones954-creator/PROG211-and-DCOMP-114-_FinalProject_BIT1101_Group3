"""
AuraClinic - Main Application (PyQt6 + PostgreSQL)
Pages: Register Patient · Book Appointment · Appointment Records · Search Patient

Opened by login_page.py as:  RegisterPatientApp(login_window, username=...)
All data is read from / written to PostgreSQL through database.py; the model
classes in models.py validate every value before it reaches the database.
"""
import csv
import datetime
import functools
import re
import sys

from PyQt6.QtCore import QSize, Qt, QTimer
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (QApplication, QComboBox, QDialog, QFileDialog, QFrame, QGridLayout,
                             QGroupBox, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
                             QPushButton, QScrollArea, QTableWidget, QVBoxLayout, QWidget)

from database import DatabaseError, get_db
from models import (APPT_TYPES, Appointment, BLOOD_GROUPS, GENDERS, Patient, STATUSES, TIME_SLOTS,
                    ValidationError)
from theme import (APP_STYLESHEET, BTN_BLUE, CANCEL_RED, COMPLETE_GR, CONTENT_BG, DEL_HOVER,
                   DEL_RED, EDIT_ORANGE, GREY, HEADER_H, INPUT_BD, SAVE_DARK, SIDEBAR_BG,
                   SIDEBAR_W, TEAL, TEXT_DARK, TEXT_MID, WHITE, asset_path, fill_table,
                   label, load_icon, make_button, page_titlebar, section_title, setup_table)

def csv_safe(text: str) -> str:
    """Prefix cells that Excel / Sheets would run as a formula (=, @, tab, CR, or a +/- that is
    not a plain number or phone number such as +23276123456)."""
    if text[:1] in ("=", "@", "\t", "\r"):
        return "'" + text
    if text[:1] in ("+", "-") and not re.fullmatch(r"[+-]?[0-9() -]+", text):
        return "'" + text
    return text


def check_filter_dates(*values) -> None:
    """Reject a half-typed / invalid date in a search filter with a clear message."""
    for v in values:
        if v and not Appointment.valid_date(v):
            raise ValidationError("Dates must be in YYYY-MM-DD format (for example 2026-11-27).")


STATUS_COLORS = {"Booked": "#1787AE", "Completed": "#27ae60", "Cancelled": "#e74c3c"}


# ── small helpers ─────────────────────────────────────────────────────────────
def guarded(method):
    """Show database / validation problems in a message box instead of crashing."""
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        except ValidationError as exc:
            QMessageBox.warning(self, "Validation", str(exc))
        except DatabaseError as exc:
            title = "Conflict" if "already has an appointment" in str(exc) else "Database Error"
            QMessageBox.critical(self, title, str(exc))
    return wrapper


def white(widget: QWidget, name="wpage") -> QWidget:
    widget.setObjectName(name)
    widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    widget.setStyleSheet(f"#{name} {{ background:{WHITE}; }}")
    return widget


def entry(readonly=False, width=None, text="") -> QLineEdit:
    e = QLineEdit(text)
    e.setReadOnly(readonly)
    if width:
        e.setFixedWidth(width)
    return e


def combo(values, current=None, width=None) -> QComboBox:
    c = QComboBox()
    c.addItems(list(values))
    if current is not None:
        c.setCurrentText(current)
    if width:
        c.setFixedWidth(width)
    return c


def right_label(text) -> QLabel:
    return label(text, TEXT_MID, 9, align=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)


def group(title: str) -> tuple[QGroupBox, QVBoxLayout]:
    box = QGroupBox(f"  {title}")
    lay = QVBoxLayout(box)
    lay.setContentsMargins(10, 14, 10, 8)
    return box, lay


def scroll_page(page: QWidget) -> tuple[QVBoxLayout, QWidget]:
    """Make `page` a scroll area; returns (layout for content, inner widget)."""
    outer = QVBoxLayout(page)
    outer.setContentsMargins(0, 0, 0, 0)
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    inner = white(QWidget(), "inner")
    lay = QVBoxLayout(inner)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)
    sa.setWidget(inner)
    outer.addWidget(sa)
    return lay, inner


# MAIN APP SHELL
# ══════════════════════════════════════════════════════════════════════════════

from roles import HIDDEN, PAGES, UsersPage


class RegisterPatientApp(QMainWindow):

    NAV = (("register",     "Register Patient",    "Vector.png"),
           ("book",         "Book Appointment",    "Calender icon.png"),
           ("appointments", "Appointment Records", "appointment records icon.png"),
           ("search",       "Search Patient",      "Search patient icon.png"),
           ("users",        "Users",               "user icon.png"))

    def __init__(self, login_window=None, username="", role="staff", doctor=None):
        super().__init__()
        self.role, self.doctor = role, doctor
        self.login_window = login_window
        self.username = username
        self._active_key = None
        self._page = None
        self._nav_btns = {}

        self.setWindowTitle("AuraClinic — Healthcare Management System")
        self.resize(1280, 800)
        self.setMinimumSize(1100, 700)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

        root = white(QWidget(), "root")
        self.setCentralWidget(root)
        v = QVBoxLayout(root)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        v.addWidget(self._build_header())
        v.addWidget(self._build_body(), 1)
        v.addWidget(self._build_footer())
        self._show_page(PAGES[role][0])

    # ── header ────────────────────────────────────────────────────────────────
    def _build_header(self) -> QWidget:
        hdr = QWidget()
        hdr.setFixedHeight(HEADER_H)
        hdr.setStyleSheet(f"background:{TEAL};")
        lay = QHBoxLayout(hdr)
        lay.setContentsMargins(6, 0, 20, 0)

        logo = QLabel()
        pix = QPixmap(asset_path("image.png"))
        if not pix.isNull():
            logo.setPixmap(pix.scaled(115, 90, Qt.AspectRatioMode.IgnoreAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation))
        logo.setFixedWidth(115)
        lay.addWidget(logo)

        tf = QVBoxLayout()
        tf.setContentsMargins(10, 0, 0, 0)
        tf.addStretch(1)
        tf.addWidget(label("Aura Clinic Healthcare Management System", WHITE, 20, True))
        tf.addWidget(label("Better Care, Better Health, Better Life", "#c8eaf5", 11))
        tf.addStretch(1)
        lay.addLayout(tf, 1)

        self._clock = label("", WHITE, 10, align=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        lay.addWidget(self._clock)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)
        self._tick()
        return hdr

    def _tick(self):
        n = datetime.datetime.now()
        self._clock.setText(f"{n:%B %d, %Y}\n{n:%I:%M:%S %p}")

    # ── body: sidebar + content ───────────────────────────────────────────────
    def _build_body(self) -> QWidget:
        body = QWidget()
        h = QHBoxLayout(body)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        sb = QWidget()
        sb.setFixedWidth(SIDEBAR_W)
        sb.setStyleSheet(f"background:{SIDEBAR_BG};")
        sl = QVBoxLayout(sb)
        sl.setContentsMargins(10, 18, 10, 10)
        sl.setSpacing(6)
        sl.addWidget(label("MAIN MENU", TEAL, 11, True, Qt.AlignmentFlag.AlignHCenter))
        sl.addSpacing(6)

        for key, text, icon_name in self.NAV:
            if key not in PAGES[self.role]:
                continue
            btn = QPushButton(f"  {text}")
            ico = load_icon(icon_name)
            if ico:
                btn.setIcon(ico)
                btn.setIconSize(QSize(22, 22))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _c=False, k=key: self._show_page(k))
            self._nav_btns[key] = btn
            sl.addWidget(btn)

        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f"background:{INPUT_BD};")
        sl.addSpacing(6)
        sl.addWidget(line)
        sl.addSpacing(6)
        sl.addWidget(make_button("Log-out", DEL_RED, load_icon("log-out icon.png"),
                                 self._logout, padx=8, pady=10, icon_px=20))
        sl.addStretch(1)
        self._style_nav()

        divider = QFrame()
        divider.setFixedWidth(1)
        divider.setStyleSheet(f"background:{INPUT_BD};")

        self._content = white(QWidget(), "content")
        self._content_lay = QVBoxLayout(self._content)
        self._content_lay.setContentsMargins(0, 0, 0, 0)

        h.addWidget(sb)
        h.addWidget(divider)
        h.addWidget(self._content, 1)
        return body

    def _style_nav(self):
        for key, btn in self._nav_btns.items():
            active = key == self._active_key
            btn.setStyleSheet(
                f"QPushButton {{ background:{BTN_BLUE if active else SIDEBAR_BG};"
                f" color:{WHITE if active else TEXT_DARK}; border:none; text-align:left;"
                f" font-size:10pt; padding:10px 8px; }}"
                f"QPushButton:hover {{ background:{'#3aa8cc' if active else BTN_BLUE}; color:{WHITE}; }}")

    def _show_page(self, key):
        if key not in PAGES[self.role]:
            return
        self._active_key = key
        self._style_nav()
        if self._page is not None:
            self._content_lay.removeWidget(self._page)
            self._page.deleteLater()
        pages = {"register": RegisterPatientPage, "book": BookAppointmentPage,
                 "appointments": AppointmentRecordsPage, "search": SearchPatientPage,
                 "users": UsersPage}
        self._page = pages[key](self)
        self._content_lay.addWidget(self._page)
        for b in self._page.findChildren(QPushButton):
            if b.text().strip() in HIDDEN[self.role]:
                b.hide()

    # ── footer ────────────────────────────────────────────────────────────────
    def _build_footer(self) -> QWidget:
        ft = QWidget()
        ft.setFixedHeight(28)
        ft.setStyleSheet(f"background:{TEAL};")
        lay = QHBoxLayout(ft)
        lay.setContentsMargins(14, 0, 14, 0)
        lay.addWidget(label(f"User: {self.username}", WHITE, 8))
        lay.addStretch(1)
        lay.addWidget(label("Welcome to Aura Clinic Healthcare Management System", WHITE, 8))
        lay.addStretch(1)
        lay.addWidget(label("Version 2.0", WHITE, 8))
        return ft

    def _logout(self):
        if QMessageBox.question(self, "Log Out", "Are you sure you want to log out?") \
                == QMessageBox.StandardButton.Yes:
            if self.login_window:
                self.login_window.show()
            self.close()


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE — REGISTER PATIENT
# ══════════════════════════════════════════════════════════════════════════════
class RegisterPatientPage(QWidget):

    HEADERS = ("Patient ID", "Full Name", "Age", "Gender", "Phone Number",
               "Blood Group", "Date Registered", "Email")

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.db = get_db()
        self._selected_id = None
        lay, _ = scroll_page(self)
        lay.addWidget(section_title("PATIENT REGISTRATION"))
        lay.addWidget(self._build_form())
        lay.addWidget(self._build_buttons())
        lay.addWidget(section_title("PATIENT LIST"))
        lay.addWidget(self._build_table(), 1)
        self._clear_form()
        self._refresh_table()

    def _build_form(self) -> QWidget:
        w = white(QWidget(), "form")
        g = QGridLayout(w)
        g.setContentsMargins(18, 4, 18, 4)
        g.setColumnStretch(1, 1)
        g.setColumnStretch(3, 1)

        self.v_id = entry(readonly=True)
        self.v_name, self.v_age = entry(), entry()
        self.v_gender = combo(GENDERS, "Male")
        self.v_phone = entry()
        self.v_address, self.v_email = entry(), entry()
        self.v_blood = combo(("",) + BLOOD_GROUPS)
        self.v_condition, self.v_regdate = entry(), entry()

        left = (("Patient ID:", self.v_id), ("Full Name:", self.v_name), ("Age:", self.v_age),
                ("Gender:", self.v_gender), ("Phone Number:", self.v_phone))
        right = (("Address:", self.v_address), ("Email:", self.v_email),
                 ("Blood Group:", self.v_blood), ("Medical Condition:", self.v_condition),
                 ("Date Registered:", self.v_regdate))
        for r, (text, widget) in enumerate(left):
            g.addWidget(right_label(text), r, 0)
            g.addWidget(widget, r, 1)
        for r, (text, widget) in enumerate(right):
            g.addWidget(right_label(text), r, 2)
            g.addWidget(widget, r, 3)
        g.setVerticalSpacing(10)
        g.setHorizontalSpacing(8)
        return w

    def _build_buttons(self) -> QWidget:
        w = white(QWidget(), "btns")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(18, 12, 18, 12)
        lay.addWidget(make_button("Save Patient", SAVE_DARK, load_icon("Save patient icon.png"), self._save, icon_px=18))
        lay.addWidget(make_button("Update", BTN_BLUE, load_icon("update icon.png"), self._update, icon_px=18))
        lay.addWidget(make_button("Delete", DEL_RED, load_icon("delete icon.png"), self._delete, icon_px=18))
        lay.addWidget(make_button("Clear", GREY, load_icon("clear icon.png"), self._clear_form, icon_px=18))
        lay.addStretch(1)
        return w

    def _build_table(self) -> QWidget:
        w = white(QWidget(), "tbl")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(18, 0, 18, 18)
        self.table = QTableWidget()
        setup_table(self.table, self.HEADERS, (80, 160, 50, 80, 110, 90, 110, 190),
                    center=("Age", "Gender", "Blood Group"))
        self.table.setMinimumHeight(300)
        self.table.itemSelectionChanged.connect(self._on_select)
        lay.addWidget(self.table)
        return w

    @guarded
    def _refresh_table(self):
        patients = self.db.refresh_patients()
        fill_table(self.table, [p.to_row() for p in patients])

    def _on_select(self):
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return
        p = self.db.patients.get(self.table.item(rows[0].row(), 0).text())
        if not p:
            return
        self._selected_id = p.record_id
        self.v_id.setText(p.record_id)
        self.v_name.setText(p.name)
        self.v_age.setText(str(p.age))
        self.v_gender.setCurrentText(p.gender)
        self.v_phone.setText(p.phone)
        self.v_address.setText(p.address)
        self.v_email.setText(p.email)
        self.v_blood.setCurrentText(p.blood)
        self.v_condition.setText(p.condition)
        self.v_regdate.setText(p.reg_date)

    def _collect(self, patient_id: str) -> Patient:
        """Build (and thereby validate) a Patient object from the form."""
        p = Patient(patient_id, self.v_name.text(), self.v_age.text().strip(),
                    self.v_gender.currentText(), self.v_phone.text(), self.v_email.text(),
                    self.v_address.text(), self.v_blood.currentText(), self.v_condition.text(),
                    self.v_regdate.text().strip() or None)
        p.validate()
        return p

    @guarded
    def _save(self):
        if self.db.patients.get(self.v_id.text()):
            QMessageBox.warning(self, "Save", "Already registered — use Update.")
            return
        p = self._collect(self.v_id.text())
        new_id = self.db.add_patient(p)
        self._refresh_table()
        QMessageBox.information(self, "Saved", f"Patient {new_id} registered successfully.")
        self._clear_form()

    @guarded
    def _update(self):
        if not self._selected_id:
            QMessageBox.warning(self, "Update", "Select a patient to update.")
            return
        p = self._collect(self._selected_id)
        self.db.update_patient(self._selected_id, p)
        self._refresh_table()
        QMessageBox.information(self, "Updated", f"Patient {self._selected_id} updated.")

    @guarded
    def _delete(self):
        if not self._selected_id:
            QMessageBox.warning(self, "Delete", "Select a patient to delete.")
            return
        pid = self._selected_id
        msg = (f"{pid} has active appointments. Delete patient anyway?"
               if self.db.active_appointments(pid) else f"Delete patient {pid}?")
        if QMessageBox.question(self, "Delete", msg) == QMessageBox.StandardButton.Yes:
            self.db.delete_patient(pid)
            self._refresh_table()
            self._clear_form()

    @guarded
    def _clear_form(self):
        self._selected_id = None
        self.table.clearSelection()
        self.v_id.setText(self.db.peek_next_patient_id())
        for e in (self.v_name, self.v_age, self.v_address, self.v_email, self.v_condition, self.v_phone):
            e.clear()
        self.v_gender.setCurrentText("Male")
        self.v_blood.setCurrentIndex(0)
        self.v_regdate.setText(datetime.date.today().isoformat())


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE — SEARCH PATIENT
# ══════════════════════════════════════════════════════════════════════════════
class SearchPatientPage(QWidget):

    HEADERS = ("Patient ID", "Full Name", "Age", "Gender", "Phone Number", "Blood Group", "Date Registered")

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.db = get_db()
        white(self)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(page_titlebar("Search patient icon.png", "SEARCH PATIENT",
                                    "Search and view patient information", "SEARCH PATIENT"))
        lay.addWidget(self._build_filters())
        lay.addWidget(self._build_results(), 1)
        self._do_search()

    def _build_filters(self) -> QWidget:
        wrap = white(QWidget(), "fw")
        wl = QVBoxLayout(wrap)
        wl.setContentsMargins(18, 4, 18, 8)
        box, lay = group("Search Filters")
        wl.addWidget(box)

        r1, r2, r3 = QHBoxLayout(), QHBoxLayout(), QHBoxLayout()
        self.sv_by = combo(("Patient ID", "Full Name"), width=130)
        self.sv_kw = entry(width=210)
        r1.addWidget(label("Search By:")); r1.addWidget(self.sv_by)
        r1.addSpacing(10); r1.addWidget(label("Keyword:")); r1.addWidget(self.sv_kw)
        r1.addSpacing(10)
        r1.addWidget(make_button("Search", TEAL, load_icon("Search patient icon.png"), self._do_search, pady=5))
        r1.addWidget(make_button("Reset", GREY, load_icon("reseticon.png"), self._reset, pady=5))
        r1.addStretch(1)

        self.sv_name, self.sv_phone = entry(width=180), entry(width=180)
        r2.addWidget(label("Full Name:")); r2.addWidget(self.sv_name)
        r2.addSpacing(10); r2.addWidget(label("Phone Number:")); r2.addWidget(self.sv_phone)
        r2.addStretch(1)

        self.sv_gender = combo(("All",) + GENDERS, width=90)
        self.sv_blood = combo(("All",) + BLOOD_GROUPS, width=80)
        self.sv_from, self.sv_to = entry(width=100), entry(width=100)
        self.sv_from.setPlaceholderText("YYYY-MM-DD")
        self.sv_to.setPlaceholderText("YYYY-MM-DD")
        r3.addWidget(label("Gender:")); r3.addWidget(self.sv_gender)
        r3.addSpacing(10); r3.addWidget(label("Blood Group:")); r3.addWidget(self.sv_blood)
        r3.addSpacing(10); r3.addWidget(label("Date Registered From:")); r3.addWidget(self.sv_from)
        r3.addWidget(label("To:")); r3.addWidget(self.sv_to)
        r3.addStretch(1)

        for r in (r1, r2, r3):
            lay.addLayout(r)
        return wrap

    def _build_results(self) -> QWidget:
        w = white(QWidget(), "rw")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(18, 0, 18, 10)
        top = QHBoxLayout()
        self._count = label("Search Results\nTotal Records Found: 0", TEAL, 9, True)
        top.addWidget(self._count)
        top.addStretch(1)
        top.addWidget(make_button("Export", BTN_BLUE, load_icon("export icon.png"), self._export, pady=5))
        lay.addLayout(top)
        self.table = QTableWidget()
        setup_table(self.table, self.HEADERS, (90, 180, 55, 90, 120, 100, 120),
                    center=("Age", "Gender", "Blood Group"))
        lay.addWidget(self.table, 1)
        return w

    @guarded
    def _do_search(self):
        check_filter_dates(self.sv_from.text().strip(), self.sv_to.text().strip())
        results = self.db.load_patients(
            name=self.sv_name.text().strip(), pid_kw=self.sv_kw.text().strip(),
            by=self.sv_by.currentText(), phone=self.sv_phone.text().strip(),
            gender=self.sv_gender.currentText(), blood=self.sv_blood.currentText(),
            date_from=self.sv_from.text().strip(), date_to=self.sv_to.text().strip())
        fill_table(self.table, [p.to_row()[:7] for p in results])
        self._count.setText(f"Search Results\nTotal Records Found: {len(results)}")

    def _reset(self):
        for e in (self.sv_kw, self.sv_name, self.sv_phone, self.sv_from, self.sv_to):
            e.clear()
        self.sv_by.setCurrentIndex(0)
        self.sv_gender.setCurrentIndex(0)
        self.sv_blood.setCurrentIndex(0)
        self._do_search()

    def _export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export Patients", "patients.csv", "CSV files (*.csv)")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(self.HEADERS)
                for r in range(self.table.rowCount()):
                    w.writerow([csv_safe(self.table.item(r, c).text()) for c in range(self.table.columnCount())])
            QMessageBox.information(self, "Exported", f"Saved to {path}")
        except OSError as exc:
            QMessageBox.critical(self, "Export Error", str(exc))


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE — BOOK APPOINTMENT
# ══════════════════════════════════════════════════════════════════════════════
class BookAppointmentPage(QWidget):

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.db = get_db()
        self._busy = False
        self._slot_btns = {}
        try:
            self._docs_by_dept = self.db.doctors_by_department()
            self._type_ids = self.db.appointment_types()
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            self._docs_by_dept, self._type_ids = {}, {}
        self._doctor_ids = {d.name: d.doctor_id for docs in self._docs_by_dept.values() for d in docs}

        white(self)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(page_titlebar("Calender icon.png", "BOOK APPOINTMENT",
                                    "Schedule a new appointment for a patient", "Book Appointment"))
        main = white(QWidget(), "bm")
        ml = QHBoxLayout(main)
        ml.setContentsMargins(18, 8, 18, 8)
        left, right = QVBoxLayout(), QVBoxLayout()
        ml.addLayout(left, 3)
        ml.addSpacing(10)
        ml.addLayout(right, 2)
        lay.addWidget(main, 1)
        self._build_left(left)
        self._build_right(right)
        self._on_dept_change()

    def _build_left(self, lay: QVBoxLayout):
        # patient information
        box, bl = group("PATIENT INFORMATION")
        g = QGridLayout()
        g.setColumnStretch(1, 1)
        self.bv_pid = entry()
        row = QHBoxLayout()
        row.addWidget(self.bv_pid, 1)
        row.addWidget(make_button("Search", BTN_BLUE, load_icon("Search patient icon.png"),
                                  self._lookup_patient, padx=10, pady=4))
        self.bv_name, self.bv_phone = entry(readonly=True), entry(readonly=True)
        g.addWidget(right_label("Patient ID:"), 0, 0); g.addLayout(row, 0, 1)
        g.addWidget(right_label("Full Name:"), 1, 0); g.addWidget(self.bv_name, 1, 1)
        g.addWidget(right_label("Phone Number:"), 2, 0); g.addWidget(self.bv_phone, 2, 1)
        g.setVerticalSpacing(10)
        bl.addLayout(g)
        lay.addWidget(box)

        # appointment details
        box, bl = group("APPOINTMENT DETAILS")
        g = QGridLayout()
        g.setColumnStretch(1, 1)
        depts = list(self._docs_by_dept) or [""]
        self.bv_dept = combo(depts)
        self.bv_doc = combo(())
        self.bv_type = combo(list(self._type_ids) or APPT_TYPES)
        self.bv_date = entry(text=datetime.date.today().isoformat())
        self.bv_time = combo(("",) + TIME_SLOTS)
        self.bv_notes = entry()
        rows = (("Department:", self.bv_dept), ("Doctor:", self.bv_doc),
                ("Appointment Type:", self.bv_type), ("Date:", self.bv_date),
                ("Time:", self.bv_time), ("Reason (Optional):", self.bv_notes))
        for r, (t, w) in enumerate(rows):
            g.addWidget(right_label(t), r, 0)
            g.addWidget(w, r, 1)
        g.setVerticalSpacing(10)
        bl.addLayout(g)
        lay.addWidget(box)

        self.bv_dept.currentIndexChanged.connect(lambda _: self._on_dept_change())
        self.bv_doc.currentIndexChanged.connect(lambda _: self._changed())
        self.bv_date.textChanged.connect(lambda _: self._changed())
        self.bv_time.currentIndexChanged.connect(lambda _: self._changed())
        self.bv_type.currentIndexChanged.connect(lambda _: self._refresh_summary())
        self.bv_notes.textChanged.connect(lambda _: self._refresh_summary())

        btns = QHBoxLayout()
        btns.addWidget(make_button("Book Appointment", SAVE_DARK, load_icon("Calender icon.png"), self._book))
        btns.addWidget(make_button("Reset", BTN_BLUE, load_icon("reseticon.png"), self._reset))
        btns.addWidget(make_button("Cancel", GREY, load_icon("clear icon.png"), self._reset))
        btns.addStretch(1)
        lay.addLayout(btns)
        lay.addStretch(1)

    def _build_right(self, lay: QVBoxLayout):
        box, bl = group("DOCTOR AVAILABILITY")
        self._avail_doc = label("", TEXT_DARK, 9)
        self._avail_date = label("", TEXT_DARK, 9)
        r1, r2 = QHBoxLayout(), QHBoxLayout()
        r1.addWidget(label("Doctor:", TEXT_MID, 9, True)); r1.addWidget(self._avail_doc); r1.addStretch(1)
        r2.addWidget(label("Date:", TEXT_MID, 9, True)); r2.addWidget(self._avail_date); r2.addStretch(1)
        bl.addLayout(r1); bl.addLayout(r2)
        self._slot_grid = QGridLayout()
        bl.addLayout(self._slot_grid)
        lay.addWidget(box)

        box, bl = group("APPOINTMENT SUMMARY")
        self._summ = QGridLayout()
        self._summ.setColumnStretch(1, 1)
        bl.addLayout(self._summ)
        lay.addWidget(box)
        lay.addStretch(1)

    # ── behaviour ─────────────────────────────────────────────────────────────
    def _on_dept_change(self):
        self._busy = True
        self.bv_doc.clear()
        self.bv_doc.addItems([d.name for d in self._docs_by_dept.get(self.bv_dept.currentText(), [])])
        self._busy = False
        self._changed()

    def _changed(self):
        if self._busy:
            return
        self._refresh_avail()
        self._refresh_summary()

    def _valid_date(self) -> bool:
        return Appointment.valid_date(self.bv_date.text().strip())

    def _refresh_avail(self):
        doc = self.bv_doc.currentText()
        self._avail_doc.setText(doc)
        self._avail_date.setText(self.bv_date.text())
        booked = {}
        if doc and self._valid_date():
            try:
                booked = self.db.slot_availability(self._doctor_ids[doc], self.bv_date.text().strip(),
                                                   self.bv_pid.text().strip().upper())
            except DatabaseError as exc:
                QMessageBox.critical(self, "Database Error", str(exc))
        while self._slot_grid.count():
            item = self._slot_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._slot_btns = {}
        selected = self.bv_time.currentText()
        for i, slot in enumerate(TIME_SLOTS):
            is_booked = booked.get(slot, False)
            is_sel = slot == selected
            bg = BTN_BLUE if is_sel else ("#d9534f" if is_booked else "#e9f5fb")
            fg = WHITE if (is_sel or is_booked) else TEXT_DARK
            b = QPushButton(slot)
            b.setEnabled(not is_booked)
            b.setCursor(Qt.CursorShape.ArrowCursor if is_booked else Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet(f"QPushButton {{ background:{bg}; color:{fg}; border:1px solid {INPUT_BD};"
                            " font-size:9pt; padding:6px; min-width:80px; }"
                            f"QPushButton:disabled {{ background:{bg}; color:{fg}; }}")
            b.clicked.connect(lambda _c=False, s=slot: self.bv_time.setCurrentText(s))
            r, c = divmod(i, 2)
            self._slot_grid.addWidget(b, r, c)
            self._slot_btns[slot] = b

    def _refresh_summary(self):
        while self._summ.count():
            item = self._summ.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        rows = (("Patient:", f"{self.bv_name.text()} ({self.bv_pid.text()})"),
                ("Doctor:", self.bv_doc.currentText()), ("Department:", self.bv_dept.currentText()),
                ("Date:", self.bv_date.text()), ("Time:", self.bv_time.currentText()),
                ("Type:", self.bv_type.currentText()), ("Reason:", self.bv_notes.text()))
        for r, (t, v) in enumerate(rows):
            self._summ.addWidget(right_label(t), r, 0)
            self._summ.addWidget(label(v, TEXT_DARK, 9, True), r, 1)

    @guarded
    def _lookup_patient(self):
        pid = self.bv_pid.text().strip().upper()
        p = self.db.get_patient(pid)
        if p:
            self.bv_pid.setText(pid)
            self.bv_name.setText(p.name)
            self.bv_phone.setText(p.phone)
            self._changed()
        else:
            QMessageBox.warning(self, "Not Found", f"Patient ID '{pid}' not found.")
            self.bv_name.clear()
            self.bv_phone.clear()

    @guarded
    def _book(self):
        pid = self.bv_pid.text().strip().upper()
        if not pid:
            raise ValidationError("Enter Patient ID.")
        p = self.db.get_patient(pid)
        if not p:
            raise ValidationError("Look up a valid patient first.")
        doc = self.bv_doc.currentText()
        appt = Appointment("", pid, p.name, doc, self.bv_dept.currentText(),
                           self.bv_date.text().strip(), self.bv_time.currentText(),
                           self.bv_type.currentText())
        appt.validate()
        if datetime.date.fromisoformat(appt.date) < datetime.date.today():
            raise ValidationError("Appointments cannot be booked in the past.")
        new_id = self.db.book_appointment(pid, self._doctor_ids[doc], self._type_ids[appt.type],
                                          appt.date, appt.time, self.bv_notes.text().strip())
        QMessageBox.information(self, "Success", f"Appointment {new_id} booked successfully!")
        self._reset()

    def _reset(self):
        self._busy = True
        for e in (self.bv_pid, self.bv_name, self.bv_phone, self.bv_notes):
            e.clear()
        self.bv_dept.setCurrentIndex(0)
        self.bv_type.setCurrentIndex(0)
        self.bv_date.setText(datetime.date.today().isoformat())
        self.bv_time.setCurrentIndex(0)
        self._busy = False
        self._on_dept_change()


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE — APPOINTMENT RECORDS
# ══════════════════════════════════════════════════════════════════════════════
class AppointmentRecordsPage(QWidget):

    HEADERS = ("Appointment ID", "Patient ID", "Full Name", "Doctor", "Date", "Time", "Status")
    DETAILS = (("Appointment ID:", "record_id"), ("Patient ID:", "patient_id"),
               ("Full Name:", "patient_name"), ("Doctor:", "doctor"),
               ("Department:", "dept"), ("Appointment Date:", "date"),
               ("Appointment Time:", "time"), ("Status:", "status"), ("Notes:", "notes"))

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.db = get_db()
        self._sel = None
        self._results = {}
        lay, _ = scroll_page(self)
        lay.addWidget(page_titlebar("appointment records icon.png", "APPOINTMENT RECORDS",
                                    "View and manage all booked appointments", "APPOINTMENT RECORDS"))
        lay.addWidget(self._build_filters())
        lay.addWidget(self._build_table())
        lay.addWidget(self._build_detail_area())
        self._do_search()

    def _build_filters(self) -> QWidget:
        wrap = white(QWidget(), "af")
        wl = QVBoxLayout(wrap)
        wl.setContentsMargins(18, 4, 18, 8)
        box, lay = group("Search Filters")
        wl.addWidget(box)
        r1, r2 = QHBoxLayout(), QHBoxLayout()
        self.av_by = combo(("Patient ID / Full Name", "Appointment ID"), width=180)
        self.av_kw = entry(width=240)
        r1.addWidget(label("Search By:")); r1.addWidget(self.av_by)
        r1.addSpacing(10); r1.addWidget(label("Keyword:")); r1.addWidget(self.av_kw)
        r1.addSpacing(10)
        r1.addWidget(make_button("Search", TEAL, load_icon("Search patient icon.png"), self._do_search, pady=5))
        r1.addWidget(make_button("Reset", GREY, load_icon("reseticon.png"), self._reset, pady=5))
        r1.addStretch(1)

        self.av_from, self.av_to = entry(width=100), entry(width=100)
        self.av_from.setPlaceholderText("YYYY-MM-DD")
        self.av_to.setPlaceholderText("YYYY-MM-DD")
        try:
            doctors = ["All"] + sorted(d.name for d in self.db.doctors())
        except DatabaseError:
            doctors = ["All"]
        if self.app.role == "doctor":          # only their own name
            doctors = [self.app.doctor or "(no doctor linked)"]
        self.av_doc = combo(doctors, width=150)
        self.av_status = combo(("All",) + STATUSES, width=110)
        r2.addWidget(label("Appointment Date:")); r2.addWidget(self.av_from)
        r2.addWidget(label("To:")); r2.addWidget(self.av_to)
        r2.addSpacing(10); r2.addWidget(label("Doctor:")); r2.addWidget(self.av_doc)
        r2.addSpacing(10); r2.addWidget(label("Status:")); r2.addWidget(self.av_status)
        r2.addStretch(1)
        lay.addLayout(r1)
        lay.addLayout(r2)
        return wrap

    def _build_table(self) -> QWidget:
        w = white(QWidget(), "at")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(18, 0, 18, 4)
        self.table = QTableWidget()
        setup_table(self.table, self.HEADERS, (110, 90, 160, 150, 100, 90, 100),
                    center=("Date", "Time", "Status"))
        self.table.setMinimumHeight(260)
        self.table.itemSelectionChanged.connect(self._on_select)
        lay.addWidget(self.table)
        self._count = label("Showing 0 entries", TEXT_MID, 8)
        lay.addWidget(self._count)
        return w

    def _build_detail_area(self) -> QWidget:
        w = white(QWidget(), "ad")
        h = QHBoxLayout(w)
        h.setContentsMargins(18, 6, 18, 18)

        box, bl = group("Appointment Details")
        g = QGridLayout()
        g.setColumnStretch(1, 1)
        g.setColumnStretch(3, 1)
        self._detail = {}
        for i, (text, key) in enumerate(self.DETAILS):
            r, c = divmod(i, 2)
            g.addWidget(right_label(text), r, c * 2)
            lbl = label("", TEXT_DARK, 9, True)
            if key == "status":
                lbl.setStyleSheet("background:#1787AE; color:white; font-size:8pt; font-weight:bold; padding:2px 8px;")
            self._detail[key] = lbl
            g.addWidget(lbl, r, c * 2 + 1, Qt.AlignmentFlag.AlignLeft)
        bl.addLayout(g)
        btns = QHBoxLayout()
        btns.addWidget(make_button("View Details", TEAL, load_icon("View Details icon.png"), self._view_details, pady=6))
        btns.addWidget(make_button("Edit Appointment", EDIT_ORANGE, load_icon("Edit Appointment icon.png"), self._edit, pady=6))
        btns.addWidget(make_button("Cancel Appointment", CANCEL_RED, load_icon("Cancel Appointment icon.png"), self._cancel_appt, pady=6))
        btns.addWidget(make_button("Mark as Completed", COMPLETE_GR, load_icon("Mark as completed icon.png"), self._mark_complete, pady=6))
        btns.addStretch(1)
        bl.addLayout(btns)
        h.addWidget(box, 2)

        box2, sl = group("Appointment Summary")
        sg = QGridLayout()
        sg.setColumnStretch(0, 1)
        self._summ = {}
        for i, (text, key) in enumerate((("Total Appointments", "total"), ("Booked", "booked"),
                                         ("Completed (Seen)", "completed"), ("Cancelled", "cancelled"))):
            sg.addWidget(label(text, TEXT_MID, 9), i, 0)
            self._summ[key] = label("0", TEXT_DARK, 10, True, Qt.AlignmentFlag.AlignRight)
            sg.addWidget(self._summ[key], i, 1)
        sg.setVerticalSpacing(8)
        sl.addLayout(sg)
        h.addSpacing(10)
        h.addWidget(box2, 1)
        return w

    # ── data ──────────────────────────────────────────────────────────────────
    @guarded
    def _do_search(self, keep_id=None):
        check_filter_dates(self.av_from.text().strip(), self.av_to.text().strip())
        # forget any previous selection so the buttons never act on a row that is no longer listed
        self._sel = None
        self.table.clearSelection()
        for lbl in self._detail.values():
            lbl.setText("")
        results = self.db.load_appointments(
            kw=self.av_kw.text().strip(), by=self.av_by.currentText(),
            doctor=self.av_doc.currentText(), status=self.av_status.currentText(),
            date_from=self.av_from.text().strip(), date_to=self.av_to.text().strip())
        self._results = {a.record_id: a for a in results}
        fill_table(self.table, [a.to_row() for a in results])
        self._count.setText(f"Showing {1 if results else 0} to {len(results)} of {len(results)} entries")
        summary = self.db.appointment_summary()
        if self.app.role == "doctor":
            mine = [a.status for a in self.db.load_appointments(doctor=self.av_doc.currentText())]
            summary = {"total": len(mine), "booked": mine.count("Booked"),
                       "completed": mine.count("Completed"), "cancelled": mine.count("Cancelled")}
        for key, lbl in self._summ.items():
            lbl.setText(str(summary[key]))
        if keep_id and keep_id in self._results:
            for r in range(self.table.rowCount()):
                if self.table.item(r, 0).text() == keep_id:
                    self.table.selectRow(r)
                    break

    def _on_select(self):
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return
        a = self._results.get(self.table.item(rows[0].row(), 0).text())
        if not a:
            return
        self._sel = a
        for key, lbl in self._detail.items():
            lbl.setText(str(getattr(a, key)))
        color = STATUS_COLORS.get(a.status, TEAL)
        self._detail["status"].setStyleSheet(
            f"background:{color}; color:white; font-size:8pt; font-weight:bold; padding:2px 8px;")

    def _need_selection(self, title) -> bool:
        if self._sel is None:
            QMessageBox.information(self, title, "Select an appointment first.")
            return False
        return True

    def _view_details(self):
        if self._need_selection("View Details"):
            QMessageBox.information(self, "Appointment Details", self._sel.describe())

    def _edit(self):
        if not self._need_selection("Edit"):
            return
        if not self._sel.can_edit():
            QMessageBox.warning(self, "Edit", "Cannot edit a cancelled appointment.")
            return
        dlg = EditAppointmentDialog(self, self._sel, self.db)
        if self.app.role == "staff" and self._sel.status != "Completed":
            dlg.f_status.removeItem(dlg.f_status.findText("Completed"))
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._do_search(keep_id=self._sel.record_id)

    @guarded
    def _cancel_appt(self):
        if not self._need_selection("Cancel"):
            return
        a = self._sel
        if a.status == "Cancelled":
            QMessageBox.information(self, "Cancel", "Already cancelled.")
            return
        if QMessageBox.question(self, "Cancel Appointment",
                                f"Cancel appointment {a.record_id} for {a.patient_name}?") \
                == QMessageBox.StandardButton.Yes:
            self.db.cancel_appointment(a.record_id)
            self._do_search(keep_id=a.record_id)

    @guarded
    def _mark_complete(self):
        if not self._need_selection("Mark Complete"):
            return
        a = self._sel
        if a.status == "Completed":
            QMessageBox.information(self, "Mark Complete", "Already completed.")
            return
        if a.status == "Cancelled":
            QMessageBox.warning(self, "Mark Complete", "Cannot complete a cancelled appointment.")
            return
        self.db.complete_appointment(a.record_id)
        self._do_search(keep_id=a.record_id)

    def _reset(self):
        for e in (self.av_kw, self.av_from, self.av_to):
            e.clear()
        self.av_by.setCurrentIndex(0)
        self.av_doc.setCurrentIndex(0)
        self.av_status.setCurrentIndex(0)
        self._do_search()


# ── Edit Appointment dialog ───────────────────────────────────────────────────
class EditAppointmentDialog(QDialog):

    def __init__(self, parent, appt: Appointment, db):
        super().__init__(parent)
        self.appt, self.db = appt, db
        self.setWindowTitle(f"Edit Appointment — {appt.record_id}")
        self.setFixedSize(480, 420)
        self.setStyleSheet(f"QDialog {{ background:{WHITE}; }}")
        self._doctor_ids = {d.name: d.doctor_id for d in db.doctors()}
        self._type_ids = db.appointment_types()

        lay = QVBoxLayout(self)
        lay.addWidget(label(f"Edit Appointment {appt.record_id}", TEAL, 12, True, Qt.AlignmentFlag.AlignHCenter))
        g = QGridLayout()
        g.setColumnStretch(1, 1)
        g.setVerticalSpacing(10)
        self.f_doc = combo(self._doctor_ids, appt.doctor)
        self.f_date = entry(text=appt.date)
        self.f_time = combo(TIME_SLOTS, appt.time)
        self.f_type = combo(self._type_ids, appt.type)
        self.f_status = combo(STATUSES, appt.status)
        self.f_notes = entry(text=appt.notes)
        for r, (t, w) in enumerate((("Doctor:", self.f_doc), ("Date:", self.f_date),
                                    ("Time:", self.f_time), ("Type:", self.f_type),
                                    ("Status:", self.f_status), ("Notes:", self.f_notes))):
            g.addWidget(right_label(t), r, 0)
            g.addWidget(w, r, 1)
        lay.addLayout(g)
        btns = QHBoxLayout()
        btns.addStretch(1)
        btns.addWidget(make_button("Save", SAVE_DARK, None, self._save))
        btns.addWidget(make_button("Cancel", GREY, None, self.reject))
        btns.addStretch(1)
        lay.addLayout(btns)

    def _save(self):
        try:
            date = self.f_date.text().strip()
            if not Appointment.valid_date(date):
                raise ValidationError("Date must be in YYYY-MM-DD format.")
            self.db.update_appointment(self.appt.record_id, self._doctor_ids[self.f_doc.currentText()],
                                       self._type_ids[self.f_type.currentText()], date,
                                       self.f_time.currentText(), self.f_status.currentText(),
                                       self.f_notes.text().strip())
        except ValidationError as exc:
            QMessageBox.warning(self, "Validation", str(exc))
            return
        except DatabaseError as exc:
            QMessageBox.critical(self, "Conflict" if "already has" in str(exc) else "Database Error", str(exc))
            return
        self.accept()


# ── Stand-alone entry point (testing without login) ───────────────────────────
if __name__ == "__main__":
    from login_page import main      # no way in without logging in
    main()
