-- Role-based access. Run once, after files 00-07, as postgres.
ALTER TABLE app_users ADD COLUMN IF NOT EXISTS doctor_id INT REFERENCES doctors(doctor_id);
UPDATE app_users SET doctor_id = (SELECT doctor_id FROM doctors WHERE full_name='Dr. Sarah Jallow')
 WHERE username='doctor';

DROP FUNCTION IF EXISTS fn_authenticate(TEXT, TEXT);
CREATE FUNCTION fn_authenticate(p_username TEXT, p_password TEXT)
RETURNS TABLE (username VARCHAR, role VARCHAR, doctor VARCHAR)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public AS $$
    SELECT u.username, u.role, d.full_name
    FROM app_users u LEFT JOIN doctors d USING (doctor_id)
    WHERE u.username = lower(trim(p_username)) AND u.is_active
      AND u.password_hash = crypt(p_password, u.password_hash);
$$;

CREATE OR REPLACE FUNCTION fn_list_users()
RETURNS TABLE (username VARCHAR, role VARCHAR, doctor VARCHAR, is_active BOOLEAN)
LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
    SELECT u.username, u.role, d.full_name, u.is_active
    FROM app_users u LEFT JOIN doctors d USING (doctor_id) ORDER BY u.username;
$$;

CREATE OR REPLACE FUNCTION fn_create_user(p_user TEXT, p_pass TEXT, p_role TEXT, p_doctor INT)
RETURNS VOID LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
    INSERT INTO app_users (username, password_hash, role, doctor_id)
    VALUES (lower(trim(p_user)), crypt(p_pass, gen_salt('bf')), p_role, p_doctor);
$$;

CREATE OR REPLACE FUNCTION fn_toggle_user(p_user TEXT)
RETURNS VOID LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
    UPDATE app_users SET is_active = NOT is_active WHERE username = p_user;
$$;

REVOKE ALL ON FUNCTION fn_authenticate(TEXT,TEXT), fn_list_users(),
    fn_create_user(TEXT,TEXT,TEXT,INT), fn_toggle_user(TEXT) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION fn_authenticate(TEXT,TEXT), fn_list_users(),
    fn_create_user(TEXT,TEXT,TEXT,INT), fn_toggle_user(TEXT) TO aura_app;
