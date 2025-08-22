"""
Model Helper Functions
Safe utilities for accessing SQLAlchemy model attributes
"""

from typing import Any, Optional
from datetime import datetime


def safe_get_attr(instance: Any, attr_name: str, default: Any = None) -> Any:
    """
    Safely get attribute from SQLAlchemy model instance.
    Handles both Column and instance attribute access patterns.
    """
    try:
        value = getattr(instance, attr_name)
        # If it's a SQLAlchemy Column, try to get the actual value
        if hasattr(value, 'default') and hasattr(value, 'type'):
            # This is likely a Column object, return default instead
            return default
        return value
    except (AttributeError, TypeError):
        return default


def safe_set_attr(instance: Any, attr_name: str, value: Any) -> bool:
    """
    Safely set attribute on SQLAlchemy model instance.
    Returns True if successful, False otherwise.
    """
    try:
        setattr(instance, attr_name, value)
        return True
    except (AttributeError, TypeError) as e:
        print(f"Warning: Could not set {attr_name} = {value}: {e}")
        return False


def create_user_response_dict(user: Any, roles: Optional[list] = None) -> dict:
    """
    Create a user response dictionary with safe attribute access.
    This ensures compatibility with both SQLAlchemy 1.x and 2.x patterns.
    """
    try:
        return {
            "id": str(safe_get_attr(user, 'id', '')),
            "email": safe_get_attr(user, 'email', ''),
            "name": safe_get_attr(user, 'name', ''),
            "role": roles[0] if roles and len(roles) > 0 else 'Viewer',
            "permissions": ["admin:read", "admin:write", "admin:delete"] if roles and roles[0] == 'Admin' else [],
            "createdAt": safe_get_attr(user, 'created_at', datetime.utcnow()).isoformat() + 'Z',
            "lastLogin": safe_get_attr(user, 'last_login', datetime.utcnow()).isoformat() + 'Z',
        }
    except Exception as e:
        print(f"Error creating user response: {e}")
        return {
            "id": "unknown",
            "email": "unknown@example.com",
            "name": "Unknown User",
            "role": "Viewer",
            "permissions": [],
            "createdAt": datetime.utcnow().isoformat() + 'Z',
            "lastLogin": None,
        }
