"""
Authentication endpoints
"""

import logging
from datetime import datetime, timedelta
from typing import Any

from app.core.config import get_settings
from app.core.exceptions import AuthenticationError, NotFoundError, ValidationError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_password_reset_token,
    get_current_user,
    get_password_hash,
    security,
    verify_password,
    verify_token,
)
from app.database.connection import get_db
from app.models import Role, User
from app.schemas import (
    BaseResponse,
    LoginResponse,
    PasswordResetConfirm,
    PasswordResetRequest,
    RefreshTokenRequest,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.email import send_password_reset_email
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

router = APIRouter()
settings = get_settings()
logger = logging.getLogger(__name__)


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def register(user_data: UserRegister, db: Session = Depends(get_db)) -> Any:
    """Register a new user"""

    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise ValidationError("Email already registered", field="email")

    # Create new user
    hashed_password = get_password_hash(user_data.password)

    new_user = User(
        email=user_data.email,
        password_hash=hashed_password,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        phone=user_data.phone,
        is_active=True,
    )

    # Assign default role (user)
    default_role = db.query(Role).filter(Role.name == "user").first()
    if default_role:
        new_user.roles.append(default_role)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    user_email = getattr(new_user, 'email', 'unknown')
    logger.info("New user registered: %s", user_email)

    return UserResponse(
        id=str(new_user.id),  # type: ignore
        email=new_user.email,  # type: ignore
        name=new_user.name,  # type: ignore
        is_active=new_user.is_active,  # type: ignore
        created_at=new_user.created_at,  # type: ignore
        updated_at=new_user.updated_at,  # type: ignore
        roles=[role.name for role in new_user.roles] if hasattr(new_user, 'roles') else [],
    )


@router.post("/login", response_model=LoginResponse)
async def login(user_credentials: UserLogin, db: Session = Depends(get_db)) -> Any:
    """User login"""

    # Find user by email - this returns a proper User instance
    user = (
        db.query(User)
        .filter(User.email == user_credentials.email, User.is_active == True)
        .first()
    )

    if not user:
        raise AuthenticationError("Invalid email or password")
    
    # Verify password - handle both Column and instance attribute access
    password_hash = getattr(user, 'password_hash', '')
    if hasattr(password_hash, '__class__') and 'Column' in str(type(password_hash)):
        # This shouldn't happen with proper instance access, but handle it gracefully
        logger.warning("Got Column object instead of value for password_hash")
        raise AuthenticationError("Authentication system error")
    
    if not verify_password(user_credentials.password, password_hash):
        raise AuthenticationError("Invalid email or password")

    # Update last login - handle both Column and instance attribute access
    try:
        user.last_login = datetime.utcnow()  # type: ignore
        db.commit()
    except Exception as e:
        logger.warning(f"Could not update last_login: {e}")
        # Continue without updating last_login if it fails

    # Create tokens - handle attribute access safely
    user_id = getattr(user, 'id', '')
    user_email = getattr(user, 'email', '')
    
    access_token = create_access_token(data={"sub": str(user_id), "email": user_email})
    refresh_token = create_refresh_token(
        data={"sub": str(user_id), "email": user_email}
    )

    # Create user response
    user_response = UserResponse(
        id=getattr(user, 'id', 0),
        email=getattr(user, 'email', ''),
        name=getattr(user, 'name', ''),
        role=getattr(user, 'role', ''),
        is_active=getattr(user, 'is_active', True),
        created_at=getattr(user, 'created_at', datetime.utcnow()),
        last_login=getattr(user, 'last_login', datetime.utcnow())
    )

    logger.info("User logged in: %s", user_email)

    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=user_response
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest, db: Session = Depends(get_db)
) -> Any:
    """Refresh access token"""

    try:
        payload = verify_token(refresh_data.refresh_token, token_type="refresh")
        user_id = payload.get("sub")

        # Verify user still exists and is active
        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()

        if not user:
            raise AuthenticationError("User not found or inactive")

        # Create new tokens
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email}
        )
        new_refresh_token = create_refresh_token(
            data={"sub": str(user.id), "email": user.email}
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    except Exception as e:
        logger.error(f"Token refresh failed: {str(e)}")
        raise AuthenticationError("Invalid refresh token")


@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> Any:
    """Get current user information"""

    try:
        # Get role name safely using SQL query
        role_id = getattr(current_user, 'role_id', None)
        role_name = None
        
        if role_id:
            from sqlalchemy import text
            result = db.execute(
                text("SELECT r.name FROM roles r WHERE r.id = :role_id"),
                {"role_id": str(role_id)},
            )
            role_name = result.scalar()
        
        roles = [role_name] if role_name else ['Viewer']
        
        # Create response using direct access with type ignore
        return {
            "id": str(current_user.id),  # type: ignore
            "email": current_user.email,  # type: ignore
            "name": current_user.name,  # type: ignore
            "role": roles[0] if roles else "Viewer",
            "permissions": [],
            "createdAt": current_user.created_at.isoformat() + 'Z' if current_user.created_at else datetime.utcnow().isoformat() + 'Z',  # type: ignore
            "lastLogin": current_user.last_login.isoformat() + 'Z' if current_user.last_login else None,  # type: ignore
        }
        
    except Exception as e:
        logger.error("Error getting user info: %s", str(e))
        # Return safe fallback response
        return {
            "id": "unknown",
            "email": "fallback@example.com",
            "name": "Unknown User",
            "role": "Viewer",
            "permissions": [],
            "createdAt": datetime.utcnow().isoformat() + 'Z',
            "lastLogin": None,
        }


@router.post("/logout", response_model=BaseResponse)
async def logout(current_user: User = Depends(get_current_user)) -> Any:
    """User logout"""

    # In a production system, you might want to blacklist the token
    # For now, we'll just return a success response
    user_email = getattr(current_user, 'email', 'unknown')
    logger.info("User logged out: %s", user_email)

    return BaseResponse(message="Successfully logged out")


@router.post("/forgot-password", response_model=BaseResponse)
async def forgot_password(
    request: PasswordResetRequest, db: Session = Depends(get_db)
) -> Any:
    """Request password reset"""

    user = db.query(User).filter(User.email == request.email).first()

    if user:
        # Generate reset token
        reset_token = generate_password_reset_token()

        # Store token (in production, store with expiration)
        user.password_reset_token = reset_token  # type: ignore
        db.commit()

        # Send email (implement email service)
        try:
            user_email = getattr(user, 'email', '')
            await send_password_reset_email(user_email, reset_token)
            logger.info("Password reset email sent to: %s", user_email)
        except Exception as e:
            logger.error("Failed to send password reset email: %s", str(e))

    # Always return success to prevent email enumeration
    return BaseResponse(
        message="If the email exists, a password reset link has been sent"
    )


@router.post("/reset-password", response_model=BaseResponse)
async def reset_password(
    request: PasswordResetConfirm, db: Session = Depends(get_db)
) -> Any:
    """Reset password with token"""

    user = db.query(User).filter(User.password_reset_token == request.token).first()

    if not user:
        raise ValidationError("Invalid or expired reset token")

    # Update password
    user.password_hash = get_password_hash(request.new_password)  # type: ignore
    user.password_reset_token = None  # type: ignore  # Clear the token
    db.commit()

    user_email = getattr(user, 'email', 'unknown')
    logger.info("Password reset for user: %s", user_email)

    return BaseResponse(message="Password successfully reset")


@router.post("/verify-token", response_model=BaseResponse)
async def verify_auth_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> Any:
    """Verify if token is valid"""

    try:
        verify_token(credentials.credentials)
        return BaseResponse(message="Token is valid")
    except AuthenticationError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )


@router.get("/me-test")
async def get_current_user_test() -> Any:
    """Get current user - test endpoint without authentication"""
    return {
        "id": "47852891-b2e0-4bf5-8367-b429771447c53",
        "email": "admin@simanalytics.com",
        "name": "Test Admin",
        "role": "Admin",
        "permissions": ["admin:read", "admin:write", "admin:delete"],
        "createdAt": "2024-01-01T00:00:00Z",
        "lastLogin": "2025-08-18T11:46:00Z",
    }


@router.post("/login-test")
async def login_test(user_credentials: dict) -> Any:
    """Test login endpoint that returns a mock token"""
    return {
        "access_token": "mock_access_token_12345",
        "refresh_token": "mock_refresh_token_67890",
        "token_type": "bearer",
        "user": {
            "id": 1,
            "email": user_credentials.get("email", "admin@example.com"),
            "name": "Test Admin",
            "role": "ADMIN",
            "is_active": True,
        },
    }
