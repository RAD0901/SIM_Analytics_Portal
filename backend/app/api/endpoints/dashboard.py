"""
Dashboard endpoints
"""

import logging
from datetime import datetime, timedelta
from typing import Any, List

from app.core.security import get_current_active_user
from app.database.connection import get_db
from app.models import (
    AnalysisResult,
    AnalysisType,
    ImportBatch,
    ProviderData,
    TechToolData,
    User,
)
from app.schemas import BaseResponse
from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/metrics")
async def get_dashboard_metrics(
    current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)
) -> Any:
    """Get dashboard metrics compatible with frontend DashboardMetrics type"""

    # Get analysis results counts by type
    total_cancelled_sims = (
        db.query(func.count(AnalysisResult.id))
        .filter(AnalysisResult.analysis_type == AnalysisType.CANCELLED_SIMS)
        .scalar()
        or 0
    )

    total_active_not_linked = (
        db.query(func.count(AnalysisResult.id))
        .filter(AnalysisResult.analysis_type == AnalysisType.ACTIVE_NOT_LINKED)
        .scalar()
        or 0
    )

    total_provider_only = (
        db.query(func.count(AnalysisResult.id))
        .filter(AnalysisResult.analysis_type == AnalysisType.PROVIDER_ONLY)
        .scalar()
        or 0
    )

    total_techtool_only = (
        db.query(func.count(AnalysisResult.id))
        .filter(AnalysisResult.analysis_type == AnalysisType.TECHTOOL_ONLY)
        .scalar()
        or 0
    )

    # Calculate potential monthly savings (estimate $5 per cancelled SIM)
    potential_monthly_savings = total_cancelled_sims * 5.0

    # Get last import date
    last_import_record = (
        db.query(ImportBatch).order_by(desc(ImportBatch.created_at)).first()
    )
    last_import_date = (
        last_import_record.created_at.isoformat() if last_import_record else None
    )

    # Generate mock monthly trend data for last 6 months
    monthly_trend = []
    for i in range(6):
        month_date = datetime.utcnow() - timedelta(days=30 * i)
        # Simulate some trend data with variation
        base_cancelled = total_cancelled_sims
        variation = int(base_cancelled * 0.1 * (i / 6))  # Gradual increase over time
        monthly_cancelled = max(0, base_cancelled - variation)
        monthly_savings = monthly_cancelled * 5.0

        monthly_trend.append(
            {
                "month": month_date.strftime("%Y-%m"),
                "cancelledSims": monthly_cancelled,
                "savings": monthly_savings,
            }
        )

    # Reverse to get chronological order
    monthly_trend.reverse()

    return {
        "totalCancelledSims": total_cancelled_sims,
        "totalActiveNotLinked": total_active_not_linked,
        "totalProviderOnly": total_provider_only,
        "totalTechToolOnly": total_techtool_only,
        "potentialMonthlySavings": potential_monthly_savings,
        "lastImportDate": last_import_date,
        "monthlyTrend": monthly_trend,
    }


@router.get("/metrics-test")
async def get_dashboard_metrics_test(db: Session = Depends(get_db)) -> Any:
    """Get dashboard metrics - test endpoint without authentication"""

    # Return mock data for testing
    return {
        "totalCancelledSims": 247,
        "totalActiveNotLinked": 156,
        "totalProviderOnly": 89,
        "totalTechToolOnly": 67,
        "potentialMonthlySavings": 14820.0,
        "lastImportDate": "2024-07-15T10:30:00Z",
    }


@router.get("/activity")
async def get_recent_activity(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get recent system activity"""

    activities = []

    # Recent imports
    recent_imports = (
        db.query(ImportBatch)
        .order_by(desc(ImportBatch.created_at))
        .limit(limit // 2)
        .all()
    )

    for imp in recent_imports:
        activities.append(
            {
                "type": "import",
                "message": f"Data imported from {imp.batch_type}: {imp.file_name}",
                "timestamp": imp.created_at.isoformat(),
                "status": imp.status.value
                if hasattr(imp.status, "value")
                else str(imp.status),
                "details": {
                    "provider": imp.provider.value
                    if imp.provider and hasattr(imp.provider, "value")
                    else str(imp.provider),
                    "records": imp.record_count,
                },
            }
        )

    # Recent analyses
    recent_analyses = (
        db.query(AnalysisResult)
        .order_by(desc(AnalysisResult.created_at))
        .limit(limit // 2)
        .all()
    )

    for analysis in recent_analyses:
        activities.append(
            {
                "type": "analysis",
                "message": f"Analysis completed: {analysis.analysis_type.value if hasattr(analysis.analysis_type, 'value') else str(analysis.analysis_type)}",
                "timestamp": analysis.created_at.isoformat(),
                "status": "completed",
                "details": {
                    "discrepancies": 1 if analysis else 0,
                    "matched": 1 if analysis else 0,
                },
            }
        )

    # Sort by timestamp
    activities.sort(key=lambda x: x["timestamp"], reverse=True)

    return activities[:limit]
