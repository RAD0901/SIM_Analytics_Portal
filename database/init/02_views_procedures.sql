"""
Materialized Views for Dashboard Metrics
Optimized queries for real-time dashboard performance
"""

-- Create materialized view for dashboard metrics
CREATE MATERIALIZED VIEW IF NOT EXISTS dashboard_metrics_view AS
WITH latest_batches AS (
    -- Get the most recent completed import batches
    SELECT 
        id,
        batch_type,
        provider,
        completed_at,
        ROW_NUMBER() OVER (PARTITION BY batch_type, provider ORDER BY completed_at DESC) as rn
    FROM import_batches 
    WHERE status = 'completed' 
    AND is_deleted = false
),
analysis_summary AS (
    SELECT 
        analysis_type,
        provider,
        COUNT(*) as count,
        SUM(potential_savings) as total_savings
    FROM analysis_results ar
    JOIN import_batches ib ON ar.batch_id = ib.id
    WHERE ar.is_deleted = false 
    AND ib.status = 'completed'
    AND ib.completed_at >= CURRENT_DATE - INTERVAL '30 days'  -- Last 30 days
    GROUP BY analysis_type, provider
),
monthly_trends AS (
    SELECT 
        DATE_TRUNC('month', ib.completed_at) as month,
        COUNT(CASE WHEN ar.analysis_type = 'cancelled-sims' THEN 1 END) as cancelled_sims,
        SUM(CASE WHEN ar.analysis_type = 'cancelled-sims' THEN ar.potential_savings ELSE 0 END) as monthly_savings
    FROM analysis_results ar
    JOIN import_batches ib ON ar.batch_id = ib.id
    WHERE ar.is_deleted = false 
    AND ib.status = 'completed'
    AND ib.completed_at >= CURRENT_DATE - INTERVAL '12 months'
    GROUP BY DATE_TRUNC('month', ib.completed_at)
    ORDER BY month
)
SELECT 
    CURRENT_TIMESTAMP as metric_date,
    COALESCE(SUM(CASE WHEN as1.analysis_type = 'cancelled-sims' THEN as1.count END), 0) as total_cancelled_sims,
    COALESCE(SUM(CASE WHEN as1.analysis_type = 'active-not-linked' THEN as1.count END), 0) as total_active_not_linked,
    COALESCE(SUM(CASE WHEN as1.analysis_type = 'provider-only' THEN as1.count END), 0) as total_provider_only,
    COALESCE(SUM(CASE WHEN as1.analysis_type = 'techtool-only' THEN as1.count END), 0) as total_techtool_only,
    COALESCE(SUM(CASE WHEN as1.analysis_type = 'cancelled-sims' THEN as1.total_savings END), 0) as potential_monthly_savings,
    (SELECT MAX(completed_at) FROM latest_batches WHERE rn = 1) as last_import_date,
    COALESCE(SUM(CASE WHEN as1.provider = 'MTN' THEN as1.count END), 0) as mtn_sim_count,
    COALESCE(SUM(CASE WHEN as1.provider = 'Vodacom' THEN as1.count END), 0) as vodacom_sim_count
FROM analysis_summary as1;

-- Create indexes on the materialized view
CREATE UNIQUE INDEX IF NOT EXISTS idx_dashboard_metrics_view_date 
ON dashboard_metrics_view (metric_date);

-- Create function to refresh dashboard metrics
CREATE OR REPLACE FUNCTION refresh_dashboard_metrics()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_metrics_view;
END;
$$ LANGUAGE plpgsql;

-- Create stored procedure for SIM analysis
CREATE OR REPLACE FUNCTION analyze_sim_discrepancies(
    p_provider_batch_id UUID,
    p_techtool_batch_id UUID
)
RETURNS TABLE (
    analysis_type TEXT,
    sim_count BIGINT,
    potential_savings NUMERIC
) AS $$
BEGIN
    -- Clear existing analysis results for these batches
    DELETE FROM analysis_results 
    WHERE provider_batch_id = p_provider_batch_id 
    OR techtool_batch_id = p_techtool_batch_id;

    -- Cancelled SIMs: In TechTool as Canceled but still in Provider data
    INSERT INTO analysis_results (
        analysis_type, sim_number, cell_number, provider, status, 
        customer, date_added, date_removed, potential_savings,
        batch_id, provider_batch_id, techtool_batch_id
    )
    SELECT 
        'cancelled-sims'::analysis_type,
        tt.sim_number,
        tt.cell_number,
        pd.provider,
        tt.status,
        tt.customer,
        tt.date_added,
        tt.date_removed,
        15.00, -- Default monthly rate
        p_provider_batch_id, -- Use provider batch as main batch
        p_provider_batch_id,
        p_techtool_batch_id
    FROM techtool_data tt
    INNER JOIN provider_data pd ON (
        tt.sim_number = pd.sim_number AND tt.cell_number = pd.cell_number
    )
    WHERE tt.batch_id = p_techtool_batch_id
    AND pd.batch_id = p_provider_batch_id
    AND tt.status = 'Canceled'
    AND tt.is_deleted = false
    AND pd.is_deleted = false;

    -- Active Not Linked: Active in TechTool but no customer assigned
    INSERT INTO analysis_results (
        analysis_type, sim_number, cell_number, status, 
        customer, date_added, batch_id, techtool_batch_id
    )
    SELECT 
        'active-not-linked'::analysis_type,
        sim_number,
        cell_number,
        status,
        customer,
        date_added,
        p_techtool_batch_id,
        p_techtool_batch_id
    FROM techtool_data
    WHERE batch_id = p_techtool_batch_id
    AND status = 'Active'
    AND (customer IS NULL OR customer = '')
    AND is_deleted = false;

    -- Provider-Only SIMs: In Provider data but not in TechTool
    INSERT INTO analysis_results (
        analysis_type, sim_number, cell_number, provider,
        batch_id, provider_batch_id
    )
    SELECT 
        'provider-only'::analysis_type,
        pd.sim_number,
        pd.cell_number,
        pd.provider,
        p_provider_batch_id,
        p_provider_batch_id
    FROM provider_data pd
    LEFT JOIN techtool_data tt ON (
        pd.sim_number = tt.sim_number AND pd.cell_number = tt.cell_number
        AND tt.batch_id = p_techtool_batch_id
        AND tt.is_deleted = false
    )
    WHERE pd.batch_id = p_provider_batch_id
    AND pd.is_deleted = false
    AND tt.id IS NULL;

    -- TechTool-Only SIMs: Active/Provisioned in TechTool but not in Provider data
    INSERT INTO analysis_results (
        analysis_type, sim_number, cell_number, status,
        customer, date_added, batch_id, techtool_batch_id
    )
    SELECT 
        'techtool-only'::analysis_type,
        tt.sim_number,
        tt.cell_number,
        tt.status,
        tt.customer,
        tt.date_added,
        p_techtool_batch_id,
        p_techtool_batch_id
    FROM techtool_data tt
    LEFT JOIN provider_data pd ON (
        tt.sim_number = pd.sim_number AND tt.cell_number = pd.cell_number
        AND pd.batch_id = p_provider_batch_id
        AND pd.is_deleted = false
    )
    WHERE tt.batch_id = p_techtool_batch_id
    AND tt.status IN ('Active', 'Provisioned')
    AND tt.is_deleted = false
    AND pd.id IS NULL;

    -- Return summary results
    RETURN QUERY
    SELECT 
        ar.analysis_type::TEXT,
        COUNT(*)::BIGINT as sim_count,
        SUM(COALESCE(ar.potential_savings, 0))::NUMERIC as potential_savings
    FROM analysis_results ar
    WHERE ar.provider_batch_id = p_provider_batch_id 
    OR ar.techtool_batch_id = p_techtool_batch_id
    GROUP BY ar.analysis_type
    ORDER BY ar.analysis_type;
END;
$$ LANGUAGE plpgsql;

-- Create function to cleanup old data
CREATE OR REPLACE FUNCTION cleanup_old_data(days_to_keep INTEGER DEFAULT 90)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER := 0;
BEGIN
    -- Soft delete old import batches and related data
    UPDATE import_batches 
    SET is_deleted = true, deleted_at = CURRENT_TIMESTAMP
    WHERE created_at < CURRENT_DATE - INTERVAL '1 day' * days_to_keep
    AND is_deleted = false;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    -- Soft delete related provider data
    UPDATE provider_data 
    SET is_deleted = true, deleted_at = CURRENT_TIMESTAMP
    WHERE batch_id IN (
        SELECT id FROM import_batches 
        WHERE is_deleted = true 
        AND deleted_at >= CURRENT_TIMESTAMP - INTERVAL '1 hour'
    )
    AND is_deleted = false;
    
    -- Soft delete related techtool data
    UPDATE techtool_data 
    SET is_deleted = true, deleted_at = CURRENT_TIMESTAMP
    WHERE batch_id IN (
        SELECT id FROM import_batches 
        WHERE is_deleted = true 
        AND deleted_at >= CURRENT_TIMESTAMP - INTERVAL '1 hour'
    )
    AND is_deleted = false;
    
    -- Soft delete related analysis results
    UPDATE analysis_results 
    SET is_deleted = true, deleted_at = CURRENT_TIMESTAMP
    WHERE batch_id IN (
        SELECT id FROM import_batches 
        WHERE is_deleted = true 
        AND deleted_at >= CURRENT_TIMESTAMP - INTERVAL '1 hour'
    )
    AND is_deleted = false;
    
    -- Hard delete old audit logs (keep audit trail shorter)
    DELETE FROM audit_logs 
    WHERE created_at < CURRENT_DATE - INTERVAL '1 day' * (days_to_keep / 2);
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;
