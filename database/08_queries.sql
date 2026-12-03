-- =============================================================================
-- File 08 : SQL queries used by the application / shown in the presentation
-- (CRUD + search + reporting).  Placeholders like :pid are psql variables;
-- the Python code uses %s parameters with the same statements.
-- =============================================================================

-- ---- CREATE ---------------------------------------------------------------
INSERT INTO patients (full_name, age, gender, phone, email, address, blood_group, medical_condition)
VALUES ('Demo Patient', 30, 'Female', '076-000111', 'demo@email.com', '1 Demo Road', 'A+', 'None')
RETURNING patient_id;

-- ---- READ -----------------------------------------------------------------
SELECT * FROM v_patients ORDER BY patient_id;

-- Search patients: by name fragment + gender + blood group + registration window
SELECT patient_id, full_name, age, gender, phone, blood_group, registered_date
FROM   v_patients
WHERE  lower(full_name) LIKE '%ma%'
  AND  gender = 'Female'
  AND  blood_group = 'A+'
  AND  registered_date BETWEEN '2026-11-01' AND '2026-11-30';

-- Appointment records filtered by doctor and status
SELECT appointment_id, patient_id, patient_name, doctor, appt_date, appt_time_label, status
FROM   v_appointment_records
WHERE  doctor = 'Dr. Sarah Jallow' AND status = 'Booked'
ORDER  BY appt_date, appt_time;

-- Dashboard counters
SELECT * FROM v_appointment_summary;

-- ---- UPDATE ---------------------------------------------------------------
UPDATE patients SET phone = '076-999000', medical_condition = 'Mild asthma'
WHERE  full_name = 'Demo Patient';

-- ---- DELETE ---------------------------------------------------------------
DELETE FROM patients WHERE full_name = 'Demo Patient';

-- ---- Reporting (joins, aggregates, sub-queries) ---------------------------
-- Appointments per department
SELECT dep.department_name, COUNT(a.appointment_id) AS appointments
FROM   departments dep
LEFT JOIN doctors d      ON d.department_id = dep.department_id
LEFT JOIN appointments a ON a.doctor_id     = d.doctor_id AND a.status <> 'Cancelled'
GROUP  BY dep.department_name
ORDER  BY appointments DESC, dep.department_name;

-- Patients who have never had a non-cancelled appointment
SELECT p.patient_id, p.full_name
FROM   patients p
WHERE  NOT EXISTS (SELECT 1 FROM appointments a
                   WHERE a.patient_id = p.patient_id AND a.status <> 'Cancelled');

-- Busiest doctor
SELECT doctor, total_appointments FROM v_doctor_workload
ORDER  BY total_appointments DESC LIMIT 1;

-- Free slots for Dr. Bah on 2026-11-28
SELECT slot_label FROM fn_slot_availability(
        (SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Bah'), DATE '2026-11-28')
WHERE NOT is_booked;

-- Cancellation rate
SELECT ROUND(100.0 * cancelled / NULLIF(total,0), 1) AS cancellation_pct FROM v_appointment_summary;

-- Recent audit trail
SELECT changed_at, table_name, action, record_id, details
FROM   audit_log ORDER BY log_id DESC LIMIT 10;
