-- =============================================================================
-- Runs the complete AuraClinic database build, in order.
--   cd database
--   psql -U postgres -f setup_all.sql
-- =============================================================================
\set ON_ERROR_STOP on
\i 00_create_database.sql
\connect auraclinic
\i 01_schema.sql
\i 02_sample_data.sql
\i 03_views.sql
\i 04_indexes.sql
\i 05_functions_procedures.sql
\i 06_triggers.sql
\i 07_permissions.sql
\i 11_roles.sql
\echo 'AuraClinic database ready.'
