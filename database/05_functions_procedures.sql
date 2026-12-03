-- =============================================================================
-- File 05 : functions and stored procedures
-- =============================================================================

-- ---------------------------------------------------------------------------
-- Login check.  Returns one row (username, role) when the credentials match.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_authenticate(p_username TEXT, p_password TEXT)
RETURNS TABLE (username VARCHAR, role VARCHAR)
LANGUAGE sql STABLE SECURITY DEFINER AS $$
    SELECT u.username, u.role
    FROM   app_users u
    WHERE  u.username = lower(trim(p_username))
      AND  u.is_active
      AND  u.password_hash = crypt(p_password, u.password_hash);
$$;

-- ---------------------------------------------------------------------------
-- The fixed clinic time slots (same list the original GUI offered).
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_clinic_slots()
RETURNS TIME[] LANGUAGE sql IMMUTABLE AS $$
    SELECT ARRAY['08:00','08:30','09:00','09:30','10:00','10:30','11:00','11:30',
                 '12:00','13:00','14:00','15:00','16:00','16:30']::TIME[];
$$;

-- ---------------------------------------------------------------------------
-- Availability of every slot for a doctor on a date, also marking slots the
-- given patient is already booked for (pass NULL to ignore the patient).
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_slot_availability(p_doctor_id INT, p_date DATE,
                                                p_patient_id VARCHAR DEFAULT NULL)
RETURNS TABLE (slot TIME, slot_label TEXT, is_booked BOOLEAN)
LANGUAGE sql STABLE AS $$
    SELECT s.slot,
           to_char(s.slot, 'HH12:MI AM'),
           EXISTS (SELECT 1 FROM appointments a
                   WHERE a.appt_date = p_date AND a.appt_time = s.slot
                     AND a.status <> 'Cancelled'
                     AND (a.doctor_id = p_doctor_id
                          OR (p_patient_id IS NOT NULL AND a.patient_id = p_patient_id)))
    FROM unnest(fn_clinic_slots()) AS s(slot)
    ORDER BY s.slot;
$$;

-- ---------------------------------------------------------------------------
-- Number of non-cancelled appointments for a patient
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_active_appointments(p_patient_id VARCHAR)
RETURNS INTEGER LANGUAGE sql STABLE AS $$
    SELECT COUNT(*)::INT FROM appointments
    WHERE patient_id = p_patient_id AND status <> 'Cancelled';
$$;

-- ---------------------------------------------------------------------------
-- Book an appointment.  Validates every business rule and returns the new ID.
-- Raises a readable exception (SQLSTATE P0001) that the GUI shows to the user.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_book_appointment(
        p_patient_id VARCHAR, p_doctor_id INT, p_type_id INT,
        p_date DATE, p_time TIME, p_notes VARCHAR DEFAULT '')
RETURNS VARCHAR
LANGUAGE plpgsql AS $$
DECLARE
    v_new_id   VARCHAR;
    v_doctor   VARCHAR;
    v_patient  VARCHAR;
BEGIN
    SELECT full_name INTO v_patient FROM patients WHERE patient_id = p_patient_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Patient % does not exist.', p_patient_id;
    END IF;

    SELECT full_name INTO v_doctor FROM doctors WHERE doctor_id = p_doctor_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Doctor % does not exist.', p_doctor_id;
    END IF;

    IF NOT (p_time = ANY (fn_clinic_slots())) THEN
        RAISE EXCEPTION '% is not a valid clinic time slot.', to_char(p_time,'HH12:MI AM');
    END IF;

    IF EXISTS (SELECT 1 FROM appointments
               WHERE doctor_id = p_doctor_id AND appt_date = p_date
                 AND appt_time = p_time AND status <> 'Cancelled') THEN
        RAISE EXCEPTION '% already has an appointment at % on %.',
                        v_doctor, to_char(p_time,'HH12:MI AM'), p_date;
    END IF;

    IF EXISTS (SELECT 1 FROM appointments
               WHERE patient_id = p_patient_id AND appt_date = p_date
                 AND appt_time = p_time AND status <> 'Cancelled') THEN
        RAISE EXCEPTION '% already has an appointment at % on %.',
                        v_patient, to_char(p_time,'HH12:MI AM'), p_date;
    END IF;

    INSERT INTO appointments (patient_id, doctor_id, type_id, appt_date, appt_time, notes)
    VALUES (p_patient_id, p_doctor_id, p_type_id, p_date, p_time, COALESCE(p_notes,''))
    RETURNING appointment_id INTO v_new_id;

    RETURN v_new_id;
END;
$$;

-- ---------------------------------------------------------------------------
-- Stored procedures (CALL ...) for status changes
-- ---------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE sp_cancel_appointment(p_appointment_id VARCHAR)
LANGUAGE plpgsql AS $$
DECLARE v_status VARCHAR;
BEGIN
    SELECT status INTO v_status FROM appointments
    WHERE appointment_id = p_appointment_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Appointment % not found.', p_appointment_id;
    ELSIF v_status = 'Cancelled' THEN
        RAISE EXCEPTION 'Appointment % is already cancelled.', p_appointment_id;
    ELSIF v_status = 'Completed' THEN
        RAISE EXCEPTION 'A completed appointment cannot be cancelled.';
    END IF;
    UPDATE appointments SET status = 'Cancelled' WHERE appointment_id = p_appointment_id;
END;
$$;

CREATE OR REPLACE PROCEDURE sp_complete_appointment(p_appointment_id VARCHAR)
LANGUAGE plpgsql AS $$
DECLARE v_status VARCHAR;
BEGIN
    SELECT status INTO v_status FROM appointments
    WHERE appointment_id = p_appointment_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Appointment % not found.', p_appointment_id;
    ELSIF v_status = 'Completed' THEN
        RAISE EXCEPTION 'Appointment % is already completed.', p_appointment_id;
    ELSIF v_status = 'Cancelled' THEN
        RAISE EXCEPTION 'A cancelled appointment cannot be completed.';
    END IF;
    UPDATE appointments SET status = 'Completed' WHERE appointment_id = p_appointment_id;
END;
$$;

-- Move every Booked appointment of one doctor on a date to another doctor.
-- Uses a single transaction: if any appointment clashes, NOTHING is moved.
CREATE OR REPLACE PROCEDURE sp_reassign_doctor_day(p_from_doctor INT, p_to_doctor INT, p_date DATE)
LANGUAGE plpgsql AS $$
DECLARE v_moved INT;
BEGIN
    UPDATE appointments SET doctor_id = p_to_doctor
    WHERE doctor_id = p_from_doctor AND appt_date = p_date AND status = 'Booked';
    GET DIAGNOSTICS v_moved = ROW_COUNT;
    RAISE NOTICE '% appointment(s) reassigned.', v_moved;
END;
$$;
