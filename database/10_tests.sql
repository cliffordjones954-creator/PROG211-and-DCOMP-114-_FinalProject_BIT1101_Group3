-- =============================================================================
-- File 10 : database tests.  Each test records PASS or FAIL.
--   psql -U postgres -d auraclinic -f 10_tests.sql
-- Everything runs inside one transaction that is ROLLED BACK at the end, so
-- the sample data is left untouched.
-- =============================================================================
\set QUIET on
BEGIN;

CREATE TEMP TABLE test_results (n SERIAL PRIMARY KEY, category TEXT, test TEXT, outcome TEXT);

-- expect_error: the statement MUST fail (optionally with a message fragment)
CREATE FUNCTION pg_temp.expect_error(p_cat TEXT, p_name TEXT, p_sql TEXT, p_fragment TEXT DEFAULT '')
RETURNS VOID LANGUAGE plpgsql AS $$
BEGIN
    BEGIN
        EXECUTE p_sql;
        INSERT INTO test_results (category,test,outcome) VALUES (p_cat,p_name,'FAIL (no error raised)');
    EXCEPTION WHEN OTHERS THEN
        IF position(lower(p_fragment) IN lower(SQLERRM)) > 0 THEN
            INSERT INTO test_results (category,test,outcome) VALUES (p_cat,p_name,'PASS');
        ELSE
            INSERT INTO test_results (category,test,outcome) VALUES (p_cat,p_name,'FAIL (wrong error: '||SQLERRM||')');
        END IF;
    END;
END $$;

-- expect_true: the scalar query MUST return true
CREATE FUNCTION pg_temp.expect_true(p_cat TEXT, p_name TEXT, p_sql TEXT) RETURNS VOID
LANGUAGE plpgsql AS $$
DECLARE v BOOLEAN;
BEGIN
    EXECUTE p_sql INTO v;
    INSERT INTO test_results (category,test,outcome)
    VALUES (p_cat, p_name, CASE WHEN v IS TRUE THEN 'PASS' ELSE 'FAIL' END);
EXCEPTION WHEN OTHERS THEN
    INSERT INTO test_results (category,test,outcome) VALUES (p_cat,p_name,'FAIL ('||SQLERRM||')');
END $$;

\o /dev/null
-- ---------------------------------------------------------------- sample data
SELECT pg_temp.expect_true('Data','8 sample patients loaded',      $$SELECT COUNT(*)=8 FROM patients$$);
SELECT pg_temp.expect_true('Data','8 sample appointments loaded',  $$SELECT COUNT(*)=8 FROM appointments$$);
SELECT pg_temp.expect_true('Data','7 doctors in 6 departments',    $$SELECT (SELECT COUNT(*) FROM doctors)=7 AND (SELECT COUNT(*) FROM departments)=6$$);
SELECT pg_temp.expect_true('Data','Passwords are hashed (no plain text)', $$SELECT bool_and(password_hash LIKE '$2a$%') FROM app_users$$);

-- ------------------------------------------------------------ keys & defaults
SELECT pg_temp.expect_true('Keys','Next patient ID is generated as P####',
    $$WITH x AS (INSERT INTO patients(full_name,age,gender,phone) VALUES ('Test One',20,'Male','076-111222') RETURNING patient_id)
      SELECT patient_id ~ '^P[0-9]+$' FROM x$$);
SELECT pg_temp.expect_true('Keys','Appointment ID is generated as A###',
    $$WITH x AS (SELECT fn_book_appointment('P1001',(SELECT doctor_id FROM doctors WHERE full_name='Dr. Bah'),1,DATE '2027-01-05',TIME '08:00') AS id)
      SELECT id ~ '^A[0-9]{3,}$' FROM x$$);

-- ------------------------------------------------------------------ constraints
SELECT pg_temp.expect_error('Constraints','Age above 120 rejected',
    $$INSERT INTO patients(full_name,age,gender,phone) VALUES ('Old Person',150,'Male','076-123456')$$, 'ck_patient_age');
SELECT pg_temp.expect_error('Constraints','Invalid gender rejected',
    $$INSERT INTO patients(full_name,age,gender,phone) VALUES ('Bad Gender',30,'Robot','076-123456')$$, 'ck_patient_gender');
SELECT pg_temp.expect_error('Constraints','Invalid phone rejected',
    $$INSERT INTO patients(full_name,age,gender,phone) VALUES ('Bad Phone',30,'Male','abc')$$, 'ck_patient_phone');
SELECT pg_temp.expect_error('Constraints','Invalid e-mail rejected',
    $$INSERT INTO patients(full_name,age,gender,phone,email) VALUES ('Bad Mail',30,'Male','076-123456','not-an-email')$$, 'ck_patient_email');
SELECT pg_temp.expect_error('Constraints','Unknown blood group rejected (FK)',
    $$INSERT INTO patients(full_name,age,gender,phone,blood_group) VALUES ('Bad Blood',30,'Male','076-123456','Z+')$$, 'violates');
SELECT pg_temp.expect_error('Constraints','Appointment for unknown patient rejected (FK)',
    $$INSERT INTO appointments(patient_id,doctor_id,type_id,appt_date,appt_time) VALUES ('P0000',1,1,DATE '2027-01-01',TIME '08:00')$$, 'foreign key');
SELECT pg_temp.expect_error('Constraints','Invalid status rejected',
    $$INSERT INTO appointments(patient_id,doctor_id,type_id,appt_date,appt_time,status) VALUES ('P1001',1,1,DATE '2027-01-01',TIME '08:00','Maybe')$$, 'ck_appt_status');

-- ----------------------------------------------------------- business rules
SELECT pg_temp.expect_error('Rules','Doctor double-booking blocked (unique index)',
    $$INSERT INTO appointments(patient_id,doctor_id,type_id,appt_date,appt_time)
      VALUES ('P1004',(SELECT doctor_id FROM doctors WHERE full_name='Dr. Sarah Jallow'),1,DATE '2026-11-27',TIME '10:30')$$, 'ux_appt_doctor_slot');
SELECT pg_temp.expect_error('Rules','Patient double-booking blocked (unique index)',
    $$INSERT INTO appointments(patient_id,doctor_id,type_id,appt_date,appt_time)
      VALUES ('P1001',(SELECT doctor_id FROM doctors WHERE full_name='Dr. Thomas'),1,DATE '2026-11-27',TIME '10:30')$$, 'ux_appt_patient_slot');
SELECT pg_temp.expect_error('Rules','fn_book_appointment reports doctor clash',
    $$SELECT fn_book_appointment('P1004',(SELECT doctor_id FROM doctors WHERE full_name='Dr. Sarah Jallow'),1,DATE '2026-11-27',TIME '10:30')$$, 'already has an appointment');
SELECT pg_temp.expect_error('Rules','fn_book_appointment rejects invalid time slot',
    $$SELECT fn_book_appointment('P1004',1,1,DATE '2027-02-01',TIME '03:15')$$, 'not a valid clinic time slot');
SELECT pg_temp.expect_true('Rules','Cancelled slot can be re-booked',
    $$SELECT fn_book_appointment('P1004',(SELECT doctor_id FROM doctors WHERE full_name='Dr. Sesay'),1,DATE '2026-11-28',TIME '09:00') IS NOT NULL$$);

-- ---------------------------------------------------- procedures and triggers
CALL sp_complete_appointment('A001');
SELECT pg_temp.expect_true('Procedures','sp_complete_appointment sets Completed',
    $$SELECT status='Completed' FROM appointments WHERE appointment_id='A001'$$);
SELECT pg_temp.expect_error('Procedures','Completed appointment cannot be completed twice',
    $$CALL sp_complete_appointment('A001')$$, 'already completed');
SELECT pg_temp.expect_error('Triggers','Trigger blocks cancelling a completed appointment',
    $$UPDATE appointments SET status='Cancelled' WHERE appointment_id='A001'$$, 'cannot be cancelled');
SELECT pg_temp.expect_error('Triggers','Trigger freezes a cancelled appointment',
    $$UPDATE appointments SET notes='x' WHERE appointment_id='A003'$$, 'cancelled and can no longer');
SELECT pg_temp.expect_error('Procedures','sp_cancel_appointment rejects unknown ID',
    $$CALL sp_cancel_appointment('A999')$$, 'not found');
CALL sp_cancel_appointment('A004');
SELECT pg_temp.expect_true('Procedures','sp_cancel_appointment sets Cancelled',
    $$SELECT status='Cancelled' FROM appointments WHERE appointment_id='A004'$$);

INSERT INTO patients(patient_id,full_name,age,gender,phone,email,medical_condition)
VALUES ('P7777','   Spaced    Out  ',33,'Male','076-777777','  MiXed@Email.COM ','');
SELECT pg_temp.expect_true('Triggers','Normalise trigger cleans name/e-mail/condition',
    $$SELECT full_name='Spaced Out' AND email='mixed@email.com' AND medical_condition='None'
      FROM patients WHERE patient_id='P7777'$$);
SELECT pg_temp.expect_true('Triggers','Audit trigger logged the insert',
    $$SELECT COUNT(*)>=1 FROM audit_log WHERE record_id='P7777' AND action='INSERT'$$);
DELETE FROM patients WHERE patient_id='P7777';
SELECT pg_temp.expect_true('Triggers','Audit trigger logged the delete',
    $$SELECT COUNT(*)=1 FROM audit_log WHERE record_id='P7777' AND action='DELETE'$$);

-- ------------------------------------------------------- functions and views
SELECT pg_temp.expect_true('Functions','fn_authenticate accepts correct password',
    $$SELECT COUNT(*)=1 FROM fn_authenticate('admin','admin123')$$);
SELECT pg_temp.expect_true('Functions','fn_authenticate is case-insensitive on username',
    $$SELECT COUNT(*)=1 FROM fn_authenticate(' ADMIN ','admin123')$$);
SELECT pg_temp.expect_true('Functions','fn_authenticate rejects wrong password',
    $$SELECT COUNT(*)=0 FROM fn_authenticate('admin','wrong')$$);
SELECT pg_temp.expect_true('Functions','fn_slot_availability marks booked slot',
    $$SELECT is_booked FROM fn_slot_availability((SELECT doctor_id FROM doctors WHERE full_name='Dr. Sarah Jallow'),DATE '2026-11-27') WHERE slot=TIME '10:30'$$);
SELECT pg_temp.expect_true('Functions','fn_slot_availability returns 14 slots',
    $$SELECT COUNT(*)=14 FROM fn_slot_availability(1,DATE '2030-01-01')$$);
SELECT pg_temp.expect_true('Functions','fn_active_appointments counts correctly',
    $$SELECT fn_active_appointments('P1003')=0$$);
SELECT pg_temp.expect_true('Views','v_appointment_records joins department',
    $$SELECT department='Endocrinology' FROM v_appointment_records WHERE appointment_id='A003'$$);
SELECT pg_temp.expect_true('Views','v_appointment_summary totals add up',
    $$SELECT total = booked+completed+cancelled FROM v_appointment_summary$$);

-- ------------------------------------------------------------- cascade rules
DELETE FROM patients WHERE patient_id='P1006';
SELECT pg_temp.expect_true('Keys','Deleting a patient cascades to appointments',
    $$SELECT COUNT(*)=0 FROM appointments WHERE patient_id='P1006'$$);
SELECT pg_temp.expect_error('Keys','Doctor with appointments cannot be deleted (RESTRICT)',
    $$DELETE FROM doctors WHERE full_name='Dr. Bah'$$, 'violates foreign key');

-- --------------------------------------------------------------- report
\o
\set QUIET off
\pset format aligned
SELECT n, category, test, outcome FROM test_results ORDER BY n;
SELECT COUNT(*) FILTER (WHERE outcome='PASS') AS passed,
       COUNT(*) FILTER (WHERE outcome<>'PASS') AS failed,
       COUNT(*) AS total FROM test_results;

ROLLBACK;
