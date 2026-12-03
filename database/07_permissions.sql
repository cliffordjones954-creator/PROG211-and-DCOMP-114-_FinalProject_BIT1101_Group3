-- =============================================================================
-- File 07 : least-privilege permissions for the application role (aura_app)
-- The GUI connects as aura_app, never as a superuser.
-- =============================================================================
GRANT CONNECT ON DATABASE auraclinic TO aura_app;
GRANT USAGE   ON SCHEMA public TO aura_app;

GRANT SELECT                          ON blood_groups, departments, appointment_types, doctors TO aura_app;
GRANT SELECT, INSERT, UPDATE, DELETE  ON patients, appointments TO aura_app;
GRANT SELECT, INSERT                  ON audit_log TO aura_app;
GRANT SELECT                          ON v_patients, v_appointment_records, v_appointment_summary,
                                         v_doctor_workload, v_blood_group_stats TO aura_app;
GRANT USAGE ON SEQUENCE patient_seq, appointment_seq, audit_log_log_id_seq TO aura_app;

GRANT EXECUTE ON FUNCTION fn_authenticate(TEXT, TEXT),
                          fn_slot_availability(INT, DATE, VARCHAR),
                          fn_active_appointments(VARCHAR),
                          fn_book_appointment(VARCHAR, INT, INT, DATE, TIME, VARCHAR) TO aura_app;
GRANT EXECUTE ON PROCEDURE sp_cancel_appointment(VARCHAR),
                           sp_complete_appointment(VARCHAR),
                           sp_reassign_doctor_day(INT, INT, DATE) TO aura_app;
-- app_users is deliberately NOT readable by aura_app: logins go through
-- fn_authenticate (SECURITY DEFINER) so password hashes are never exposed.
