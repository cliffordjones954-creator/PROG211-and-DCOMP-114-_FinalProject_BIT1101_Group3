"""Who can do what, and the admin-only Users page."""
from PyQt6.QtWidgets import (QComboBox, QHBoxLayout, QLineEdit, QMessageBox,
                             QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from database import DatabaseError, get_db
from theme import BTN_BLUE, SAVE_DARK, GREY, make_button, page_titlebar

PAGES = {"admin":  ("register", "book", "appointments", "search", "users"),
         "doctor": ("appointments",),
         "nurse":  ("register", "appointments", "search"),
         "staff":  ("register", "book", "appointments", "search")}

# buttons removed from the screen for each role
HIDDEN = {"admin":  (),
          "doctor": ("Edit Appointment", "Cancel Appointment"),
          "nurse":  ("Delete", "Edit Appointment", "Cancel Appointment", "Mark as Completed"),
          "staff":  ("Delete", "Mark as Completed")}


class UsersPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app, self.db = app, get_db()
        lay = QVBoxLayout(self)
        lay.addWidget(page_titlebar("Search patient icon.png", "USER ACCOUNTS",
                                    "Create and disable logins", "USERS"))
        row = QHBoxLayout()
        self.name, self.pwd = QLineEdit(), QLineEdit()
        self.name.setPlaceholderText("Username")
        self.pwd.setPlaceholderText("Password (6+ characters)")
        self.pwd.setEchoMode(QLineEdit.EchoMode.Password)
        self.role, self.doc = QComboBox(), QComboBox()
        self.role.addItems(PAGES)
        self.role.setCurrentText("staff")
        self.doc.addItem("No doctor", None)
        for d in self.db.doctors():
            self.doc.addItem(d.name, d.doctor_id)
        for w in (self.name, self.pwd, self.role, self.doc):
            row.addWidget(w)
        row.addWidget(make_button("Add User", SAVE_DARK, None, self._add))
        row.addWidget(make_button("Enable / Disable", GREY, None, self._toggle))
        lay.addLayout(row)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(("Username", "Role", "Doctor", "Active"))
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        lay.addWidget(self.table, 1)
        self._load()

    def _load(self):
        rows = self.db._all("SELECT * FROM fn_list_users()")
        self.table.setRowCount(len(rows))
        for r, u in enumerate(rows):
            values = (u["username"], u["role"], u["doctor"] or "", "Yes" if u["is_active"] else "No")
            for c, v in enumerate(values):
                self.table.setItem(r, c, QTableWidgetItem(v))

    def _run(self, sql, args):
        try:
            self.db._all(sql, args)
            self._load()
        except DatabaseError as exc:
            QMessageBox.warning(self, "Users", str(exc))

    def _add(self):
        name, pwd, role = self.name.text().strip(), self.pwd.text(), self.role.currentText()
        doctor = self.doc.currentData() if role == "doctor" else None
        if not name or len(pwd) < 6 or (role == "doctor" and doctor is None):
            QMessageBox.warning(self, "Users", "Enter a username, a password of 6+ characters, "
                                "and pick a doctor for doctor accounts.")
            return
        self._run("SELECT fn_create_user(%s, %s, %s, %s)", (name, pwd, role, doctor))
        self.name.clear()
        self.pwd.clear()

    def _toggle(self):
        item = self.table.item(self.table.currentRow(), 0)
        if item is None or item.text() == self.app.username.lower():
            QMessageBox.information(self, "Users", "Select another user's row first.")
            return
        self._run("SELECT fn_toggle_user(%s)", (item.text(),))
