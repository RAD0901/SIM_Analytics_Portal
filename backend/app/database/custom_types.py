"""
Custom SQLAlchemy enum type that properly handles database enum values
"""

import logging

from sqlalchemy import String, TypeDecorator
from sqlalchemy.dialects.postgresql import ENUM

logger = logging.getLogger(__name__)


class DatabaseUserRole(TypeDecorator):
    """
    Custom enum type that safely handles UserRole values from the database
    """

    impl = String
    cache_ok = True

    def __init__(self, enum_class, **kwargs):
        self.enum_class = enum_class
        super().__init__(**kwargs)

    def load_dialect_impl(self, dialect):
        """Use appropriate database type based on dialect"""
        if dialect.name == "postgresql":
            return dialect.type_descriptor(ENUM(name="user_role"))
        else:
            return dialect.type_descriptor(String(20))

    def process_bind_param(self, value, dialect):
        """Convert Python enum to database value"""
        if value is None:
            return value
        if hasattr(value, "value"):
            return value.value  # Return the enum's value (e.g., "Admin")
        return value  # Already a string

    def process_result_value(self, value, dialect):
        """Convert database value to Python enum - safely"""
        if value is None:
            return value

        try:
            # Try to find the enum member by value
            for member in self.enum_class:
                if member.value == value:
                    return member

            # If not found, log warning and return the raw value
            logger.warning(
                f"Unknown enum value '{value}' for {self.enum_class.__name__}"
            )
            return value

        except Exception as e:
            logger.error(f"Error processing enum value '{value}': {e}")
            return value
