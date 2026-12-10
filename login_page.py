"""
AuraClinic Login Page - PyQt6
Credentials are checked inside PostgreSQL (fn_authenticate, bcrypt hashes).
After a successful login the main window (register_patient.py) opens.

Run:  python login_page.py
Left panel image: 'Login page1.png' (same folder).
"""
import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit,
                             QMessageBox, QPushButton, QVBoxLayout, QWidget)

from database import DatabaseError, get_db
from theme import (APP_STYLESHEET, BTN_BLUE, BTN_HOVER, INPUT_BD, TEAL, TEXT_DARK, WHITE)

LEFT_BG = "#daeef6"
WIN_W, WIN_H = 1100, 700
SPLIT_RATIO = 530 / 1100
PNG_W, CROP_AT = 1440, 880          # crop the artwork exactly like the original
PNG_NAME = "Login page1.png"


class LeftPanel(QLabel):
    """Illustration cropped from 'Login page1.png' and stretched to the panel."""

    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background:{LEFT_BG};")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), PNG_NAME)
        self._pix = None
        if os.path.exists(path):
            pix = QPixmap(path)
            if not pix.isNull():
                crop_px = int(pix.width() * CROP_AT / PNG_W)
                self._pix = pix.copy(0, 0, crop_px, pix.height())
        if self._pix is None:
            self.setText("AuraClinic")
            self.setStyleSheet(f"background:{LEFT_BG}; color:{TEAL}; font-size:32pt; font-weight:bold;")
        self.setMinimumWidth(200)

    def resizeEvent(self, event):
        if self._pix is not None:
            self.setPixmap(self._pix.scaled(self.width(), self.height(),
                                            Qt.AspectRatioMode.IgnoreAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        super().resizeEvent(event)


class AuraClinicLogin(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AuraClinic — Login")
        self.resize(WIN_W, WIN_H)
        self.setMinimumSize(760, 560)
        self.setStyleSheet(f"AuraClinicLogin {{ background:{TEAL}; }}")
        self._dashboard = None

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(LeftPanel(), 530)
        root.addWidget(self._build_right(), 570)

    # ── right-hand login form ────────────────────────────────────────────────
    def _build_right(self) -> QWidget:
        pnl = QWidget()
        pnl.setStyleSheet(f"background:{TEAL};")
        outer = QVBoxLayout(pnl)
        outer.setContentsMargins(44, 0, 44, 0)
        outer.addStretch(1)

        title = QLabel("Log In")
        title.setStyleSheet(f"color:{WHITE}; font-size:28pt; font-weight:bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        outer.addWidget(title)
        outer.addSpacing(22)

        outer.addWidget(self._caption("Username*"))
        outer.addSpacing(5)
        self.u_entry = self._plain_edit("Enter Your Username")
        outer.addWidget(self._boxed(self.u_entry))
        outer.addSpacing(16)

        outer.addWidget(self._caption("Password*"))
        outer.addSpacing(5)
        self.p_entry = self._plain_edit("Enter Your Password")
        self.p_entry.setEchoMode(QLineEdit.EchoMode.Password)
        eye = QPushButton("👁")
        eye.setCursor(Qt.CursorShape.PointingHandCursor)
        eye.setFlat(True)
        eye.setStyleSheet("border:none; background:transparent; color:#999; font-size:10pt; padding:0 6px;")
        eye.clicked.connect(self._toggle_password)
        outer.addWidget(self._boxed(self.p_entry, eye))
        outer.addSpacing(6)

        forgot = QLabel("<a href='#' style='color:#c8eaf5;'>Forget Password?</a>")
        forgot.setAlignment(Qt.AlignmentFlag.AlignRight)
        forgot.setCursor(Qt.CursorShape.PointingHandCursor)
        forgot.linkActivated.connect(lambda _: QMessageBox.information(
            self, "Forget Password",
            "Please contact your system administrator to reset your password."))
        outer.addWidget(forgot)
        outer.addSpacing(22)

        self.btn = QPushButton("Login")
        self.btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn.setStyleSheet(
            f"QPushButton {{ background:{BTN_BLUE}; color:{WHITE}; border:none;"
            f" font-size:12pt; font-weight:bold; padding:12px; }}"
            f"QPushButton:hover {{ background:{BTN_HOVER}; }}")
        self.btn.clicked.connect(self._login)
        outer.addWidget(self.btn)
        outer.addSpacing(20)

        reg = QLabel(f"<span style='color:{WHITE};'>Don't have an account?&nbsp;&nbsp;</span>"
                     f"<a href='#' style='color:{WHITE}; font-weight:bold;'>Register Now</a>")
        reg.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        reg.linkActivated.connect(lambda _: QMessageBox.information(
            self, "Register", "Please contact your system administrator\nto create an account."))
        outer.addWidget(reg)
        outer.addStretch(1)

        self.u_entry.returnPressed.connect(self._login)
        self.p_entry.returnPressed.connect(self._login)
        return pnl

    @staticmethod
    def _caption(text) -> QLabel:
        l = QLabel(text)
        l.setStyleSheet(f"color:{WHITE}; font-size:11pt; font-weight:bold;")
        return l

    @staticmethod
    def _plain_edit(placeholder) -> QLineEdit:
        e = QLineEdit()
        e.setPlaceholderText(placeholder)
        e.setStyleSheet(f"QLineEdit {{ border:none; background:{WHITE}; color:{TEXT_DARK};"
                        " font-size:11pt; padding:9px 12px; }")
        return e

    @staticmethod
    def _boxed(*widgets) -> QFrame:
        box = QFrame()
        box.setObjectName("box")
        box.setStyleSheet(f"QFrame#box {{ background:{WHITE}; border:1px solid {INPUT_BD}; }}")
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        for i, w in enumerate(widgets):
            lay.addWidget(w, 1 if i == 0 else 0)
        return box

    def _toggle_password(self):
        hidden = self.p_entry.echoMode() == QLineEdit.EchoMode.Password
        self.p_entry.setEchoMode(QLineEdit.EchoMode.Normal if hidden else QLineEdit.EchoMode.Password)

    # ── login logic ───────────────────────────────────────────────────────────
    def _login(self):
        user = self.u_entry.text().strip()
        pwd = self.p_entry.text()
        if not user:
            QMessageBox.warning(self, "Validation", "Please enter your username.")
            return
        if not pwd:
            QMessageBox.warning(self, "Validation", "Please enter your password.")
            return
        try:
            account = get_db().authenticate(user, pwd)
        except DatabaseError as exc:
            QMessageBox.critical(self, "Database Error", str(exc))
            return
        if account:
            self._open_dashboard(account)
        else:
            QMessageBox.critical(self, "Login Failed",
                                 "Incorrect username or password.\nPlease try again.")
            self.p_entry.clear()

    def _open_dashboard(self, account: dict):
        from register_patient import RegisterPatientApp   # imported here: avoids a circular import
        self.u_entry.clear()
        self.p_entry.clear()
        self._dashboard = RegisterPatientApp(self, username=account["username"].capitalize(),
                                             role=account["role"], doctor=account["doctor"])
        self._dashboard.show()
        self.hide()


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLESHEET)
    win = AuraClinicLogin()
    win.show()
    code = app.exec()
    get_db().close()
    sys.exit(code)


if __name__ == "__main__":
    main()
