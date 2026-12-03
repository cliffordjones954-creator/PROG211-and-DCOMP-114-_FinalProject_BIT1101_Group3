-- =============================================================================
-- File 02 : realistic sample data (Freetown, Sierra Leone)
-- =============================================================================

INSERT INTO blood_groups (blood_group) VALUES
    ('A+'),('A-'),('B+'),('B-'),('AB+'),('AB-'),('O+'),('O-');

INSERT INTO departments (department_name) VALUES
    ('General Medicine'),('Internal Medicine'),('Endocrinology'),
    ('Pulmonology'),('Cardiology'),('Pediatrics');

INSERT INTO appointment_types (type_name) VALUES
    ('Consultation'),('Follow-up'),('Routine Check-up'),('Emergency'),('Specialist Referral');

INSERT INTO doctors (full_name, department_id) VALUES
    ('Dr. Sarah Jallow', (SELECT department_id FROM departments WHERE department_name='General Medicine')),
    ('Dr. Bah',          (SELECT department_id FROM departments WHERE department_name='General Medicine')),
    ('Dr. Kamara',       (SELECT department_id FROM departments WHERE department_name='Internal Medicine')),
    ('Dr. Sesay',        (SELECT department_id FROM departments WHERE department_name='Endocrinology')),
    ('Dr. Jalloh',       (SELECT department_id FROM departments WHERE department_name='Pulmonology')),
    ('Dr. Conteh',       (SELECT department_id FROM departments WHERE department_name='Cardiology')),
    ('Dr. Thomas',       (SELECT department_id FROM departments WHERE department_name='Pediatrics'));

-- Patients (IDs P1001.. come from patient_seq)
INSERT INTO patients (full_name, age, gender, phone, email, address, blood_group, medical_condition, registered_date) VALUES
    ('John K. Koroma',  28,'Male',  '076-123456','johnkoroma@email.com',    '12 King Street, Freetown','O+', 'None',         '2026-11-02'),
    ('Mariama Bangura', 34,'Female','077-234567','mariama.bang@gmail.com',  '45 Wilkinson Road',       'A+', 'Hypertension', '2026-11-03'),
    ('Alhaji Kamara',   45,'Male',  '078-345678','alhaji.kamara@gmail.com', '7 Sanders Street',        'B+', 'Diabetes',     '2026-11-04'),
    ('Fatima Sesay',    22,'Female','079-456789','fatima.sesay@gmail.com',  '22 Pademba Road',         'AB+','None',         '2026-11-05'),
    ('Mohamed Jalloh',  37,'Male',  '076-567890','mohamed.jalloh@gmail.com','3 Circular Road',         'O-', 'Asthma',       '2026-11-06'),
    ('Isatu Conteh',    52,'Female','077-678901','isatu.conteh@gmail.com',  '18 Siaka Stevens Street', 'A-', 'Arthritis',    '2026-11-09'),
    ('Abdul Rahman Turay',9,'Male', '078-789012','turay.family@email.com',  '5 Tower Hill',            'B-', 'None',         '2026-11-10'),
    ('Hawa Mansaray',   41,'Female','079-890123','hawa.mansaray@gmail.com', '31 Fourah Bay Road',      'O+', 'Hypertension', '2026-11-11');

-- Appointments
INSERT INTO appointments (patient_id, doctor_id, type_id, appt_date, appt_time, status, notes)
SELECT p.patient_id, d.doctor_id, t.type_id, v.d::date, v.t::time, v.s, v.n
FROM (VALUES
    ('P1001','Dr. Sarah Jallow','Consultation',    '2026-11-27','10:30','Booked',   'Routine Consultation'),
    ('P1002','Dr. Kamara',      'Follow-up',       '2026-11-27','11:00','Completed','Blood pressure check'),
    ('P1003','Dr. Sesay',       'Consultation',    '2026-11-28','09:00','Cancelled','Diabetes review'),
    ('P1004','Dr. Bah',         'Consultation',    '2026-11-28','14:00','Booked',   'General checkup'),
    ('P1005','Dr. Jalloh',      'Consultation',    '2026-11-29','08:30','Completed','Asthma review'),
    ('P1006','Dr. Sarah Jallow','Routine Check-up','2026-11-30','09:30','Booked',   'Joint pain review'),
    ('P1007','Dr. Thomas',      'Routine Check-up','2026-11-30','10:00','Booked',   'Child wellness visit'),
    ('P1008','Dr. Conteh',      'Specialist Referral','2026-12-01','11:30','Booked','Cardiology referral')
) AS v(pid, doc, typ, d, t, s, n)
JOIN patients          p ON p.patient_id = v.pid
JOIN doctors           d ON d.full_name  = v.doc
JOIN appointment_types t ON t.type_name  = v.typ
ORDER BY v.pid;      -- A001 = P1001, A002 = P1002 ...

-- Application users.  Passwords are bcrypt-hashed by pgcrypto, never stored plain.
INSERT INTO app_users (username, password_hash, role) VALUES
    ('admin',  crypt('admin123',   gen_salt('bf')), 'admin'),
    ('doctor', crypt('doc2025',    gen_salt('bf')), 'doctor'),
    ('nurse',  crypt('nurse2025',  gen_salt('bf')), 'nurse'),
    ('group1', crypt('group1pass', gen_salt('bf')), 'staff');

-- The sample inserts above fired the audit triggers only if 06_triggers.sql was
-- already loaded; clear any noise so the log starts clean after setup.
TRUNCATE audit_log RESTART IDENTITY;
