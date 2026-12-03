-- =============================================================================
-- File 09 : transaction demonstrations (BEGIN / COMMIT / ROLLBACK / SAVEPOINT)
-- Run: psql -U postgres -d auraclinic -f 09_transactions.sql
-- Every demo leaves the database exactly as it found it.
-- =============================================================================

\echo '--- Demo 1: COMMIT  (register a patient + book them in ONE unit of work) ---'
BEGIN;
    INSERT INTO patients (patient_id, full_name, age, gender, phone)
    VALUES ('P9001', 'Transaction Demo', 40, 'Male', '076-909090');
    SELECT fn_book_appointment('P9001',
           (SELECT doctor_id FROM doctors WHERE full_name='Dr. Bah'),
           (SELECT type_id FROM appointment_types WHERE type_name='Consultation'),
           DATE '2026-12-10', TIME '09:00');
COMMIT;
SELECT patient_id, full_name FROM patients WHERE patient_id = 'P9001';
SELECT appointment_id, patient_id, appt_date FROM appointments WHERE patient_id = 'P9001';

\echo '--- Demo 2: ROLLBACK (second step breaks a rule, so the whole unit is undone) ---'
BEGIN;
    INSERT INTO patients (patient_id, full_name, age, gender, phone)
    VALUES ('P9002', 'Should Not Exist', 25, 'Female', '076-808080');
    -- Dr. Bah is already booked 2026-12-10 09:00 by Demo 1 -> this fails
    SELECT fn_book_appointment('P9002',
           (SELECT doctor_id FROM doctors WHERE full_name='Dr. Bah'),
           (SELECT type_id FROM appointment_types WHERE type_name='Consultation'),
           DATE '2026-12-10', TIME '09:00');
ROLLBACK;
SELECT COUNT(*) AS should_be_zero FROM patients WHERE patient_id = 'P9002';

\echo '--- Demo 3: SAVEPOINT (undo only part of a transaction) ---'
BEGIN;
    UPDATE patients SET medical_condition = 'Checked' WHERE patient_id = 'P9001';
    SAVEPOINT before_age;
    UPDATE patients SET age = 99 WHERE patient_id = 'P9001';
    ROLLBACK TO SAVEPOINT before_age;
COMMIT;
SELECT age, medical_condition FROM patients WHERE patient_id = 'P9001';   -- age 40, Checked

\echo '--- Clean-up ---'
BEGIN;
    DELETE FROM patients WHERE patient_id = 'P9001';   -- appointments cascade
COMMIT;
DELETE FROM audit_log WHERE record_id IN ('P9001','P9002') OR details LIKE '%P9001%';
