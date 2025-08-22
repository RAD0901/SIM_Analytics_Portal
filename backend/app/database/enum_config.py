"""
Enhanced database configuration to properly handle PostgreSQL enums
"""

import logging

from sqlalchemy import create_engine, event
from sqlalchemy.dialects import postgresql
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


def configure_enum_support(engine: Engine):
    """
    Configure the engine to properly handle PostgreSQL enums
    """

    @event.listens_for(engine, "connect")
    def receive_connect(dbapi_connection, connection_record):
        """
        Handle new database connections to ensure enum consistency
        """
        # Clear any cached enum type information
        if hasattr(dbapi_connection, "_postgresql_enum_cache"):
            dbapi_connection._postgresql_enum_cache.clear()

    @event.listens_for(engine, "checkout")
    def receive_checkout(dbapi_connection, connection_record, connection_proxy):
        """
        Handle connection checkout to refresh enum metadata
        """
        # Force refresh of enum metadata on each checkout
        connection_proxy.invalidate()

    logger.info("Enhanced enum support configured for database engine")


def clear_enum_cache(engine: Engine):
    """
    Manually clear SQLAlchemy's enum cache
    """
    try:
        # Clear the dialect's type cache
        if hasattr(engine.dialect, "_type_cache"):
            engine.dialect._type_cache.clear()

        # Clear any PostgreSQL-specific enum caches
        from sqlalchemy.dialects.postgresql import base

        if isinstance(engine.dialect, base.PGDialect):
            if hasattr(engine.dialect, "_enums"):
                engine.dialect._enums.clear()

        logger.info("SQLAlchemy enum cache cleared successfully")
    except Exception as e:
        logger.warning(f"Failed to clear enum cache: {e}")


def validate_enum_consistency(engine: Engine):
    """
    Validate that database enums match Python enum definitions
    """
    try:
        from app.models import UserRole
        from sqlalchemy import text

        with engine.connect() as conn:
            # Get database enum values
            result = conn.execute(
                text(
                    "SELECT enumlabel FROM pg_enum WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'user_role')"
                )
            )
            db_values = set(row[0] for row in result)

            # Get Python enum values
            python_values = set(role.value for role in UserRole)

            if db_values != python_values:
                logger.error(
                    f"Enum mismatch - DB: {db_values}, Python: {python_values}"
                )
                return False
            else:
                logger.info("Enum consistency validation passed")
                return True

    except Exception as e:
        logger.error(f"Enum validation failed: {e}")
        return False
