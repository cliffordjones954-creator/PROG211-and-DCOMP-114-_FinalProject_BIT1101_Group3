-- =============================================================================
-- File 06 : triggers
-- =============================================================================

-- ---------------------------------------------------------------------------
-- 1. Normalise patient data before it is stored
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION trg_fn_patient_normalise() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    NEW.full_name         := regexp_replace(trim(NEW.full_name), '\s+', ' ', 'g');
    NEW.email             := NULLIF(lower(trim(COALESCE(NEW.email,''))), '');
    NEW.phone             := trim(NEW.phone);
    NEW.medical_condition := COALESCE(NULLIF(trim(NEW.medical_condition),''), 'None');
    NEW.blood_group       := NULLIF(trim(COALESCE(NEW.blood_group,'')), '');
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_patient_normalise ON patients;
CREATE TRIGGER trg_patient_normalise
    BEFORE INSERT OR UPDATE ON patients
    FOR EACH ROW EXECUTE FUNCTION trg_fn_patient_normalise();

-- ---------------------------------------------------------------------------
-- 2. Appointment status guard: finished/cancelled appointments are frozen
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION trg_fn_appt_status_guard() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.status = 'Cancelled' THEN
        RAISE EXCEPTION 'Appointment % is cancelled and can no longer be changed.', OLD.appointment_id;
    END IF;
    IF OLD.status = 'Completed' AND NEW.status = 'Cancelled' THEN
        RAISE EXCEPTION 'A completed appointment cannot be cancelled.';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_appt_status_guard ON appointments;
CREATE TRIGGER trg_appt_status_guard
    BEFORE UPDATE ON appointments
    FOR EACH ROW EXECUTE FUNCTION trg_fn_appt_status_guard();

-- ---------------------------------------------------------------------------
-- 3. Audit trail for patients and appointments
-- ---------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION trg_fn_audit() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    v_id      TEXT;
    v_details TEXT;
BEGIN
    IF TG_TABLE_NAME = 'patients' THEN
        v_id := COALESCE(NEW.patient_id, OLD.patient_id);
        v_details := CASE TG_OP
            WHEN 'INSERT' THEN 'Registered ' || NEW.full_name
            WHEN 'UPDATE' THEN 'Updated '   || NEW.full_name
            ELSE               'Deleted '   || OLD.full_name END;
    ELSE
        v_id := COALESCE(NEW.appointment_id, OLD.appointment_id);
        v_details := CASE TG_OP
            WHEN 'INSERT' THEN 'Booked for '  || NEW.patient_id || ' on ' || NEW.appt_date
            WHEN 'UPDATE' THEN 'Status '      || OLD.status || ' -> ' || NEW.status
            ELSE               'Deleted appointment of ' || OLD.patient_id END;
    END IF;

    INSERT INTO audit_log (table_name, action, record_id, details)
    VALUES (TG_TABLE_NAME, TG_OP, v_id, v_details);

    RETURN COALESCE(NEW, OLD);
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_patients ON patients;
CREATE TRIGGER trg_audit_patients
    AFTER INSERT OR UPDATE OR DELETE ON patients
    FOR EACH ROW EXECUTE FUNCTION trg_fn_audit();

DROP TRIGGER IF EXISTS trg_audit_appointments ON appointments;
CREATE TRIGGER trg_audit_appointments
    AFTER INSERT OR UPDATE OR DELETE ON appointments
    FOR EACH ROW EXECUTE FUNCTION trg_fn_audit();
