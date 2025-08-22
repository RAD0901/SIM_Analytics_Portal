"""
Reports endpoints
"""

import logging
import os
from typing import Any

from app.core.exceptions import NotFoundError, ValidationError
from app.core.security import get_current_active_user, require_permissions
from app.database.connection import get_db
from app.models import AnalysisResult, ReportHistory, User
from app.schemas import BaseResponse, PaginatedResponse, ReportRequest, ReportResponse
from app.services.report_service import ReportService
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy import desc
from sqlalchemy.orm import Session

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    report_request: ReportRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_permissions("reports.create")),
    db: Session = Depends(get_db),
) -> Any:
    """Generate a new report"""

    # Verify analysis exists
    analysis = (
        db.query(AnalysisResult)
        .filter(
            AnalysisResult.id == report_request.analysis_id,
            AnalysisResult.status == "completed",
        )
        .first()
    )

    if not analysis:
        raise NotFoundError("Analysis", report_request.analysis_id)

    # Create report record
    report = ReportHistory(
        analysis_id=report_request.analysis_id,
        report_type=report_request.report_type.value,
        format=report_request.format,
        status="pending",
        created_by=current_user.id,
        report_settings={
            "include_charts": report_request.include_charts,
            "filters": report_request.filters or {},
        },
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    # Start background report generation
    report_service = ReportService(db)
    background_tasks.add_task(
        report_service.generate_report, report.id, report_request.dict()
    )

    logger.info(f"Report generation started: {report.id} by user {current_user.email}")

    return ReportResponse(
        id=report.id,
        analysis_id=report.analysis_id,
        report_type=report.report_type,
        format=report.format,
        status=report.status,
        created_at=report.created_at,
    )


@router.get("/list", response_model=PaginatedResponse)
async def list_reports(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    report_type: str = Query(None, description="Filter by report type"),
    status: str = Query(None, description="Filter by status"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """List reports with pagination"""

    query = db.query(ReportHistory)

    # Apply filters
    if report_type:
        query = query.filter(ReportHistory.report_type == report_type)
    if status:
        query = query.filter(ReportHistory.status == status)

    # Get total count
    total = query.count()

    # Apply pagination and ordering
    offset = (page - 1) * size
    reports = (
        query.order_by(desc(ReportHistory.created_at)).offset(offset).limit(size).all()
    )

    # Convert to response format
    report_list = []
    for report in reports:
        report_list.append(
            ReportResponse(
                id=report.id,
                analysis_id=report.analysis_id,
                report_type=report.report_type,
                format=report.format,
                status=report.status,
                filename=report.filename,
                download_url=f"/api/v1/reports/{report.id}/download"
                if report.filename
                else None,
                created_at=report.created_at,
                completed_at=report.completed_at,
            )
        )

    pages = (total + size - 1) // size

    return PaginatedResponse(
        data=report_list,
        total=total,
        page=page,
        size=size,
        pages=pages,
        has_next=page < pages,
        has_prev=page > 1,
    )


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get report details"""

    report = db.query(ReportHistory).filter(ReportHistory.id == report_id).first()
    if not report:
        raise NotFoundError("Report", report_id)

    return ReportResponse(
        id=report.id,
        analysis_id=report.analysis_id,
        report_type=report.report_type,
        format=report.format,
        status=report.status,
        filename=report.filename,
        download_url=f"/api/v1/reports/{report.id}/download"
        if report.filename
        else None,
        created_at=report.created_at,
        completed_at=report.completed_at,
    )


@router.get("/{report_id}/download")
async def download_report(
    report_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Download report file"""

    report = db.query(ReportHistory).filter(ReportHistory.id == report_id).first()
    if not report:
        raise NotFoundError("Report", report_id)

    if not report.filename or not report.file_path:
        raise ValidationError("Report file not available")

    if not os.path.exists(report.file_path):
        raise ValidationError("Report file not found on disk")

    logger.info(f"Report downloaded: {report_id} by user {current_user.email}")

    return FileResponse(
        path=report.file_path,
        filename=report.filename,
        media_type="application/octet-stream",
    )


@router.get("/{report_id}/progress")
async def get_report_progress(
    report_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get report generation progress"""

    report = db.query(ReportHistory).filter(ReportHistory.id == report_id).first()
    if not report:
        raise NotFoundError("Report", report_id)

    progress_percent = 0.0
    current_step = "Unknown"

    if report.status == "pending":
        current_step = "Queued for generation"
        progress_percent = 0
    elif report.status == "processing":
        current_step = "Generating report"
        progress_percent = 50
    elif report.status == "completed":
        current_step = "Report completed"
        progress_percent = 100
    elif report.status == "failed":
        current_step = "Report generation failed"
        progress_percent = 0

    return {
        "report_id": report.id,
        "status": report.status,
        "progress_percent": progress_percent,
        "current_step": current_step,
        "started_at": report.created_at,
        "estimated_completion": None,
        "error_message": report.error_message,
    }


@router.delete("/{report_id}", response_model=BaseResponse)
async def delete_report(
    report_id: int,
    current_user: User = Depends(require_permissions("reports.delete")),
    db: Session = Depends(get_db),
) -> Any:
    """Delete a report"""

    report = db.query(ReportHistory).filter(ReportHistory.id == report_id).first()
    if not report:
        raise NotFoundError("Report", report_id)

    # Check if report is still generating
    if report.status == "processing":
        raise ValidationError("Cannot delete report while generating")

    # Delete file from disk
    if report.file_path and os.path.exists(report.file_path):
        try:
            os.remove(report.file_path)
        except Exception as e:
            logger.warning(f"Failed to delete report file: {str(e)}")

    # Soft delete record
    report.is_deleted = True
    db.commit()

    logger.info(f"Report deleted: {report_id} by user {current_user.email}")

    return BaseResponse(message=f"Report {report_id} deleted successfully")


@router.get("/analysis/{analysis_id}/reports")
async def get_analysis_reports(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get all reports for a specific analysis"""

    # Verify analysis exists
    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise NotFoundError("Analysis", analysis_id)

    reports = (
        db.query(ReportHistory)
        .filter(
            ReportHistory.analysis_id == analysis_id, ReportHistory.is_deleted == False
        )
        .order_by(desc(ReportHistory.created_at))
        .all()
    )

    report_list = []
    for report in reports:
        report_list.append(
            ReportResponse(
                id=report.id,
                analysis_id=report.analysis_id,
                report_type=report.report_type,
                format=report.format,
                status=report.status,
                filename=report.filename,
                download_url=f"/api/v1/reports/{report.id}/download"
                if report.filename
                else None,
                created_at=report.created_at,
                completed_at=report.completed_at,
            )
        )

    return {"reports": report_list}


@router.get("/templates/types")
async def get_report_types(
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Get available report types and their descriptions"""

    report_types = {
        "summary": {
            "name": "Summary Report",
            "description": "High-level overview of analysis results",
            "includes": ["Key metrics", "Charts", "Executive summary"],
        },
        "detailed": {
            "name": "Detailed Report",
            "description": "Comprehensive analysis with all data points",
            "includes": ["All SIM data", "Detailed discrepancies", "Statistics"],
        },
        "discrepancies": {
            "name": "Discrepancies Report",
            "description": "Focus on identified discrepancies and issues",
            "includes": [
                "Discrepancy details",
                "Severity analysis",
                "Resolution suggestions",
            ],
        },
        "comparison": {
            "name": "Comparison Report",
            "description": "Side-by-side comparison between providers",
            "includes": ["Data comparison", "Coverage analysis", "Recommendations"],
        },
    }

    return {"report_types": report_types}
