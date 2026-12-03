-- =============================================================================
-- AuraClinic Healthcare Management System  |  PostgreSQL schema (3NF)
-- File 01 : database, extensions, sequences, tables, keys and constraints
--
-- Run AFTER 00_create_database.sql, connected to the auraclinic database.
-- Easiest: psql -U postgres -f setup_all.sql   (runs every script in order)
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;      -- password hashing (crypt / gen_salt)

DROP TABLE IF EXISTS audit_log          CASCADE;
DROP TABLE IF EXISTS appointments       CASCADE;
DROP TABLE IF EXISTS patients           CASCADE;
DROP TABLE IF EXISTS doctors            CASCADE;
DROP TABLE IF EXISTS appointment_types  CASCADE;
DROP TABLE IF EXISTS blood_groups       CASCADE;
DROP TABLE IF EXISTS departments        CASCADE;
DROP TABLE IF EXISTS app_users          CASCADE;
DROP SEQUENCE IF EXISTS patient_seq     CASCADE;
DROP SEQUENCE IF EXISTS appointment_seq CASCADE;

-- -----------------------------------------------------------------------------
-- Sequences : human-friendly business keys (P1001, A001 ...) used by the GUI
-- -----------------------------------------------------------------------------
CREATE SEQUENCE patient_seq     START WITH 1001 INCREMENT BY 1;
CREATE SEQUENCE appointment_seq START WITH 1    INCREMENT BY 1;

-- -----------------------------------------------------------------------------
-- Lookup tables (remove repeating text values -> 2NF/3NF)
-- -----------------------------------------------------------------------------
CREATE TABLE blood_groups (
    blood_group  VARCHAR(3) PRIMARY KEY,
    CONSTRAINT ck_blood_group
        CHECK (blood_group IN ('A+','A-','B+','B-','AB+','AB-','O+','O-'))
);

CREATE TABLE departments (
    department_id    SERIAL       PRIMARY KEY,
    department_name  VARCHAR(60)  NOT NULL UNIQUE
);

CREATE TABLE appointment_types (
    type_id    SERIAL       PRIMARY KEY,
    type_name  VARCHAR(40)  NOT NULL UNIQUE
);

-- -----------------------------------------------------------------------------
-- doctors : each doctor works in exactly one department
-- -----------------------------------------------------------------------------
CREATE TABLE doctors (
    doctor_id      SERIAL       PRIMARY KEY,
    full_name      VARCHAR(80)  NOT NULL UNIQUE,
    department_id  INTEGER      NOT NULL
        REFERENCES departments (department_id) ON UPDATE CASCADE ON DELETE RESTRICT
);

-- -----------------------------------------------------------------------------
-- patients
-- -----------------------------------------------------------------------------
CREATE TABLE patients (
    patient_id        VARCHAR(10)  PRIMARY KEY
                      DEFAULT ('P' || nextval('patient_seq')),
    full_name         VARCHAR(100) NOT NULL,
    age               SMALLINT     NOT NULL,
    gender            VARCHAR(10)  NOT NULL,
    phone             VARCHAR(20)  NOT NULL,
    email             VARCHAR(100),
    address           VARCHAR(150),
    blood_group       VARCHAR(3)
        REFERENCES blood_groups (blood_group) ON UPDATE CASCADE ON DELETE SET NULL,
    medical_condition VARCHAR(120) NOT NULL DEFAULT 'None',
    registered_date   DATE         NOT NULL DEFAULT CURRENT_DATE,

    CONSTRAINT ck_patient_id     CHECK (patient_id ~ '^P[0-9]+$'),
    CONSTRAINT ck_patient_name   CHECK (length(trim(full_name)) >= 2),
    CONSTRAINT ck_patient_age    CHECK (age BETWEEN 0 AND 120),
    CONSTRAINT ck_patient_gender CHECK (gender IN ('Male','Female','Other')),
    CONSTRAINT ck_patient_phone  CHECK (phone ~ '^[0-9+() -]{6,20}$'),
    CONSTRAINT ck_patient_email  CHECK (email IS NULL OR email = ''
                                        OR email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$')
);

-- -----------------------------------------------------------------------------
-- appointments
--   Department is NOT stored here: it is derivable from doctor (3NF).
-- -----------------------------------------------------------------------------
CREATE TABLE appointments (
    appointment_id  VARCHAR(10) PRIMARY KEY
                    DEFAULT ('A' || lpad(nextval('appointment_seq')::text, 3, '0')),
    patient_id      VARCHAR(10) NOT NULL
        REFERENCES patients (patient_id) ON UPDATE CASCADE ON DELETE CASCADE,
    doctor_id       INTEGER     NOT NULL
        REFERENCES doctors (doctor_id)   ON UPDATE CASCADE ON DELETE RESTRICT,
    type_id         INTEGER     NOT NULL
        REFERENCES appointment_types (type_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    appt_date       DATE        NOT NULL,
    appt_time       TIME        NOT NULL,
    status          VARCHAR(10) NOT NULL DEFAULT 'Booked',
    notes           VARCHAR(200) NOT NULL DEFAULT '',
    created_at      TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT ck_appt_status CHECK (status IN ('Booked','Completed','Cancelled'))
);

-- Business rule: a doctor cannot be double-booked, and a patient cannot be in
-- two places at once.  Cancelled appointments free the slot again.
CREATE UNIQUE INDEX ux_appt_doctor_slot
    ON appointments (doctor_id, appt_date, appt_time) WHERE status <> 'Cancelled';
CREATE UNIQUE INDEX ux_appt_patient_slot
    ON appointments (patient_id, appt_date, appt_time) WHERE status <> 'Cancelled';

-- -----------------------------------------------------------------------------
-- app_users : application logins (passwords stored as bcrypt hashes)
-- -----------------------------------------------------------------------------
CREATE TABLE app_users (
    user_id        SERIAL       PRIMARY KEY,
    username       VARCHAR(30)  NOT NULL UNIQUE,
    password_hash  TEXT         NOT NULL,
    role           VARCHAR(15)  NOT NULL DEFAULT 'staff',
    is_active      BOOLEAN      NOT NULL DEFAULT TRUE,
    CONSTRAINT ck_user_role CHECK (role IN ('admin','doctor','nurse','staff')),
    CONSTRAINT ck_username  CHECK (username = lower(username))
);

-- -----------------------------------------------------------------------------
-- audit_log : filled automatically by triggers (see 06_triggers.sql)
-- -----------------------------------------------------------------------------
CREATE TABLE audit_log (
    log_id      BIGSERIAL    PRIMARY KEY,
    table_name  VARCHAR(30)  NOT NULL,
    action      VARCHAR(10)  NOT NULL,
    record_id   VARCHAR(20)  NOT NULL,
    details     TEXT,
    changed_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    changed_by  VARCHAR(63)  NOT NULL DEFAULT current_user,
    CONSTRAINT ck_audit_action CHECK (action IN ('INSERT','UPDATE','DELETE'))
);
