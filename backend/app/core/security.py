"""
Security utilities for authentication and authorization
"""

import secrets
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from app.core.config import get_settings
from app.core.exceptions import AuthenticationError, AuthorizationError
from app.database.connection import get_db
from app.models import Permission, Role, User
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt
from jose.exceptions import ExpiredSignatureError, JWTError
from passlib.context import CryptContext
from passlib.hash import bcrypt
from sqlalchemy.orm import Session

settings = get_settings()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT Bearer
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def generate_password_reset_token() -> str:
    """Generate a secure random token for password reset"""
    return secrets.token_urlsafe(32)


def create_access_token(
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """Create JWT access token"""
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> Dict[str, Any]:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )

        if payload.get("type") != token_type:
            raise AuthenticationError("Invalid token type")

        return payload
    except ExpiredSignatureError:
        raise AuthenticationError("Token has expired")
    except JWTError:
        raise AuthenticationError("Invalid token")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """Get current authenticated user"""
    try:
        payload = verify_token(credentials.credentials)
        user_id: int = payload.get("sub")

        if user_id is None:
            raise AuthenticationError("Invalid token payload")

        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        if user is None:
            raise AuthenticationError("User not found")

        return user
    except Exception as e:
        if isinstance(e, AuthenticationError):
            raise e
        raise AuthenticationError("Could not validate credentials")


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user"""
    if not current_user.is_active:
        raise AuthenticationError("Inactive user")
    return current_user


def require_permissions(*required_permissions: str):
    """Decorator to require specific permissions"""

    def permission_checker(
        current_user: User = Depends(get_current_active_user),
    ) -> User:
        user_permissions = set()

        # Get all permissions from user's roles
        for role in current_user.roles:
            for permission in role.permissions:
                user_permissions.add(permission.name)

        # Check if user has all required permissions
        missing_permissions = set(required_permissions) - user_permissions
        if missing_permissions:
            raise AuthorizationError(
                f"Missing required permissions: {', '.join(missing_permissions)}"
            )

        return current_user

    return permission_checker


def require_roles(*required_roles: str):
    """Decorator to require specific roles"""

    def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        user_roles = {role.name for role in current_user.roles}

        # Check if user has any of the required roles
        if not any(role in user_roles for role in required_roles):
            raise AuthorizationError(f"Required role: {' or '.join(required_roles)}")

        return current_user

    return role_checker


def is_admin(current_user: User = Depends(get_current_active_user)) -> User:
    """Check if current user is admin"""
    user_roles = {role.name for role in current_user.roles}
    if "admin" not in user_roles:
        raise AuthorizationError("Admin access required")
    return current_user
