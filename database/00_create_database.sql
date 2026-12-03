-- =============================================================================
--  AuraClinic Healthcare Management System  |  PostgreSQL backend
--  File : 00_create_database.sql
--  Run  : as a PostgreSQL superuser, connected to the default "postgres" DB
--         psql -U postgres -f 00_create_database.sql
--  Does : creates the application role and the "auraclinic" database.
-- =============================================================================

-- Application role (least privilege - it is NOT a superuser and owns no DDL
-- rights beyond what 07_permissions.sql grants).
-- !! Change this password before using the database anywhere real, and put the
-- !! same value in your .env file (AURA_DB_PASSWORD).
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'aura_app') THEN
        CREATE ROLE aura_app LOGIN PASSWORD 'Group 3'
            NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
END
$$;

-- CREATE DATABASE cannot run inside a transaction block / DO block, so we use
-- psql's \gexec to make the statement conditional (idempotent).
SELECT 'CREATE DATABASE auraclinic OWNER postgres ENCODING ''UTF8'''
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'auraclinic')
\gexec

COMMENT ON DATABASE auraclinic IS
    'AuraClinic Healthcare Management System - patient records and appointments';
