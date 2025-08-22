"""
Admin endpoints
"""

import logging
from datetime import datetime, timedelta
from typing import Any, List

import psutil
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.security import get_current_active_user, is_admin, require_permissions
from app.database.connection import get_db, health_check
from app.models import AnalysisResult, AuditLog, ImportBatch, Permission, Role, User
from app.schemas import (
    BaseResponse,
    PaginatedResponse,
    RoleCreate,
    RoleResponse,
    SystemHealth,
    UserResponse,
    UserUpdate,
)
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/users", response_model=PaginatedResponse)
async def list_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: str = Query(None, description="Search by email or name"),
    is_active: bool = Query(None, description="Filter by active status"),
    current_user: User = Depends(is_admin),
    db: Session = Depends(get_db),
) -> Any:
    """List users with pagination and filtering"""

    query = db.query(User)

    # Apply filters
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (User.email.ilike(search_filter))
            | (User.first_name.ilike(search_filter))
            | (User.last_name.ilike(search_filter))
        )

    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    # Get total count
    total = query.count()

    # Apply pagination and ordering
    offset = (page - 1) * size
    users = query.order_by(desc(User.created_at)).offset(offset).limit(size).all()

    # Convert to response format
    user_list = []
    for user in users:
        user_list.append(
            UserResponse(
                id=user.id,
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
                phone=user.phone,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at,
                roles=[role.name for role in user.roles],
            )
        )

    pages = (total + size - 1) // size

    return PaginatedResponse(
        data=user_list,
        total=total,
        page=page,
        size=size,
        pages=pages,
        has_next=page < pages,
        has_prev=page > 1,
    )


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int, current_user: User = Depends(is_admin), db: Session = Depends(get_db)
) -> Any:
    """Get user details"""

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundError("User", user_id)

    return UserResponse(
        id=user.id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        phone=user.phone,
        is_active=user.is_active,
        created_at=user.created_at,
        updated_at=user.updated_at,
        roles=[role.name for role in user.roles],
    )


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(is_admin),
    db: Session = Depends(get_db),
) -> Any:
    """Update user information"""

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundError("User", user_id)

    # Update fields
    update_data = user_update.dict(exclude_unset=True)

    if "roles" in update_data:
        # Update roles
        role_names = update_data.pop("roles")
        roles = db.query(Role).filter(Role.name.in_(role_names)).all()

        if len(roles) != len(role_names):
            found_names = {role.name for role in roles}
            missing = set(role_names) - found_names
            raise ValidationError(f"Roles not found: {', '.join(missing)}")

        user.roles = roles

    for field, value in update_data.items():
        setattr(user, field, value)

    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)

    # Log the action
    logger.info(f"User updated: {user_id} by admin {current_user.email}")

    return UserResponse(
        id=user.id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        phone=user.phone,
        is_active=user.is_active,
        created_at=user.created_at,
        updated_at=user.updated_at,
        roles=[role.name for role in user.roles],
    )


@router.delete("/users/{user_id}", response_model=BaseResponse)
async def deactivate_user(
    user_id: int, current_user: User = Depends(is_admin), db: Session = Depends(get_db)
) -> Any:
    """Deactivate a user (soft delete)"""

    if user_id == current_user.id:
        raise ValidationError("Cannot deactivate your own account")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundError("User", user_id)

    user.is_active = False
    user.updated_at = datetime.utcnow()
    db.commit()

    logger.info(f"User deactivated: {user_id} by admin {current_user.email}")

    return BaseResponse(message=f"User {user_id} deactivated successfully")


@router.get("/roles", response_model=List[RoleResponse])
async def list_roles(
    current_user: User = Depends(is_admin), db: Session = Depends(get_db)
) -> Any:
    """List all roles"""

    roles = db.query(Role).all()

    role_list = []
    for role in roles:
        role_list.append(
            RoleResponse(
                id=role.id,
                name=role.name,
                description=role.description,
                permissions=[perm.name for perm in role.permissions],
                created_at=role.created_at,
            )
        )

    return role_list


@router.post("/roles", response_model=RoleResponse)
async def create_role(
    role_data: RoleCreate,
    current_user: User = Depends(is_admin),
    db: Session = Depends(get_db),
) -> Any:
    """Create a new role"""

    # Check if role already exists
    existing_role = db.query(Role).filter(Role.name == role_data.name).first()
    if existing_role:
        raise ConflictError(f"Role '{role_data.name}' already exists")

    # Get permissions
    permissions = []
    if role_data.permissions:
        permissions = (
            db.query(Permission)
            .filter(Permission.name.in_(role_data.permissions))
            .all()
        )

        if len(permissions) != len(role_data.permissions):
            found_names = {perm.name for perm in permissions}
            missing = set(role_data.permissions) - found_names
            raise ValidationError(f"Permissions not found: {', '.join(missing)}")

    # Create role
    new_role = Role(name=role_data.name, description=role_data.description)
    new_role.permissions = permissions

    db.add(new_role)
    db.commit()
    db.refresh(new_role)

    logger.info(f"Role created: {new_role.name} by admin {current_user.email}")

    return RoleResponse(
        id=new_role.id,
        name=new_role.name,
        description=new_role.description,
        permissions=[perm.name for perm in new_role.permissions],
        created_at=new_role.created_at,
    )


@router.get("/permissions")
async def list_permissions(
    current_user: User = Depends(is_admin), db: Session = Depends(get_db)
) -> Any:
    """List all permissions"""

    permissions = db.query(Permission).all()

    permission_list = []
    for perm in permissions:
        permission_list.append(
            {
                "id": perm.id,
                "name": perm.name,
                "description": perm.description,
                "resource": perm.resource,
                "action": perm.action,
            }
        )

    return {"permissions": permission_list}


@router.get("/system/health", response_model=SystemHealth)
async def get_system_health(current_user: User = Depends(is_admin)) -> Any:
    """Get system health status"""

    # Database health
    db_status = "healthy" if health_check() else "unhealthy"

    # Redis health (mock for now)
    redis_status = "healthy"  # Would check Redis connection

    # System resources
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    # Uptime (mock)
    uptime = "5 days, 3 hours"

    return SystemHealth(
        database=db_status,
        redis=redis_status,
        disk_usage={
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent,
        },
        memory_usage={
            "total": memory.total,
            "used": memory.used,
            "free": memory.available,
            "percent": memory.percent,
        },
        uptime=uptime,
        version="1.0.0",
    )


@router.get("/system/stats")
async def get_system_stats(
    current_user: User = Depends(is_admin), db: Session = Depends(get_db)
) -> Any:
    """Get detailed system statistics"""

    # Database stats
    stats = {
        "users": {
            "total": db.query(func.count(User.id)).scalar(),
            "active": db.query(func.count(User.id))
            .filter(User.is_active == True)
            .scalar(),
            "inactive": db.query(func.count(User.id))
            .filter(User.is_active == False)
            .scalar(),
        },
        "imports": {
            "total": db.query(func.count(ImportBatch.id)).scalar(),
            "completed": db.query(func.count(ImportBatch.id))
            .filter(ImportBatch.status == "completed")
            .scalar(),
            "failed": db.query(func.count(ImportBatch.id))
            .filter(ImportBatch.status == "failed")
            .scalar(),
            "processing": db.query(func.count(ImportBatch.id))
            .filter(ImportBatch.status == "processing")
            .scalar(),
        },
        "analyses": {
            "total": db.query(func.count(AnalysisResult.id)).scalar(),
            "completed": db.query(func.count(AnalysisResult.id))
            .filter(AnalysisResult.status == "completed")
            .scalar(),
            "failed": db.query(func.count(AnalysisResult.id))
            .filter(AnalysisResult.status == "failed")
            .scalar(),
            "processing": db.query(func.count(AnalysisResult.id))
            .filter(AnalysisResult.status == "processing")
            .scalar(),
        },
    }

    # Recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    stats["recent_activity"] = {
        "new_imports": db.query(func.count(ImportBatch.id))
        .filter(ImportBatch.created_at >= week_ago)
        .scalar(),
        "new_analyses": db.query(func.count(AnalysisResult.id))
        .filter(AnalysisResult.created_at >= week_ago)
        .scalar(),
    }

    return stats


@router.get("/audit-logs")
async def get_audit_logs(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    action: str = Query(None, description="Filter by action"),
    user_id: int = Query(None, description="Filter by user"),
    current_user: User = Depends(is_admin),
    db: Session = Depends(get_db),
) -> Any:
    """Get audit logs"""

    query = db.query(AuditLog)

    # Apply filters
    if action:
        query = query.filter(AuditLog.action == action)
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)

    # Get total count
    total = query.count()

    # Apply pagination and ordering
    offset = (page - 1) * size
    logs = query.order_by(desc(AuditLog.created_at)).offset(offset).limit(size).all()

    # Convert to response format
    log_list = []
    for log in logs:
        log_list.append(
            {
                "id": log.id,
                "user_id": log.user_id,
                "action": log.action,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "details": log.details,
                "ip_address": log.ip_address,
                "user_agent": log.user_agent,
                "created_at": log.created_at,
            }
        )

    pages = (total + size - 1) // size

    return {
        "data": log_list,
        "total": total,
        "page": page,
        "size": size,
        "pages": pages,
        "has_next": page < pages,
        "has_prev": page > 1,
    }
