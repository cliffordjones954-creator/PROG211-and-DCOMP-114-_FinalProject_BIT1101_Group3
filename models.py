"""
AuraClinic - domain model (OOP 1 requirements, lectures 1-9)

Concepts demonstrated in this file
  * Classes & objects ........ Patient, Doctor, Appointment, registries
  * Instance / class / static  Patient.describe(), Patient.from_row(), Patient.valid_phone()
  * Data structures .......... dict registries (PatientRegistry, AppointmentRegistry),
                               lists for results, tuples for immutable constants / rows
  * Encapsulation ............ private "__" attributes + @property getters/setters
  * Inheritance .............. single:    Patient(Person)   Doctor(Person)
                               multiple:  Patient(Person, AuditMixin)
                               hierarchical: Person -> Patient / Doctor
  * Polymorphism / interfaces  abstract base class Record (ABC) with abstract
                               validate(), to_row(), describe() overridden per subclass;
                               super() used in every constructor
"""
from __future__ import annotations

import datetime
import re
from abc import ABC, abstractmethod

# --- Immutable reference data (tuples = extra-credit requirement) -------------
BLOOD_GROUPS = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")
GENDERS      = ("Male", "Female", "Other")
STATUSES     = ("Booked", "Completed", "Cancelled")
APPT_TYPES   = ("Consultation", "Follow-up", "Routine Check-up", "Emergency", "Specialist Referral")
TIME_SLOTS   = ("08:00 AM", "08:30 AM", "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM",
                "11:00 AM", "11:30 AM", "12:00 PM", "01:00 PM", "02:00 PM", "03:00 PM",
                "04:00 PM", "04:30 PM")


class ValidationError(ValueError):
    """Raised when an object is given data that breaks a business rule."""


# ══════════════════════════════════════════════════════════════════════════════
#  INTERFACE / ABSTRACT BASE CLASS
# ══════════════════════════════════════════════════════════════════════════════
class Record(ABC):
    """Anything that can be stored in the database and shown in a GUI table."""

    _created = 0          # class attribute shared by every subclass

    def __init__(self, record_id: str):
        self.__record_id = record_id          # private
        Record._created += 1

    # encapsulated read-only identifier
    @property
    def record_id(self) -> str:
        return self.__record_id

    @abstractmethod
    def validate(self) -> None:
        """Raise ValidationError if the object is not storable."""

    @abstractmethod
    def to_row(self) -> tuple:
        """Immutable tuple used to fill a GUI table row."""

    @abstractmethod
    def describe(self) -> str:
        """Human readable multi-line description."""

    @classmethod
    def objects_created(cls) -> int:
        return Record._created

    @staticmethod
    def valid_date(text: str) -> bool:
        try:
            datetime.date.fromisoformat(text)
            return True
        except (TypeError, ValueError):
            return False


class AuditMixin:
    """Second parent class (multiple inheritance): remembers who last changed an object."""

    _modified_by = None
    _modified_at = None

    def touch(self, username: str) -> None:
        self._modified_by = username
        self._modified_at = datetime.datetime.now()

    @property
    def last_modified(self) -> str:
        if not self._modified_by:
            return "never modified in this session"
        return f"{self._modified_by} at {self._modified_at:%Y-%m-%d %H:%M}"


# ══════════════════════════════════════════════════════════════════════════════
#  PEOPLE   (single / hierarchical inheritance)
# ══════════════════════════════════════════════════════════════════════════════
class Person(Record):
    """Base class for humans in the system.  Attributes are private; access is
    through validated properties (encapsulation)."""

    def __init__(self, person_id: str, name: str, phone: str = "", email: str = ""):
        super().__init__(person_id)
        self.__name = ""
        self.__phone = ""
        self.__email = ""
        self.name = name          # goes through the setters below
        self.phone = phone
        self.email = email

    # -- name
    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        value = re.sub(r"\s+", " ", (value or "").strip())
        if len(value) < 2:
            raise ValidationError("Full Name is required.")
        self.__name = value

    # -- phone
    @property
    def phone(self) -> str:
        return self.__phone

    @phone.setter
    def phone(self, value: str) -> None:
        value = (value or "").strip()
        if value and not Person.valid_phone(value):
            raise ValidationError("Phone Number may only contain digits, + ( ) - and spaces (6-20 characters).")
        self.__phone = value

    # -- email
    @property
    def email(self) -> str:
        return self.__email

    @email.setter
    def email(self, value: str) -> None:
        value = (value or "").strip().lower()
        if value and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValidationError("E-mail address is not valid.")
        self.__email = value

    @staticmethod
    def valid_phone(text: str) -> bool:
        return re.fullmatch(r"[0-9+() \-]{6,20}", text or "") is not None

    def validate(self) -> None:
        if not self.phone:
            raise ValidationError("Phone Number is required.")

    def describe(self) -> str:                      # overridden by subclasses
        return f"{self.name} ({self.record_id})"


class Patient(Person, AuditMixin):
    """A registered patient.  Inherits Person (name/phone/e-mail) and AuditMixin."""

    def __init__(self, patient_id: str, name: str, age: int, gender: str, phone: str,
                 email: str = "", address: str = "", blood: str = "",
                 condition: str = "None", reg_date: str | None = None):
        super().__init__(patient_id, name, phone, email)
        self.__age = 0
        self.__gender = "Male"
        self.__blood = ""
        self.age = age
        self.gender = gender
        self.blood = blood
        self.address = (address or "").strip()
        self.condition = (condition or "").strip() or "None"
        self.reg_date = reg_date or datetime.date.today().isoformat()

    @property
    def age(self) -> int:
        return self.__age

    @age.setter
    def age(self, value) -> None:
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValidationError("Age must be a number.") from None
        if not 0 <= value <= 120:
            raise ValidationError("Age must be between 0 and 120.")
        self.__age = value

    @property
    def gender(self) -> str:
        return self.__gender

    @gender.setter
    def gender(self, value: str) -> None:
        if value not in GENDERS:
            raise ValidationError("Gender must be Male, Female or Other.")
        self.__gender = value

    @property
    def blood(self) -> str:
        return self.__blood

    @blood.setter
    def blood(self, value: str) -> None:
        if value and value not in BLOOD_GROUPS:
            raise ValidationError("Unknown blood group.")
        self.__blood = value or ""

    # -- instance method
    def is_minor(self) -> bool:
        return self.age < 18

    # -- polymorphic overrides (super() extends the parent behaviour)
    def validate(self) -> None:
        super().validate()
        if not Record.valid_date(self.reg_date):
            raise ValidationError("Date Registered must be YYYY-MM-DD.")

    def to_row(self) -> tuple:
        return (self.record_id, self.name, self.age, self.gender, self.phone,
                self.blood, self.reg_date, self.email)

    def describe(self) -> str:
        return (f"{super().describe()} | {self.age} yrs, {self.gender} | "
                f"Blood {self.blood or 'n/a'} | Condition: {self.condition}")

    # -- class method: alternative constructor from a database row (dict)
    @classmethod
    def from_row(cls, row: dict) -> "Patient":
        return cls(row["patient_id"], row["full_name"], row["age"], row["gender"],
                   row["phone"], row.get("email") or "", row.get("address") or "",
                   row.get("blood_group") or "", row.get("medical_condition") or "None",
                   str(row["registered_date"]))

    def to_params(self) -> dict:
        return {"full_name": self.name, "age": self.age, "gender": self.gender,
                "phone": self.phone, "email": self.email, "address": self.address,
                "blood_group": self.blood or None, "medical_condition": self.condition,
                "registered_date": self.reg_date}


class Doctor(Person):
    """A doctor works in exactly one department."""

    def __init__(self, doctor_id: int, name: str, department: str):
        super().__init__(f"D{doctor_id}", name)
        self.doctor_id = doctor_id
        self.department = department

    def validate(self) -> None:           # a doctor needs no phone number here
        if not self.department:
            raise ValidationError("A doctor must belong to a department.")

    def to_row(self) -> tuple:
        return (self.record_id, self.name, self.department)

    def describe(self) -> str:
        return f"{self.name} - {self.department}"


# ══════════════════════════════════════════════════════════════════════════════
#  APPOINTMENT
# ══════════════════════════════════════════════════════════════════════════════
class Appointment(Record):
    def __init__(self, appt_id: str, patient_id: str, patient_name: str, doctor: str,
                 dept: str, date: str, time: str, appt_type: str,
                 status: str = "Booked", notes: str = ""):
        super().__init__(appt_id)
        self.patient_id = patient_id
        self.patient_name = patient_name
        self.doctor = doctor
        self.dept = dept
        self.date = date
        self.time = time
        self.type = appt_type
        self.__status = "Booked"
        self.status = status
        self.notes = notes or ""

    @property
    def status(self) -> str:
        return self.__status

    @status.setter
    def status(self, value: str) -> None:
        if value not in STATUSES:
            raise ValidationError("Status must be Booked, Completed or Cancelled.")
        self.__status = value

    def can_edit(self) -> bool:
        return self.status != "Cancelled"

    def can_complete(self) -> bool:
        return self.status == "Booked"

    def can_cancel(self) -> bool:
        return self.status == "Booked"

    def validate(self) -> None:
        if not self.patient_id:
            raise ValidationError("Enter Patient ID.")
        if not self.doctor:
            raise ValidationError("Select a doctor.")
        if not self.date:
            raise ValidationError("Enter appointment date.")
        if not Record.valid_date(self.date):
            raise ValidationError("Date must be in YYYY-MM-DD format.")
        if self.time not in TIME_SLOTS:
            raise ValidationError("Select an appointment time.")

    def to_row(self) -> tuple:
        return (self.record_id, self.patient_id, self.patient_name,
                self.doctor, self.date, self.time, self.status)

    def describe(self) -> str:
        return "\n".join([f"Appointment ID : {self.record_id}",
                          f"Patient ID     : {self.patient_id}",
                          f"Full Name      : {self.patient_name}",
                          f"Doctor         : {self.doctor}",
                          f"Department     : {self.dept}",
                          f"Date           : {self.date}",
                          f"Time           : {self.time}",
                          f"Type           : {self.type}",
                          f"Status         : {self.status}",
                          f"Notes          : {self.notes}"])

    @classmethod
    def from_row(cls, row: dict) -> "Appointment":
        return cls(row["appointment_id"], row["patient_id"], row["patient_name"],
                   row["doctor"], row["department"], str(row["appt_date"]),
                   row["appt_time_label"], row["appt_type"], row["status"], row["notes"])

    @staticmethod
    def time_to_24h(label: str) -> datetime.time:
        return datetime.datetime.strptime(label, "%I:%M %p").time()


# ══════════════════════════════════════════════════════════════════════════════
#  DATA STRUCTURES  - dictionaries keyed by ID keep every object in memory
# ══════════════════════════════════════════════════════════════════════════════
class Registry:
    """Generic in-memory collection (dict of id -> object) with add / update /
    delete / display.  The GUI reads from here; the database is the source of truth."""

    def __init__(self):
        self._items: dict[str, Record] = {}

    def add(self, item: Record) -> None:
        if item.record_id in self._items:
            raise ValidationError(f"{item.record_id} already exists.")
        self._items[item.record_id] = item

    def update(self, item: Record) -> None:
        if item.record_id not in self._items:
            raise KeyError(item.record_id)
        self._items[item.record_id] = item

    def delete(self, record_id: str) -> None:
        self._items.pop(record_id, None)

    def get(self, record_id: str):
        return self._items.get(record_id)

    def replace_all(self, items) -> None:
        self._items = {i.record_id: i for i in items}

    def all(self) -> list:
        return list(self._items.values())

    def display(self) -> str:
        return "\n".join(i.describe() for i in self._items.values()) or "(empty)"

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self):
        return iter(self._items.values())


class PatientRegistry(Registry):
    def find_by_name(self, fragment: str) -> list:
        fragment = fragment.lower()
        return [p for p in self if fragment in p.name.lower()]


class AppointmentRegistry(Registry):
    def count_by_status(self) -> dict:
        counts = {s: 0 for s in STATUSES}
        for a in self:
            counts[a.status] += 1
        return counts
