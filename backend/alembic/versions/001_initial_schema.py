"""empty message

Revision ID: 001_initial_schema
Revises: 
Create Date: 2025-07-01 10:00:00.000000

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create custom types
    provider_type = postgresql.ENUM("MTN", "Vodacom", name="provider_type")
    provider_type.create(op.get_bind())

    sim_status = postgresql.ENUM(
        "Active", "Provisioned", "Canceled", "Suspended", name="sim_status"
    )
    sim_status.create(op.get_bind())

    user_role = postgresql.ENUM("Admin", "Analyst", "Viewer", name="user_role")
    user_role.create(op.get_bind())

    batch_status = postgresql.ENUM(
        "pending", "processing", "completed", "failed", name="batch_status"
    )
    batch_status.create(op.get_bind())

    merge_option = postgresql.ENUM("sim-only", "sim-and-cell", name="merge_option")
    merge_option.create(op.get_bind())

    analysis_type = postgresql.ENUM(
        "cancelled-sims",
        "active-not-linked",
        "provider-only",
        "techtool-only",
        name="analysis_type",
    )
    analysis_type.create(op.get_bind())

    report_type = postgresql.ENUM("excel", "csv", name="report_type")
    report_type.create(op.get_bind())

    report_status = postgresql.ENUM(
        "generating", "completed", "failed", name="report_status"
    )
    report_status.create(op.get_bind())

    # Create roles table
    op.create_table(
        "roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "name",
            sa.Enum("Admin", "Analyst", "Viewer", name="user_role"),
            nullable=False,
        ),
        sa.Column("description", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    # Create permissions table
    op.create_table(
        "permissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("resource", sa.String(length=50), nullable=False),
        sa.Column("action", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("resource", "action", name="uq_permission_resource_action"),
    )

    # Create role_permissions table
    op.create_table(
        "role_permissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("permission_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["permission_id"],
            ["permissions.id"],
        ),
        sa.ForeignKeyConstraint(
            ["role_id"],
            ["roles.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("role_id", "permission_id", name="uq_role_permission"),
    )

    # Create users table
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["role_id"],
            ["roles.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=False)

    # Create import_batches table
    op.create_table(
        "import_batches",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("batch_type", sa.String(length=20), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("file_path", sa.String(length=500), nullable=False),
        sa.Column(
            "provider", sa.Enum("MTN", "Vodacom", name="provider_type"), nullable=True
        ),
        sa.Column("record_count", sa.Integer(), nullable=False),
        sa.Column("processed_count", sa.Integer(), nullable=False),
        sa.Column("error_count", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "pending", "processing", "completed", "failed", name="batch_status"
            ),
            nullable=False,
        ),
        sa.Column(
            "merge_option",
            sa.Enum("sim-only", "sim-and-cell", name="merge_option"),
            nullable=True,
        ),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("uploaded_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "(batch_type = 'provider' AND provider IS NOT NULL) OR (batch_type = 'techtool' AND provider IS NULL)",
            name="ck_provider_batch_type",
        ),
        sa.ForeignKeyConstraint(
            ["uploaded_by"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_import_batch_status", "import_batches", ["status"], unique=False
    )
    op.create_index(
        "idx_import_batch_type_provider",
        "import_batches",
        ["batch_type", "provider"],
        unique=False,
    )

    # Create provider_data table
    op.create_table(
        "provider_data",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sim_number", sa.String(length=20), nullable=False),
        sa.Column("cell_number", sa.String(length=20), nullable=False),
        sa.Column(
            "provider", sa.Enum("MTN", "Vodacom", name="provider_type"), nullable=False
        ),
        sa.Column("raw_sim_number", sa.String(length=50), nullable=True),
        sa.Column("raw_cell_number", sa.String(length=50), nullable=True),
        sa.Column("batch_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("row_number", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["batch_id"],
            ["import_batches.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "sim_number", "cell_number", "batch_id", name="uq_provider_sim_cell_batch"
        ),
    )
    op.create_index(
        "idx_provider_batch_provider",
        "provider_data",
        ["batch_id", "provider"],
        unique=False,
    )
    op.create_index(
        "idx_provider_sim_cell",
        "provider_data",
        ["sim_number", "cell_number"],
        unique=False,
    )
    op.create_index(
        "idx_provider_sim_only", "provider_data", ["sim_number"], unique=False
    )
    op.create_index(
        op.f("ix_provider_data_cell_number"),
        "provider_data",
        ["cell_number"],
        unique=False,
    )
    op.create_index(
        op.f("ix_provider_data_sim_number"),
        "provider_data",
        ["sim_number"],
        unique=False,
    )

    # Create techtool_data table
    op.create_table(
        "techtool_data",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sim_number", sa.String(length=20), nullable=False),
        sa.Column("cell_number", sa.String(length=20), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "Active", "Provisioned", "Canceled", "Suspended", name="sim_status"
            ),
            nullable=False,
        ),
        sa.Column("customer", sa.String(length=255), nullable=True),
        sa.Column("date_added", sa.DateTime(timezone=True), nullable=False),
        sa.Column("date_removed", sa.DateTime(timezone=True), nullable=True),
        sa.Column("raw_sim_number", sa.String(length=50), nullable=True),
        sa.Column("raw_cell_number", sa.String(length=50), nullable=True),
        sa.Column("batch_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("row_number", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["batch_id"],
            ["import_batches.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "sim_number", "cell_number", "batch_id", name="uq_techtool_sim_cell_batch"
        ),
    )
    op.create_index(
        "idx_techtool_batch_status",
        "techtool_data",
        ["batch_id", "status"],
        unique=False,
    )
    op.create_index(
        "idx_techtool_customer", "techtool_data", ["customer"], unique=False
    )
    op.create_index(
        "idx_techtool_sim_cell",
        "techtool_data",
        ["sim_number", "cell_number"],
        unique=False,
    )
    op.create_index(
        "idx_techtool_sim_only", "techtool_data", ["sim_number"], unique=False
    )
    op.create_index("idx_techtool_status", "techtool_data", ["status"], unique=False)
    op.create_index(
        op.f("ix_techtool_data_cell_number"),
        "techtool_data",
        ["cell_number"],
        unique=False,
    )
    op.create_index(
        op.f("ix_techtool_data_sim_number"),
        "techtool_data",
        ["sim_number"],
        unique=False,
    )

    # Create analysis_results table
    op.create_table(
        "analysis_results",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "analysis_type",
            sa.Enum(
                "cancelled-sims",
                "active-not-linked",
                "provider-only",
                "techtool-only",
                name="analysis_type",
            ),
            nullable=False,
        ),
        sa.Column("sim_number", sa.String(length=20), nullable=False),
        sa.Column("cell_number", sa.String(length=20), nullable=False),
        sa.Column(
            "provider", sa.Enum("MTN", "Vodacom", name="provider_type"), nullable=True
        ),
        sa.Column(
            "status",
            sa.Enum(
                "Active", "Provisioned", "Canceled", "Suspended", name="sim_status"
            ),
            nullable=True,
        ),
        sa.Column("customer", sa.String(length=255), nullable=True),
        sa.Column("date_added", sa.DateTime(timezone=True), nullable=True),
        sa.Column("date_removed", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "potential_savings", sa.Numeric(precision=10, scale=2), nullable=True
        ),
        sa.Column("batch_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider_batch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("techtool_batch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["batch_id"],
            ["import_batches.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_analysis_batch_type",
        "analysis_results",
        ["batch_id", "analysis_type"],
        unique=False,
    )
    op.create_index(
        "idx_analysis_savings", "analysis_results", ["potential_savings"], unique=False
    )
    op.create_index(
        "idx_analysis_sim_cell",
        "analysis_results",
        ["sim_number", "cell_number"],
        unique=False,
    )
    op.create_index(
        "idx_analysis_type_provider",
        "analysis_results",
        ["analysis_type", "provider"],
        unique=False,
    )
    op.create_index(
        op.f("ix_analysis_results_cell_number"),
        "analysis_results",
        ["cell_number"],
        unique=False,
    )
    op.create_index(
        op.f("ix_analysis_results_sim_number"),
        "analysis_results",
        ["sim_number"],
        unique=False,
    )

    # Create report_history table
    op.create_table(
        "report_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "report_type", sa.Enum("excel", "csv", name="report_type"), nullable=False
        ),
        sa.Column(
            "status",
            sa.Enum("generating", "completed", "failed", name="report_status"),
            nullable=False,
        ),
        sa.Column("file_path", sa.String(length=500), nullable=True),
        sa.Column("download_url", sa.String(length=500), nullable=True),
        sa.Column("file_size", sa.Integer(), nullable=True),
        sa.Column("parameters", sa.Text(), nullable=True),
        sa.Column("generated_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("downloaded_count", sa.Integer(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["generated_by"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_report_status_expires",
        "report_history",
        ["status", "expires_at"],
        unique=False,
    )
    op.create_index(
        "idx_report_user_created",
        "report_history",
        ["generated_by", "created_at"],
        unique=False,
    )

    # Create audit_logs table
    op.create_table(
        "audit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("table_name", sa.String(length=100), nullable=False),
        sa.Column("record_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("action", sa.String(length=20), nullable=False),
        sa.Column("old_values", sa.Text(), nullable=True),
        sa.Column("new_values", sa.Text(), nullable=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("ip_address", sa.String(length=45), nullable=True),
        sa.Column("user_agent", sa.String(length=500), nullable=True),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_audit_created_at", "audit_logs", ["created_at"], unique=False)
    op.create_index(
        "idx_audit_table_record",
        "audit_logs",
        ["table_name", "record_id"],
        unique=False,
    )
    op.create_index(
        "idx_audit_user_action", "audit_logs", ["user_id", "action"], unique=False
    )

    # Create dashboard_metrics table
    op.create_table(
        "dashboard_metrics",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("metric_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("total_cancelled_sims", sa.Integer(), nullable=True),
        sa.Column("total_active_not_linked", sa.Integer(), nullable=True),
        sa.Column("total_provider_only", sa.Integer(), nullable=True),
        sa.Column("total_techtool_only", sa.Integer(), nullable=True),
        sa.Column(
            "potential_monthly_savings",
            sa.Numeric(precision=12, scale=2),
            nullable=True,
        ),
        sa.Column("last_import_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("mtn_sim_count", sa.Integer(), nullable=True),
        sa.Column("vodacom_sim_count", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("metric_date", name="uq_dashboard_metrics_date"),
    )
    op.create_index(
        "idx_dashboard_metrics_date", "dashboard_metrics", ["metric_date"], unique=False
    )

    # Create trigger for updated_at timestamp
    op.execute(
        """
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ language 'plpgsql';
    """
    )

    # Add triggers to all tables with updated_at column
    tables_with_updated_at = [
        "roles",
        "permissions",
        "role_permissions",
        "users",
        "import_batches",
        "provider_data",
        "techtool_data",
        "analysis_results",
        "report_history",
        "audit_logs",
    ]

    for table in tables_with_updated_at:
        op.execute(
            f"""
            CREATE TRIGGER update_{table}_updated_at
            BEFORE UPDATE ON {table}
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
        """
        )


def downgrade() -> None:
    # Drop triggers
    tables_with_updated_at = [
        "roles",
        "permissions",
        "role_permissions",
        "users",
        "import_batches",
        "provider_data",
        "techtool_data",
        "analysis_results",
        "report_history",
        "audit_logs",
    ]

    for table in tables_with_updated_at:
        op.execute(f"DROP TRIGGER IF EXISTS update_{table}_updated_at ON {table}")

    op.execute("DROP FUNCTION IF EXISTS update_updated_at_column()")

    # Drop tables in reverse order
    op.drop_table("dashboard_metrics")
    op.drop_table("audit_logs")
    op.drop_table("report_history")
    op.drop_table("analysis_results")
    op.drop_table("techtool_data")
    op.drop_table("provider_data")
    op.drop_table("import_batches")
    op.drop_table("users")
    op.drop_table("role_permissions")
    op.drop_table("permissions")
    op.drop_table("roles")

    # Drop custom types
    op.execute("DROP TYPE IF EXISTS report_status")
    op.execute("DROP TYPE IF EXISTS report_type")
    op.execute("DROP TYPE IF EXISTS analysis_type")
    op.execute("DROP TYPE IF EXISTS merge_option")
    op.execute("DROP TYPE IF EXISTS batch_status")
    op.execute("DROP TYPE IF EXISTS user_role")
    op.execute("DROP TYPE IF EXISTS sim_status")
    op.execute("DROP TYPE IF EXISTS provider_type")
