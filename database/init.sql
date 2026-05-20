-- Bootstrap: creates application databases if they don't already exist.
-- Runs once via Docker's postgres entrypoint initdb.
-- Actual schema is managed by Alembic migrations.

SELECT 'CREATE DATABASE marketplace'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'marketplace')\gexec

SELECT 'CREATE DATABASE marketplace_test'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'marketplace_test')\gexec
