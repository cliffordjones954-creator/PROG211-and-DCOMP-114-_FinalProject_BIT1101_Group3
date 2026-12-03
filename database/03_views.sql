-- =============================================================================
-- File 03 : views  (the GUI reads these; business joins live in the database)
-- =============================================================================

-- Patient list shown on the Register / Search pages
CREATE OR REPLACE VIEW v_patients AS
SELECT patient_id, full_name, age, gender, phone, email, address,
       COALESCE(blood_group,'') AS blood_group,
       medical_condition, registered_date
FROM patients;

-- Appointment records page (joins 4 tables, derives department)
CREATE OR REPLACE VIEW v_appointment_records AS
SELECT a.appointment_id,
       a.patient_id,
       p.full_name                         AS patient_name,
       d.full_name                         AS doctor,
       dep.department_name                 AS department,
       a.appt_date,
       a.appt_time,
       to_char(a.appt_time, 'HH12:MI AM')  AS appt_time_label,
       t.type_name                         AS appt_type,
       a.status,
       a.notes
FROM appointments a
JOIN patients          p   ON p.patient_id    = a.patient_id
JOIN doctors           d   ON d.doctor_id     = a.doctor_id
JOIN departments       dep ON dep.department_id = d.department_id
JOIN appointment_types t   ON t.type_id       = a.type_id;

-- Counters for the "Appointment Summary" card
CREATE OR REPLACE VIEW v_appointment_summary AS
SELECT COUNT(*)                                        AS total,
       COUNT(*) FILTER (WHERE status = 'Booked')       AS booked,
       COUNT(*) FILTER (WHERE status = 'Completed')    AS completed,
       COUNT(*) FILTER (WHERE status = 'Cancelled')    AS cancelled
FROM appointments;

-- Workload per doctor (reporting)
CREATE OR REPLACE VIEW v_doctor_workload AS
SELECT d.doctor_id, d.full_name AS doctor, dep.department_name AS department,
       COUNT(a.appointment_id)                           AS total_appointments,
       COUNT(a.appointment_id) FILTER (WHERE a.status='Booked')    AS upcoming,
       COUNT(a.appointment_id) FILTER (WHERE a.status='Completed') AS completed
FROM doctors d
JOIN departments dep ON dep.department_id = d.department_id
LEFT JOIN appointments a ON a.doctor_id = d.doctor_id
GROUP BY d.doctor_id, d.full_name, dep.department_name;

-- Patients registered per blood group (reporting)
CREATE OR REPLACE VIEW v_blood_group_stats AS
SELECT COALESCE(blood_group,'Unknown') AS blood_group, COUNT(*) AS patients
FROM patients GROUP BY 1 ORDER BY 1;
