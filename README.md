<<<<<<< HEAD
# AuraClinic — Healthcare Management System

A desktop-based healthcare management application built with **Python, PyQt6, and PostgreSQL**, designed to help small and medium-sized clinics digitize patient registration, appointment scheduling, and medical record management.

AuraClinic replaces error-prone paper-based workflows with a structured, secure, and user-friendly digital system. It provides clinic staff with tools to manage patients, doctors, departments, appointments, and patient records through a centralized desktop application.

Developed as an academic project for **PROG103 – Principles of Structured Programming, PROG211 – Object-Oriented Programming 1, and Database Systems** at Limkokwing University of Creative Technology, Sierra Leone.

---

## 📋 1. Project Overview

AuraClinic is designed to simplify everyday clinic operations by bringing essential healthcare administration tasks into one application.

After logging in, authorized staff can register and manage patients, schedule appointments, check doctor availability, monitor appointment statuses, and search patient records.

The system uses Python for application logic, PyQt6 for its graphical user interface, and PostgreSQL for persistent data storage.

### Key Objectives

- Digitize patient registration and record management.
- Simplify appointment scheduling and management.
- Prevent duplicate appointments through real-time availability checks.
- Improve the accuracy and organization of patient information.
- Provide secure access to clinic information.
- Demonstrate structured programming, object-oriented programming, and database management concepts.

## ✨ 2. Features

### 🔐 Secure Login
- Username and password authentication.
- Show/hide password functionality.
- Credentials verified through PostgreSQL.
- Bcrypt password hashing.
- Role-based access foundation for clinic staff.

### 🧑‍⚕️ Patient Management
- Register new patients.
- View and browse existing patient records.
- Update patient information.
- Delete patient records.
- Validate patient information before saving.
- Display patient records in organized tables.

### 📅 Appointment Booking
- Search and select registered patients.
- Select departments and doctors.
- Choose appointment dates and times.
- Display available and unavailable time slots.
- Prevent double-booking of doctors.
- Validate appointment availability before confirmation.

### 📋 Appointment Records
- View all appointment records.
- Search and filter appointments.
- View appointment details.
- Edit appointment information.
- Cancel appointments.
- Mark appointments as completed.
- Display appointment summary counters.
- Track appointment statuses:
  - Booked
  - Completed
  - Cancelled

### 🔎 Patient Search
- Search patients using multiple filters:
  - Patient ID
  - Name
  - Phone number
  - Gender
  - Blood group
  - Registration date range
- Display matching patient records.
- Export search results to CSV.

### 🖥️ Application Interface
- Desktop graphical interface built with PyQt6.
- Single-window navigation.
- Persistent application shell.
- Sidebar navigation between application pages.
- Organized forms, tables, buttons, and status indicators.
- Shared styling and interface components.

---

## 🗂️ 3. Project Structure

```text
AuraClinic/
│
├── login_page.py
├── register_patient.py
├── models.py
├── database.py
├── theme.py
│
├── Logo and icons/
│   ├── image.png
│   ├── Vector.png
│   ├── Calender icon.png
│   ├── appointment records icon.png
│   ├── Search patient icon.png
│   ├── log-out icon.png
│   ├── home icon.png
│   ├── Save patient icon.png
│   ├── update icon.png
│   ├── delete icon.png
│   └── Other application icons
│
├── database/
│   ├── setup_all.sql
│   ├── 00_create_database.sql
│   ├── 01_tables.sql
│   ├── 02_constraints.sql
│   ├── 03_functions_procedures.sql
│   ├── 04_indexes.sql
│   ├── 05_views.sql
│   ├── 06_triggers.sql
│   ├── 07_permissions.sql
│   ├── 08_seed_data.sql
│   ├── 09_transactions.sql
│   ├── 10_tests.sql
│   │
│   ├── physical_model/
│   │   └── physical_model.md
│   │
│   └── test_results/
│
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

**Main application files:**

| File | Responsibility |
|---|---|
| `login_page.py` | Application entry point and login window |
| `register_patient.py` | Main application window and management pages |
| `models.py` | Object-oriented classes and domain models |
| `database.py` | PostgreSQL connection and database operations |
| `theme.py` | Shared colours, styles, and interface helpers |

**Note:** Keep the application assets and their respective folders in the expected project locations so the interface can load images and icons correctly.

---

## 🚀 4. Installation and Setup

### Prerequisites

- Python 3.10 or later
- PostgreSQL 14 or later
- pip package manager
- Git (optional)

### Step 1: Clone the Repository

```bash
git clone https://github.com/<your-username>/AuraClinic.git
cd AuraClinic
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure PostgreSQL

Create the database and configure the required tables, functions, triggers, views, and permissions.

Navigate to the database directory:

```bash
cd database
```

Run the setup script:

```bash
psql -U postgres -f setup_all.sql
```

Enter your PostgreSQL superuser password when prompted.

### Step 4: Configure Environment Variables

Copy `.env.example` and rename the copy to `.env`.

Configure the database password:

```env
AURA_DB_PASSWORD=your_database_password
```

Ensure the password matches the one configured for the `aura_app` PostgreSQL role.

**Important:** Never upload your `.env` file or database credentials to GitHub.

### Step 5: Run the Application

From the project root directory:

```bash
python login_page.py
```

---

## 🔑 5. Demo Login Credentials

The following accounts are provided for demonstration and testing purposes.

| Username | Password | Account |
|---|---|---|
| admin | admin123 | Administrator |
| doctor | doc2025 | Doctor |
| nurse | nurse2025 | Nurse |
| group1 | group1pass | Demonstration account |

**Security note:** These are demonstration credentials. They should be changed before any real-world deployment.

---

## 🖥️ 6. Application Pages

| Page | Description |
|---|---|
| Login | Authenticates authorized staff members. |
| Register Patient | Provides patient registration and CRUD operations. |
| Book Appointment | Handles patient selection, department and doctor selection, and appointment scheduling. |
| Appointment Records | Allows staff to search, view, edit, cancel, and complete appointments. |
| Search Patient | Provides advanced patient searching and CSV export. |

---

## 🏗️ 7. Object-Oriented Programming Implementation

AuraClinic demonstrates important concepts from Object-Oriented Programming 1.

The application uses independent classes to represent healthcare entities and organize the system's functionality.

| OOP Concept | Implementation |
|---|---|
| Classes and Objects | `Patient`, `Doctor`, `Appointment`, `PatientRegistry`, `AppointmentRegistry` |
| Encapsulation | Private attributes and property-based getters and setters |
| Inheritance | `Patient(Person)`, `Doctor(Person)` and `Patient(Person, AuditMixin)` |
| Polymorphism | Subclasses implement their own versions of inherited methods |
| Abstraction | Abstract `Record` class using Python's `ABC` module |
| Instance Methods | `Patient.is_minor()` |
| Class Methods | `Patient.from_row()` |
| Static Methods | `Person.valid_phone()` |
| Data Structures | Dictionaries, lists, and tuples |
| GUI Integration | PyQt6 forms, tables, and event handling |

### Main Classes

- `Person` – Base class for people in the system.
- `Patient` – Represents registered patients.
- `Doctor` – Represents clinic doctors.
- `Appointment` – Represents scheduled appointments.
- `Record` – Abstract base class defining common record operations.
- `PatientRegistry` – Manages patient records.
- `AppointmentRegistry` – Manages appointment records.
- `AuditMixin` – Provides reusable audit-related functionality.

---

## 🗄️ 8. Database Management System

AuraClinic uses **PostgreSQL** as its relational database management system.

The database is designed using normalization principles, with its tables organized to achieve Third Normal Form (3NF).

### Database Tables

| Table | Purpose |
|---|---|
| `patients` | Stores patient information. |
| `doctors` | Stores doctor information. |
| `departments` | Stores clinic departments. |
| `appointment_types` | Stores appointment categories. |
| `blood_groups` | Stores available blood groups. |
| `appointments` | Stores appointment information. |
| `app_users` | Stores application user accounts. |
| `audit_log` | Records important database activities. |

### Database Features

**Constraints**
- Primary keys and foreign keys.
- CHECK constraints for data validation.
- UNIQUE constraints.
- Partial unique indexes to prevent appointment conflicts.

**Views**
- `v_patients`
- `v_appointment_records`
- `v_appointment_summary`
- `v_doctor_workload`
- `v_blood_group_stats`

**Indexes**
- Patient name searches.
- Phone number searches.
- Appointment dates.
- Doctor and appointment date combinations.
- Appointment status.
- Foreign key columns.

**Functions and Stored Procedures**
- `fn_authenticate`
- `fn_slot_availability`
- `fn_book_appointment`
- `fn_active_appointments`
- `sp_cancel_appointment`
- `sp_complete_appointment`
- `sp_reassign_doctor_day`

**Triggers**
- Input normalization.
- Appointment status protection.
- Patient audit logging.
- Appointment audit logging.

### Transactions

All GUI database write operations use transactions through `psycopg2`.

The system supports:

- BEGIN
- COMMIT
- ROLLBACK
- SAVEPOINT

This helps maintain data consistency and prevents incomplete database operations.

### Database Security

- Passwords are stored using bcrypt hashes.
- The application connects through a low-privilege PostgreSQL role called `aura_app`.
- The application role cannot directly access password hashes.
- Database queries use parameterized SQL.
- Environment variables keep database credentials outside the source code.

---

## 🧪 9. Testing and Validation

AuraClinic includes database testing scripts to verify the correctness of database operations and business rules.

The `10_tests.sql` script contains **37 database checks**, with all 37 reported as passing in the recorded test results.

### Testing Areas

| Test Area | Expected Result |
|---|---|
| User Authentication | Valid credentials are accepted. |
| Patient Registration | New patient records are saved. |
| Patient Validation | Invalid information is rejected. |
| Appointment Booking | Available appointments can be booked. |
| Double-booking Prevention | Conflicting appointments are rejected. |
| Appointment Cancellation | Appointments are marked as cancelled. |
| Appointment Completion | Appointment status changes to completed. |
| Patient Search | Matching records are returned. |
| CSV Export | Search results can be exported. |
| Transaction Handling | COMMIT and ROLLBACK work correctly. |

### Example Usage

| Action | Expected Output |
|---|---|
| Log in as `admin` | Main application dashboard opens. |
| Register a patient | Patient record is saved and displayed. |
| Select an occupied appointment slot | The slot is disabled or booking is rejected. |
| Mark an appointment as completed | Status changes to Completed. |
| Search for a patient | Matching records are displayed. |

Run the database tests using:

```bash
psql -U postgres -d auraclinic -f database/10_tests.sql
```

---

## 🌍 10. Digital Public Goods and SDG Alignment

AuraClinic supports the United Nations Sustainable Development Goals and demonstrates principles associated with Digital Public Goods.

### Sustainable Development Goals

**SDG 3 – Good Health and Well-being**

AuraClinic supports healthcare administration by improving the organization of patient records, reducing administrative errors, and simplifying appointment management.

**SDG 9 – Industry, Innovation and Infrastructure**

The project demonstrates how open-source technologies can be used to develop accessible digital infrastructure for small and medium-sized healthcare facilities.

### Digital Public Goods Principles

| Principle | Implementation |
|---|---|
| SDG Relevance | Supports SDG 3 and SDG 9. |
| Open Licensing | Uses open-source technologies; an appropriate open licence can be included in the repository. |
| Clear Ownership | Project contributors are documented. |
| Platform Independence | Python and PostgreSQL support Windows, Linux, and macOS. |
| Documentation | README, database documentation, and commented source code. |
| Data Extraction | Patient search supports CSV export; PostgreSQL supports database backups through `pg_dump`. |
| Privacy and Security | Bcrypt hashing, database permissions, and audit logging. |
| Open Standards | Uses SQL, relational database design, and standardized date formats. |
| Do No Harm | Data validation and database constraints help protect information integrity. |

---

## 🛠️ 11. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core application programming language |
| PyQt6 | Desktop graphical user interface |
| PostgreSQL | Relational database management system |
| psycopg2 | Python–PostgreSQL connection |
| Pillow | Image and icon processing |
| bcrypt | Password hashing |
| python-dotenv | Environment variable management |
| SQL | Database queries and operations |
| Git and GitHub | Version control and project hosting |

---

## 👥 12. Project Contributors

**Institution:** Limkokwing University of Creative Technology, Sierra Leone

**Project:** AuraClinic Healthcare Management System

**Academic Courses:**
- PROG103 – Principles of Structured Programming
- PROG211 – Object-Oriented Programming 1
- Database Systems

**Group:** BIT1201 – Group 2

**Group Members:**
- Clifford Joshua Jones
- Jane Sarah Bangura
- Ismatu Kamara

---

## 📄 13. License

This project is licensed under the **MIT License**.

The MIT License permits users to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, subject to the conditions stated in the license.

See the [LICENSE](LICENSE) file in the root directory of this repository for the complete license text.

---


## ⚠️ 14. Important Notes

- PostgreSQL must be running before launching the application.
- Ensure the `.env` file contains the correct database credentials.
- Never commit `.env` or other sensitive credentials to GitHub.
- The demo accounts should not be used in a production environment.
- The application is an academic prototype and has not been certified for clinical use.
- Only fictional patient data should be used for demonstrations and testing.

**AuraClinic — Simplifying Healthcare Management Through Technology.**
=======
# AuraClinic — Healthcare Management System

A desktop-based healthcare management application built with **Python, PyQt6, and PostgreSQL**, designed to help small and medium-sized clinics digitize patient registration, appointment scheduling, and medical record management.

AuraClinic replaces error-prone paper-based workflows with a structured, secure, and user-friendly digital system. It provides clinic staff with tools to manage patients, doctors, departments, appointments, and patient records through a centralized desktop application.

Developed as an academic project for **PROG103 – Principles of Structured Programming, PROG211 – Object-Oriented Programming 1, and Database Systems** at Limkokwing University of Creative Technology, Sierra Leone.

---

## 📋 1. Project Overview

AuraClinic is designed to simplify everyday clinic operations by bringing essential healthcare administration tasks into one application.

After logging in, authorized staff can register and manage patients, schedule appointments, check doctor availability, monitor appointment statuses, and search patient records.

The system uses Python for application logic, PyQt6 for its graphical user interface, and PostgreSQL for persistent data storage.

### Key Objectives

- Digitize patient registration and record management.
- Simplify appointment scheduling and management.
- Prevent duplicate appointments through real-time availability checks.
- Improve the accuracy and organization of patient information.
- Provide secure access to clinic information.
- Demonstrate structured programming, object-oriented programming, and database management concepts.

## ✨ 2. Features

### 🔐 Secure Login
- Username and password authentication.
- Show/hide password functionality.
- Credentials verified through PostgreSQL.
- Bcrypt password hashing.
- Role-based access foundation for clinic staff.

### 🧑‍⚕️ Patient Management
- Register new patients.
- View and browse existing patient records.
- Update patient information.
- Delete patient records.
- Validate patient information before saving.
- Display patient records in organized tables.

### 📅 Appointment Booking
- Search and select registered patients.
- Select departments and doctors.
- Choose appointment dates and times.
- Display available and unavailable time slots.
- Prevent double-booking of doctors.
- Validate appointment availability before confirmation.

### 📋 Appointment Records
- View all appointment records.
- Search and filter appointments.
- View appointment details.
- Edit appointment information.
- Cancel appointments.
- Mark appointments as completed.
- Display appointment summary counters.
- Track appointment statuses:
  - Booked
  - Completed
  - Cancelled

### 🔎 Patient Search
- Search patients using multiple filters:
  - Patient ID
  - Name
  - Phone number
  - Gender
  - Blood group
  - Registration date range
- Display matching patient records.
- Export search results to CSV.

### 🖥️ Application Interface
- Desktop graphical interface built with PyQt6.
- Single-window navigation.
- Persistent application shell.
- Sidebar navigation between application pages.
- Organized forms, tables, buttons, and status indicators.
- Shared styling and interface components.

---

## 🗂️ 3. Project Structure

```text
AuraClinic/
│
├── login_page.py
├── register_patient.py
├── models.py
├── database.py
├── theme.py
│
├── Logo and icons/
│   ├── image.png
│   ├── Vector.png
│   ├── Calender icon.png
│   ├── appointment records icon.png
│   ├── Search patient icon.png
│   ├── log-out icon.png
│   ├── home icon.png
│   ├── Save patient icon.png
│   ├── update icon.png
│   ├── delete icon.png
│   └── Other application icons
│
├── database/
│   ├── setup_all.sql
│   ├── 00_create_database.sql
│   ├── 01_tables.sql
│   ├── 02_constraints.sql
│   ├── 03_functions_procedures.sql
│   ├── 04_indexes.sql
│   ├── 05_views.sql
│   ├── 06_triggers.sql
│   ├── 07_permissions.sql
│   ├── 08_seed_data.sql
│   ├── 09_transactions.sql
│   ├── 10_tests.sql
│   │
│   ├── physical_model/
│   │   └── physical_model.md
│   │
│   └── test_results/
│
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

**Main application files:**

| File | Responsibility |
|---|---|
| `login_page.py` | Application entry point and login window |
| `register_patient.py` | Main application window and management pages |
| `models.py` | Object-oriented classes and domain models |
| `database.py` | PostgreSQL connection and database operations |
| `theme.py` | Shared colours, styles, and interface helpers |

**Note:** Keep the application assets and their respective folders in the expected project locations so the interface can load images and icons correctly.

---

## 🚀 4. Installation and Setup

### Prerequisites

- Python 3.10 or later
- PostgreSQL 14 or later
- pip package manager
- Git (optional)

### Step 1: Clone the Repository

```bash
git clone https://github.com/<your-username>/AuraClinic.git
cd AuraClinic
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure PostgreSQL

Create the database and configure the required tables, functions, triggers, views, and permissions.

Navigate to the database directory:

```bash
cd database
```

Run the setup script:

```bash
psql -U postgres -f setup_all.sql
```

Enter your PostgreSQL superuser password when prompted.

### Step 4: Configure Environment Variables

Copy `.env.example` and rename the copy to `.env`.

Configure the database password:

```env
AURA_DB_PASSWORD=your_database_password
```

Ensure the password matches the one configured for the `aura_app` PostgreSQL role.

**Important:** Never upload your `.env` file or database credentials to GitHub.

### Step 5: Run the Application

From the project root directory:

```bash
python login_page.py
```

---

## 🔑 5. Demo Login Credentials

The following accounts are provided for demonstration and testing purposes.

| Username | Password | Account |
|---|---|---|
| admin | admin123 | Administrator |
| doctor | doc2025 | Doctor |
| nurse | nurse2025 | Nurse |
| group1 | group1pass | Demonstration account |

**Security note:** These are demonstration credentials. They should be changed before any real-world deployment.

---

## 🖥️ 6. Application Pages

| Page | Description |
|---|---|
| Login | Authenticates authorized staff members. |
| Register Patient | Provides patient registration and CRUD operations. |
| Book Appointment | Handles patient selection, department and doctor selection, and appointment scheduling. |
| Appointment Records | Allows staff to search, view, edit, cancel, and complete appointments. |
| Search Patient | Provides advanced patient searching and CSV export. |

---

## 🏗️ 7. Object-Oriented Programming Implementation

AuraClinic demonstrates important concepts from Object-Oriented Programming 1.

The application uses independent classes to represent healthcare entities and organize the system's functionality.

| OOP Concept | Implementation |
|---|---|
| Classes and Objects | `Patient`, `Doctor`, `Appointment`, `PatientRegistry`, `AppointmentRegistry` |
| Encapsulation | Private attributes and property-based getters and setters |
| Inheritance | `Patient(Person)`, `Doctor(Person)` and `Patient(Person, AuditMixin)` |
| Polymorphism | Subclasses implement their own versions of inherited methods |
| Abstraction | Abstract `Record` class using Python's `ABC` module |
| Instance Methods | `Patient.is_minor()` |
| Class Methods | `Patient.from_row()` |
| Static Methods | `Person.valid_phone()` |
| Data Structures | Dictionaries, lists, and tuples |
| GUI Integration | PyQt6 forms, tables, and event handling |

### Main Classes

- `Person` – Base class for people in the system.
- `Patient` – Represents registered patients.
- `Doctor` – Represents clinic doctors.
- `Appointment` – Represents scheduled appointments.
- `Record` – Abstract base class defining common record operations.
- `PatientRegistry` – Manages patient records.
- `AppointmentRegistry` – Manages appointment records.
- `AuditMixin` – Provides reusable audit-related functionality.

---

## 🗄️ 8. Database Management System

AuraClinic uses **PostgreSQL** as its relational database management system.

The database is designed using normalization principles, with its tables organized to achieve Third Normal Form (3NF).

### Database Tables

| Table | Purpose |
|---|---|
| `patients` | Stores patient information. |
| `doctors` | Stores doctor information. |
| `departments` | Stores clinic departments. |
| `appointment_types` | Stores appointment categories. |
| `blood_groups` | Stores available blood groups. |
| `appointments` | Stores appointment information. |
| `app_users` | Stores application user accounts. |
| `audit_log` | Records important database activities. |

### Database Features

**Constraints**
- Primary keys and foreign keys.
- CHECK constraints for data validation.
- UNIQUE constraints.
- Partial unique indexes to prevent appointment conflicts.

**Views**
- `v_patients`
- `v_appointment_records`
- `v_appointment_summary`
- `v_doctor_workload`
- `v_blood_group_stats`

**Indexes**
- Patient name searches.
- Phone number searches.
- Appointment dates.
- Doctor and appointment date combinations.
- Appointment status.
- Foreign key columns.

**Functions and Stored Procedures**
- `fn_authenticate`
- `fn_slot_availability`
- `fn_book_appointment`
- `fn_active_appointments`
- `sp_cancel_appointment`
- `sp_complete_appointment`
- `sp_reassign_doctor_day`

**Triggers**
- Input normalization.
- Appointment status protection.
- Patient audit logging.
- Appointment audit logging.

### Transactions

All GUI database write operations use transactions through `psycopg2`.

The system supports:

- BEGIN
- COMMIT
- ROLLBACK
- SAVEPOINT

This helps maintain data consistency and prevents incomplete database operations.

### Database Security

- Passwords are stored using bcrypt hashes.
- The application connects through a low-privilege PostgreSQL role called `aura_app`.
- The application role cannot directly access password hashes.
- Database queries use parameterized SQL.
- Environment variables keep database credentials outside the source code.

---

## 🧪 9. Testing and Validation

AuraClinic includes database testing scripts to verify the correctness of database operations and business rules.

The `10_tests.sql` script contains **37 database checks**, with all 37 reported as passing in the recorded test results.

### Testing Areas

| Test Area | Expected Result |
|---|---|
| User Authentication | Valid credentials are accepted. |
| Patient Registration | New patient records are saved. |
| Patient Validation | Invalid information is rejected. |
| Appointment Booking | Available appointments can be booked. |
| Double-booking Prevention | Conflicting appointments are rejected. |
| Appointment Cancellation | Appointments are marked as cancelled. |
| Appointment Completion | Appointment status changes to completed. |
| Patient Search | Matching records are returned. |
| CSV Export | Search results can be exported. |
| Transaction Handling | COMMIT and ROLLBACK work correctly. |

### Example Usage

| Action | Expected Output |
|---|---|
| Log in as `admin` | Main application dashboard opens. |
| Register a patient | Patient record is saved and displayed. |
| Select an occupied appointment slot | The slot is disabled or booking is rejected. |
| Mark an appointment as completed | Status changes to Completed. |
| Search for a patient | Matching records are displayed. |

Run the database tests using:

```bash
psql -U postgres -d auraclinic -f database/10_tests.sql
```

---

## 🌍 10. Digital Public Goods and SDG Alignment

AuraClinic supports the United Nations Sustainable Development Goals and demonstrates principles associated with Digital Public Goods.

### Sustainable Development Goals

**SDG 3 – Good Health and Well-being**

AuraClinic supports healthcare administration by improving the organization of patient records, reducing administrative errors, and simplifying appointment management.

**SDG 9 – Industry, Innovation and Infrastructure**

The project demonstrates how open-source technologies can be used to develop accessible digital infrastructure for small and medium-sized healthcare facilities.

### Digital Public Goods Principles

| Principle | Implementation |
|---|---|
| SDG Relevance | Supports SDG 3 and SDG 9. |
| Open Licensing | Uses open-source technologies; an appropriate open licence can be included in the repository. |
| Clear Ownership | Project contributors are documented. |
| Platform Independence | Python and PostgreSQL support Windows, Linux, and macOS. |
| Documentation | README, database documentation, and commented source code. |
| Data Extraction | Patient search supports CSV export; PostgreSQL supports database backups through `pg_dump`. |
| Privacy and Security | Bcrypt hashing, database permissions, and audit logging. |
| Open Standards | Uses SQL, relational database design, and standardized date formats. |
| Do No Harm | Data validation and database constraints help protect information integrity. |

---

## 🛠️ 11. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core application programming language |
| PyQt6 | Desktop graphical user interface |
| PostgreSQL | Relational database management system |
| psycopg2 | Python–PostgreSQL connection |
| Pillow | Image and icon processing |
| bcrypt | Password hashing |
| python-dotenv | Environment variable management |
| SQL | Database queries and operations |
| Git and GitHub | Version control and project hosting |

---

## 👥 12. Project Contributors

**Institution:** Limkokwing University of Creative Technology, Sierra Leone

**Project:** AuraClinic Healthcare Management System

**Academic Courses:**
- PROG103 – Principles of Structured Programming
- PROG211 – Object-Oriented Programming 1
- Database Systems

**Group:** BIT1201 – Group 2

**Group Members:**
- Clifford Joshua Jones
- Jane Sarah Bangura
- Ismatu Kamara

---

## 📄 13. License

This project is licensed under the **MIT License**.

The MIT License permits users to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, subject to the conditions stated in the license.

See the [LICENSE](LICENSE) file in the root directory of this repository for the complete license text.

---


## ⚠️ 14. Important Notes

- PostgreSQL must be running before launching the application.
- Ensure the `.env` file contains the correct database credentials.
- Never commit `.env` or other sensitive credentials to GitHub.
- The demo accounts should not be used in a production environment.
- The application is an academic prototype and has not been certified for clinical use.
- Only fictional patient data should be used for demonstrations and testing.

**AuraClinic — Simplifying Healthcare Management Through Technology.**
>>>>>>> 1cf629314e6cfa169aa633e97ad6f3eb31fcf860
