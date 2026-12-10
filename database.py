"""
AuraClinic - PostgreSQL access layer (psycopg2).

Connection settings come from environment variables or a ".env" file next to
this script (see .env.example):
    AURA_DB_HOST  AURA_DB_PORT  AURA_DB_NAME  AURA_DB_USER  AURA_DB_PASSWORD

Every write runs in a transaction: it is committed when the block succeeds and
rolled back automatically if anything raises.
"""
from __future__ import annotations

import datetime
import os
from contextlib import contextmanager

import psycopg2
import psycopg2.extras
from psycopg2 import errors

from models import (Appointment, AppointmentRegistry, Doctor, Patient, PatientRegistry)


def _like(text: str) -> str:
    """Contains-pattern for LIKE where a typed % or _ (or backslash) is matched literally."""
    escaped = text.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


class DatabaseError(Exception):
    """A database problem, already phrased so it can be shown to the user."""


def _load_env_file() -> None:
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _friendly(exc: psycopg2.Error) -> str:
    """Turn a psycopg2 error into a sentence for the user."""
    if isinstance(exc, errors.UniqueViolation):
        name = getattr(exc.diag, "constraint_name", "") or ""
        if name == "ux_appt_doctor_slot":
            return "That doctor already has an appointment at this date and time."
        if name == "ux_appt_patient_slot":
            return "This patient already has an appointment at this date and time."
        return "A record with the same unique value already exists."
    if isinstance(exc, errors.ForeignKeyViolation):
        return "This record is linked to other records and cannot be changed that way."
    if isinstance(exc, errors.CheckViolation):
        return f"Invalid value rejected by the database ({exc.diag.constraint_name})."
    msg = getattr(exc.diag, "message_primary", None)
    return msg or str(exc).strip().splitlines()[0]


class Database:
    """Thin wrapper around one psycopg2 connection."""

    def __init__(self):
        _load_env_file()
        self._conn = None
        self.patients = PatientRegistry()          # in-memory caches (dict based)
        self.appointments = AppointmentRegistry()

    # ── connection ────────────────────────────────────────────────────────────
    def connect(self) -> None:
        if self._conn and not self._conn.closed:
            return
        try:
            self._conn = psycopg2.connect(
                host=os.environ.get("AURA_DB_HOST", "localhost"),
                port=os.environ.get("AURA_DB_PORT", "5432"),
                dbname=os.environ.get("AURA_DB_NAME", "auraclinic"),
                user=os.environ.get("AURA_DB_USER", "aura_app"),
                password=os.environ.get("AURA_DB_PASSWORD", ""),
                connect_timeout=5,
            )
        except psycopg2.Error as exc:
            raise DatabaseError(
                "Could not connect to the PostgreSQL database 'auraclinic'.\n\n"
                "Check that PostgreSQL is running, that database/setup_all.sql has been "
                "run, and that the settings in your .env file are correct.\n\n"
                f"Details: {_friendly(exc)}") from exc

    def close(self) -> None:
        if self._conn and not self._conn.closed:
            self._conn.close()

    @contextmanager
    def _cursor(self):
        """Transaction scope: COMMIT on success, ROLLBACK on any error."""
        self.connect()
        try:
            with self._conn:                                   # commit / rollback
                with self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                    yield cur
        except psycopg2.Error as exc:
            raise DatabaseError(_friendly(exc)) from exc

    def _all(self, sql, params=None) -> list[dict]:
        with self._cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()

    def _one(self, sql, params=None):
        rows = self._all(sql, params)
        return rows[0] if rows else None

    # ── login ─────────────────────────────────────────────────────────────────
    def authenticate(self, username: str, password: str):
        """Returns {'username','role'} or None (uses fn_authenticate in PostgreSQL)."""
        return self._one("SELECT username, role, doctor FROM fn_authenticate(%s, %s)",
                         (username, password))

    # ── lookups ───────────────────────────────────────────────────────────────
    def doctors(self) -> list[Doctor]:
        rows = self._all("""SELECT d.doctor_id, d.full_name, dep.department_name
                            FROM doctors d JOIN departments dep USING (department_id)
                            ORDER BY dep.department_name, d.full_name""")
        return [Doctor(r["doctor_id"], r["full_name"], r["department_name"]) for r in rows]

    def doctors_by_department(self) -> dict[str, list[Doctor]]:
        result: dict[str, list[Doctor]] = {}
        for d in self.doctors():
            result.setdefault(d.department, []).append(d)
        return result

    def appointment_types(self) -> dict[str, int]:
        return {r["type_name"]: r["type_id"]
                for r in self._all("SELECT type_id, type_name FROM appointment_types ORDER BY type_id")}

    # ── patients ──────────────────────────────────────────────────────────────
    def peek_next_patient_id(self) -> str:
        r = self._one("SELECT CASE WHEN is_called THEN last_value + 1 ELSE last_value END AS n "
                      "FROM patient_seq")
        return f"P{r['n']}"

    def load_patients(self, name="", pid_kw="", by="Patient ID", phone="", gender="All",
                      blood="All", date_from="", date_to="") -> list[Patient]:
        where, args = [], []
        if pid_kw:
            if by == "Patient ID":
                where.append("lower(patient_id) LIKE %s")
            else:
                where.append("lower(full_name) LIKE %s")
            args.append(_like(pid_kw))
        if name:
            where.append("lower(full_name) LIKE %s"); args.append(_like(name))
        if phone:
            where.append("phone LIKE %s"); args.append(_like(phone))
        if gender != "All":
            where.append("gender = %s"); args.append(gender)
        if blood != "All":
            where.append("blood_group = %s"); args.append(blood)
        if date_from:
            where.append("registered_date >= %s"); args.append(date_from)
        if date_to:
            where.append("registered_date <= %s"); args.append(date_to)
        sql = "SELECT * FROM v_patients"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY patient_id"
        return [Patient.from_row(r) for r in self._all(sql, args)]

    def refresh_patients(self) -> list[Patient]:
        items = self.load_patients()
        self.patients.replace_all(items)
        return items

    def get_patient(self, patient_id: str):
        row = self._one("SELECT * FROM v_patients WHERE patient_id = %s", (patient_id,))
        return Patient.from_row(row) if row else None

    def add_patient(self, p: Patient) -> str:
        with self._cursor() as cur:
            cur.execute("""INSERT INTO patients (full_name, age, gender, phone, email, address,
                                                 blood_group, medical_condition, registered_date)
                           VALUES (%(full_name)s, %(age)s, %(gender)s, %(phone)s, %(email)s,
                                   %(address)s, %(blood_group)s, %(medical_condition)s,
                                   %(registered_date)s)
                           RETURNING patient_id""", p.to_params())
            return cur.fetchone()["patient_id"]

    def update_patient(self, patient_id: str, p: Patient) -> None:
        params = p.to_params() | {"pid": patient_id}
        with self._cursor() as cur:
            cur.execute("""UPDATE patients SET full_name=%(full_name)s, age=%(age)s,
                               gender=%(gender)s, phone=%(phone)s, email=%(email)s,
                               address=%(address)s, blood_group=%(blood_group)s,
                               medical_condition=%(medical_condition)s,
                               registered_date=%(registered_date)s
                           WHERE patient_id=%(pid)s""", params)
            if cur.rowcount == 0:
                raise DatabaseError(f"Patient {patient_id} no longer exists.")

    def active_appointments(self, patient_id: str) -> int:
        return self._one("SELECT fn_active_appointments(%s) AS n", (patient_id,))["n"]

    def delete_patient(self, patient_id: str) -> None:
        with self._cursor() as cur:
            cur.execute("DELETE FROM patients WHERE patient_id = %s", (patient_id,))

    # ── appointments ──────────────────────────────────────────────────────────
    def load_appointments(self, kw="", by="Patient ID / Full Name", doctor="All",
                          status="All", date_from="", date_to="") -> list[Appointment]:
        where, args = [], []
        if kw:
            if by == "Appointment ID":
                where.append("lower(appointment_id) LIKE %s"); args.append(_like(kw))
            else:
                where.append("(lower(patient_id) LIKE %s OR lower(patient_name) LIKE %s)")
                args += [_like(kw)] * 2
        if doctor != "All":
            where.append("doctor = %s"); args.append(doctor)
        if status != "All":
            where.append("status = %s"); args.append(status)
        if date_from:
            where.append("appt_date >= %s"); args.append(date_from)
        if date_to:
            where.append("appt_date <= %s"); args.append(date_to)
        sql = "SELECT * FROM v_appointment_records"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY appointment_id"
        return [Appointment.from_row(r) for r in self._all(sql, args)]

    def refresh_appointments(self) -> list[Appointment]:
        items = self.load_appointments()
        self.appointments.replace_all(items)
        return items

    def appointment_summary(self) -> dict:
        return dict(self._one("SELECT * FROM v_appointment_summary"))

    def slot_availability(self, doctor_id: int, date: str, patient_id: str | None = None) -> dict:
        """label -> is_booked for every clinic time slot."""
        rows = self._all("SELECT slot_label, is_booked FROM fn_slot_availability(%s, %s, %s)",
                         (doctor_id, date, patient_id or None))
        return {r["slot_label"]: r["is_booked"] for r in rows}

    def book_appointment(self, patient_id, doctor_id, type_id, date, time_label, notes) -> str:
        t = Appointment.time_to_24h(time_label)
        return self._one("SELECT fn_book_appointment(%s,%s,%s,%s,%s,%s) AS id",
                         (patient_id, doctor_id, type_id, date, t, notes))["id"]

    def update_appointment(self, appt_id, doctor_id, type_id, date, time_label, status, notes) -> None:
        """Edit an appointment.  A status change goes through the stored procedures."""
        t = Appointment.time_to_24h(time_label)
        with self._cursor() as cur:
            cur.execute("SELECT status FROM appointments WHERE appointment_id=%s FOR UPDATE",
                        (appt_id,))
            row = cur.fetchone()
            if not row:
                raise DatabaseError(f"Appointment {appt_id} not found.")
            cur.execute("""UPDATE appointments SET doctor_id=%s, type_id=%s, appt_date=%s,
                                  appt_time=%s, notes=%s WHERE appointment_id=%s""",
                        (doctor_id, type_id, date, t, notes, appt_id))
            if status != row["status"]:
                proc = {"Cancelled": "sp_cancel_appointment",
                        "Completed": "sp_complete_appointment"}.get(status)
                if proc is None:
                    raise DatabaseError("An appointment cannot go back to 'Booked'.")
                cur.execute(f"CALL {proc}(%s)", (appt_id,))

    def cancel_appointment(self, appt_id: str) -> None:
        with self._cursor() as cur:
            cur.execute("CALL sp_cancel_appointment(%s)", (appt_id,))

    def complete_appointment(self, appt_id: str) -> None:
        with self._cursor() as cur:
            cur.execute("CALL sp_complete_appointment(%s)", (appt_id,))


_db: Database | None = None


def get_db() -> Database:
    """Single shared Database object for the whole application."""
    global _db
    if _db is None:
        _db = Database()
    return _db
