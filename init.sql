-- Initialize PostgreSQL database for Medical AI System
-- This script runs automatically when the postgres container starts

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Verify database creation
SELECT 'Database initialization complete' AS status;
