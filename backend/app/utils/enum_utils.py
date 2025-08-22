"""
Utility functions for handling enum-related database operations safely
"""

import logging
from typing import Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def get_user_role_safely(db: Session, role_id: str) -> Optional[str]:
    """
    Safely get user role name, handling enum processing issues

    Args:
        db: Database session
        role_id: Role UUID as string

    Returns:
        Role name string or None
    """
    try:
        # Try direct query first
        result = db.execute(
            text("SELECT name FROM roles WHERE id = :role_id"), {"role_id": role_id}
        )
        return result.scalar()
    except Exception as e:
        logger.error(f"Failed to get role for role_id {role_id}: {e}")
        return None


def validate_role_enum_consistency(db: Session) -> dict:
    """
    Check if database enum values match Python enum definitions

    Returns:
        Dictionary with validation results
    """
    try:
        # Get database enum values
        result = db.execute(text("SELECT unnest(enum_range(NULL::user_role))"))
        db_values = [row[0] for row in result]

        # Get Python enum values
        from app.models import UserRole

        python_values = [role.value for role in UserRole]

        return {
            "database_values": db_values,
            "python_values": python_values,
            "consistent": set(db_values) == set(python_values),
            "missing_in_db": set(python_values) - set(db_values),
            "missing_in_python": set(db_values) - set(python_values),
        }
    except Exception as e:
        logger.error(f"Failed to validate enum consistency: {e}")
        return {"error": str(e)}
