"""
Standard Rates endpoints
"""

import logging
from typing import Any, List
from decimal import Decimal

from app.core.exceptions import NotFoundError, ValidationError
from app.core.security import get_current_active_user, is_admin
from app.database.connection import get_db
from app.models import StandardRate, ProviderType
from app.schemas import (
    BaseResponse,
    StandardRateCreate,
    StandardRateUpdate,
    StandardRateResponse,
)
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[StandardRateResponse])
async def get_standard_rates(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get all standard rates"""
    
    try:
        # Use raw SQL query to avoid SQLAlchemy attribute access issues
        from sqlalchemy import text
        
        result = db.execute(text("""
            SELECT 
                sr.id::text as id,
                sr.provider::text as provider,
                sr.monthly_rate,
                sr.effective_date,
                sr.notes,
                sr.created_at,
                sr.updated_at,
                COALESCE(u.name, 'System') as updated_by
            FROM standard_rates sr
            LEFT JOIN users u ON sr.updated_by = u.id
            WHERE sr.is_deleted = false
            ORDER BY sr.provider
        """))
        
        response_data = []
        for row in result:
            response_data.append(StandardRateResponse(
                id=row.id,
                provider=row.provider,
                monthly_rate=float(row.monthly_rate),
                effective_date=row.effective_date,
                notes=row.notes or "",
                updated_by=row.updated_by,
                created_at=row.created_at,
                updated_at=row.updated_at
            ))
        
        return response_data
        
    except Exception as e:
        logger.error(f"Error fetching standard rates: {e}")
        # Return empty list to prevent frontend errors
        return []


@router.post("/", response_model=StandardRateResponse)
async def create_standard_rate(
    rate_data: StandardRateCreate,
    current_user = Depends(is_admin),
    db: Session = Depends(get_db),
) -> Any:
    """Create a new standard rate (Admin only)"""
    
    # Validate provider
    try:
        provider_enum = ProviderType(rate_data.provider.upper())
    except ValueError:
        raise ValidationError(f"Invalid provider: {rate_data.provider}")
    
    # Check if rate already exists for this provider
    existing_rate = db.query(StandardRate).filter(
        StandardRate.provider == provider_enum,
        StandardRate.is_deleted == False
    ).first()
    
    if existing_rate:
        raise ValidationError(f"Standard rate for {rate_data.provider} already exists")
    
    # Create new rate
    new_rate = StandardRate(
        provider=provider_enum,
        monthly_rate=Decimal(str(rate_data.monthly_rate)),
        notes=rate_data.notes,
        updated_by=current_user.id
    )
    
    db.add(new_rate)
    db.commit()
    db.refresh(new_rate)
    
    logger.info(f"Standard rate created for {rate_data.provider} by user {current_user.email}")
    
    return StandardRateResponse(
        id=str(new_rate.id),
        provider=new_rate.provider.value,
        monthly_rate=float(new_rate.monthly_rate),
        effective_date=new_rate.effective_date,
        notes=new_rate.notes,
        updated_by=f"{current_user.first_name} {current_user.last_name}",
        created_at=new_rate.created_at,
        updated_at=new_rate.updated_at
    )


@router.put("/{rate_id}", response_model=StandardRateResponse)
async def update_standard_rate(
    rate_id: str,
    rate_data: StandardRateUpdate,
    current_user = Depends(is_admin),
    db: Session = Depends(get_db),
) -> Any:
    """Update a standard rate (Admin only)"""
    
    # Get existing rate
    rate = db.query(StandardRate).filter(
        StandardRate.id == rate_id,
        StandardRate.is_deleted == False
    ).first()
    
    if not rate:
        raise NotFoundError("Standard rate not found")
    
    # Update fields
    if rate_data.monthly_rate is not None:
        rate.monthly_rate = Decimal(str(rate_data.monthly_rate))
    
    if rate_data.notes is not None:
        rate.notes = rate_data.notes
    
    rate.updated_by = current_user.id
    
    db.commit()
    db.refresh(rate)
    
    logger.info(f"Standard rate updated for {rate.provider.value} by user {current_user.email}")
    
    return StandardRateResponse(
        id=str(rate.id),
        provider=rate.provider.value,
        monthly_rate=float(rate.monthly_rate),
        effective_date=rate.effective_date,
        notes=rate.notes,
        updated_by=f"{current_user.first_name} {current_user.last_name}",
        created_at=rate.created_at,
        updated_at=rate.updated_at
    )


@router.delete("/{rate_id}", response_model=BaseResponse)
async def delete_standard_rate(
    rate_id: str,
    current_user = Depends(is_admin),
    db: Session = Depends(get_db),
) -> Any:
    """Delete a standard rate (Admin only)"""
    
    # Get existing rate
    rate = db.query(StandardRate).filter(
        StandardRate.id == rate_id,
        StandardRate.is_deleted == False
    ).first()
    
    if not rate:
        raise NotFoundError("Standard rate not found")
    
    # Soft delete
    rate.is_deleted = True
    rate.updated_by = current_user.id
    
    db.commit()
    
    logger.info(f"Standard rate deleted for {rate.provider.value} by user {current_user.email}")
    
    return BaseResponse(
        success=True,
        message=f"Standard rate for {rate.provider.value} deleted successfully"
    )


@router.get("/{provider}", response_model=StandardRateResponse)
async def get_standard_rate_by_provider(
    provider: str,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get standard rate for a specific provider"""
    
    # Validate provider
    try:
        provider_enum = ProviderType(provider.upper())
    except ValueError:
        raise ValidationError(f"Invalid provider: {provider}")
    
    rate = db.query(StandardRate).filter(
        StandardRate.provider == provider_enum,
        StandardRate.is_deleted == False
    ).first()
    
    if not rate:
        raise NotFoundError(f"Standard rate not found for provider: {provider}")
    
    return StandardRateResponse(
        id=str(rate.id),
        provider=rate.provider.value,
        monthly_rate=float(rate.monthly_rate),
        effective_date=rate.effective_date,
        notes=rate.notes,
        updated_by=f"{rate.updated_by_user.first_name} {rate.updated_by_user.last_name}" if rate.updated_by_user else "System",
        created_at=rate.created_at,
        updated_at=rate.updated_at
    )
