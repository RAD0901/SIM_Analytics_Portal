-- Initialize SIM Analytics Database
-- This script sets up initial database configuration

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- Create custom types
CREATE TYPE provider_type AS ENUM ('MTN', 'Vodacom');
CREATE TYPE sim_status AS ENUM ('Active', 'Provisioned', 'Canceled', 'Suspended');
CREATE TYPE user_role AS ENUM ('Admin', 'Analyst', 'Viewer');
CREATE TYPE batch_status AS ENUM ('pending', 'processing', 'completed', 'failed');
CREATE TYPE merge_option AS ENUM ('sim-only', 'sim-and-cell');
CREATE TYPE analysis_type AS ENUM ('cancelled-sims', 'active-not-linked', 'provider-only', 'techtool-only');
CREATE TYPE report_type AS ENUM ('excel', 'csv');
CREATE TYPE report_status AS ENUM ('generating', 'completed', 'failed');

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';
