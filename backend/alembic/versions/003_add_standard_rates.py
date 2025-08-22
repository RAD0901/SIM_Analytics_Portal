"""Add standard rates table

Revision ID: 003_add_standard_rates
Revises: 002_update_merge_option_enum
Create Date: 2025-08-18 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '003_add_standard_rates'
down_revision = '002_update_merge_option_enum'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create provider_type enum if it doesn't exist
    provider_type_enum = postgresql.ENUM('MTN', 'VODACOM', name='providertype')
    provider_type_enum.create(op.get_bind(), checkfirst=True)
    
    # Create standard_rates table
    op.create_table('standard_rates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('is_deleted', sa.Boolean(), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('provider', sa.Enum('MTN', 'VODACOM', name='providertype'), nullable=False),
        sa.Column('monthly_rate', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('effective_date', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('updated_by', postgresql.UUID(as_uuid=True), nullable=False),
        sa.CheckConstraint('monthly_rate > 0', name='ck_monthly_rate_positive'),
        sa.ForeignKeyConstraint(['updated_by'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('provider')
    )
    
    # Create indexes
    op.create_index('idx_standard_rates_provider', 'standard_rates', ['provider'])
    
    # Insert default rates from CSV
    op.execute("""
        INSERT INTO standard_rates (id, provider, monthly_rate, notes, updated_by, is_deleted) 
        SELECT 
            gen_random_uuid(),
            'MTN'::providertype,
            3.80,
            'Initial rate from standard rates CSV',
            (SELECT id FROM users WHERE email LIKE '%admin%' LIMIT 1),
            false
        WHERE NOT EXISTS (SELECT 1 FROM standard_rates WHERE provider = 'MTN');
    """)
    
    op.execute("""
        INSERT INTO standard_rates (id, provider, monthly_rate, notes, updated_by, is_deleted) 
        SELECT 
            gen_random_uuid(),
            'VODACOM'::providertype,
            4.26,
            'Initial rate from standard rates CSV',
            (SELECT id FROM users WHERE email LIKE '%admin%' LIMIT 1),
            false
        WHERE NOT EXISTS (SELECT 1 FROM standard_rates WHERE provider = 'VODACOM');
    """)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('idx_standard_rates_provider', table_name='standard_rates')
    
    # Drop table
    op.drop_table('standard_rates')
    
    # Drop enum (only if not used elsewhere)
    # provider_type_enum = postgresql.ENUM(name='providertype')
    # provider_type_enum.drop(op.get_bind(), checkfirst=True)
