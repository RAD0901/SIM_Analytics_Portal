"""Update merge_option enum to only include sim-and-cell

Revision ID: 002_update_merge_option_enum
Revises: 001_initial_schema
Create Date: 2025-01-18 10:00:00.000000

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "002_update_merge_option_enum"
down_revision = "001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Update any existing records to use sim-and-cell
    op.execute(
        "UPDATE import_batches SET merge_option = 'sim-and-cell' WHERE merge_option = 'sim-only'"
    )

    # Drop the old enum values and recreate with only sim-and-cell
    # First, temporarily change columns to use text
    op.execute("ALTER TABLE import_batches ALTER COLUMN merge_option TYPE TEXT")

    # Drop the old enum type
    op.execute("DROP TYPE IF EXISTS merge_option")

    # Create new enum type with only sim-and-cell
    new_merge_option = postgresql.ENUM("sim-and-cell", name="merge_option")
    new_merge_option.create(op.get_bind())

    # Update the column to use the new enum
    op.execute(
        "ALTER TABLE import_batches ALTER COLUMN merge_option TYPE merge_option USING merge_option::merge_option"
    )


def downgrade() -> None:
    # Revert to original enum with both options
    op.execute("ALTER TABLE import_batches ALTER COLUMN merge_option TYPE TEXT")
    op.execute("DROP TYPE IF EXISTS merge_option")

    original_merge_option = postgresql.ENUM(
        "sim-only", "sim-and-cell", name="merge_option"
    )
    original_merge_option.create(op.get_bind())

    op.execute(
        "ALTER TABLE import_batches ALTER COLUMN merge_option TYPE merge_option USING merge_option::merge_option"
    )
