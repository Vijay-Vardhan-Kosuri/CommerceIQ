-- Create dedicated read-only role for the SQL Analytics Workspace
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'ecom_readonly') THEN
        CREATE ROLE ecom_readonly WITH LOGIN PASSWORD 'ecom_readonly_password' NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE ecommerce_analytics TO ecom_readonly;
GRANT USAGE ON SCHEMA public TO ecom_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO ecom_readonly;

-- Prevent read-only role from creating objects or modifying anything
REVOKE CREATE ON SCHEMA public FROM ecom_readonly;
