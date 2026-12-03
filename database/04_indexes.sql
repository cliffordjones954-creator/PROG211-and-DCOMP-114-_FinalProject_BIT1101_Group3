-- =============================================================================
-- File 04 : indexes  (PKs / UNIQUEs already create their own indexes)
-- The two partial UNIQUE indexes that enforce no-double-booking are created in
-- 01_schema.sql.
-- =============================================================================

-- Case-insensitive name search (Search Patient page uses ILIKE / lower())
CREATE INDEX IF NOT EXISTS ix_patients_name_lower  ON patients (lower(full_name) text_pattern_ops);
CREATE INDEX IF NOT EXISTS ix_patients_phone       ON patients (phone);
CREATE INDEX IF NOT EXISTS ix_patients_registered  ON patients (registered_date);

-- Foreign-key and filter columns
CREATE INDEX IF NOT EXISTS ix_appt_patient         ON appointments (patient_id);
CREATE INDEX IF NOT EXISTS ix_appt_date            ON appointments (appt_date);
CREATE INDEX IF NOT EXISTS ix_appt_doctor_date     ON appointments (doctor_id, appt_date);
CREATE INDEX IF NOT EXISTS ix_appt_status          ON appointments (status);
CREATE INDEX IF NOT EXISTS ix_doctors_department   ON doctors (department_id);
CREATE INDEX IF NOT EXISTS ix_audit_table_record   ON audit_log (table_name, record_id);

ANALYZE;
