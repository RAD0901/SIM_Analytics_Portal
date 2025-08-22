-- Database initialization script for SIM Analytics Platform
-- This script runs before the application starts and should only contain
-- essential database setup that doesn't depend on application tables

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create a function to update updated_at timestamp
-- This function can be created before tables exist
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Note: Tables, indexes, and other schema elements will be created
-- by Alembic migrations when the backend application starts
