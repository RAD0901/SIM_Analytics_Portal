"""
Analysis endpoints
"""

import logging
from typing import Any, List

from app.core.exceptions import NotFoundError, ValidationError
from app.core.security import get_current_active_user, require_permissions
from app.database.connection import get_db
from app.models import AnalysisResult, ImportBatch, User
from app.schemas import (
    AnalysisDetailResponse,
    AnalysisRequest,
    AnalysisResultResponse,
    BaseResponse,
    PaginatedResponse,
    SIMDiscrepancy,
)
from app.services.analysis_service import AnalysisService
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/start", response_model=AnalysisResultResponse)
async def start_analysis(
    analysis_request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_permissions("analysis.create")),
    db: Session = Depends(get_db),
) -> Any:
    """Start a new analysis"""

    # Validate import batches exist and are completed
    provider_batches = (
        db.query(ImportBatch)
        .filter(
            ImportBatch.id.in_(analysis_request.provider_batch_ids),
            ImportBatch.status == "completed",
        )
        .all()
    )

    techtool_batches = (
        db.query(ImportBatch)
        .filter(
            ImportBatch.id.in_(analysis_request.techtool_batch_ids),
            ImportBatch.status == "completed",
        )
        .all()
    )

    if len(provider_batches) != len(analysis_request.provider_batch_ids):
        raise ValidationError("Some provider batches not found or not completed")

    if len(techtool_batches) != len(analysis_request.techtool_batch_ids):
        raise ValidationError("Some TechTool batches not found or not completed")

    # Create analysis result record
    analysis_name = (
        analysis_request.analysis_name
        or f"Analysis_{len(db.query(AnalysisResult).all()) + 1}"
    )

    analysis_result = AnalysisResult(
        analysis_name=analysis_name,
        description=analysis_request.description,
        status="pending",
        created_by=current_user.id,
        provider_batch_ids=analysis_request.provider_batch_ids,
        techtool_batch_ids=analysis_request.techtool_batch_ids,
        analysis_settings={
            "match_threshold": analysis_request.match_threshold,
            "provider_batches": len(provider_batches),
            "techtool_batches": len(techtool_batches),
        },
    )

    db.add(analysis_result)
    db.commit()
    db.refresh(analysis_result)

    # Start background analysis process
    analysis_service = AnalysisService(db)
    background_tasks.add_task(
        analysis_service.run_analysis, analysis_result.id, analysis_request.dict()
    )

    logger.info(f"Analysis started: {analysis_result.id} by user {current_user.email}")

    return AnalysisResultResponse(
        id=analysis_result.id,
        analysis_name=analysis_result.analysis_name,
        status=analysis_result.status,
        total_sims=0,
        matched_sims=0,
        unmatched_provider=0,
        unmatched_techtool=0,
        discrepancies_count=0,
        created_at=analysis_result.created_at,
    )


@router.get("/results", response_model=PaginatedResponse)
async def list_analysis_results(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: str = Query(None, description="Filter by status"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """List analysis results with pagination"""

    query = db.query(AnalysisResult)

    # Apply filters
    if status:
        query = query.filter(AnalysisResult.status == status)

    # Get total count
    total = query.count()

    # Apply pagination and ordering
    offset = (page - 1) * size
    results = (
        query.order_by(desc(AnalysisResult.created_at)).offset(offset).limit(size).all()
    )

    # Convert to response format
    result_list = []
    for result in results:
        result_list.append(
            AnalysisResultResponse(
                id=result.id,
                analysis_name=result.analysis_name,
                status=result.status,
                total_sims=result.total_sims or 0,
                matched_sims=result.matched_sims or 0,
                unmatched_provider=result.unmatched_provider or 0,
                unmatched_techtool=result.unmatched_techtool or 0,
                discrepancies_count=result.discrepancies_count or 0,
                created_at=result.created_at,
                completed_at=result.completed_at,
            )
        )

    pages = (total + size - 1) // size

    return PaginatedResponse(
        data=result_list,
        total=total,
        page=page,
        size=size,
        pages=pages,
        has_next=page < pages,
        has_prev=page > 1,
    )


@router.get("/results/{analysis_id}", response_model=AnalysisDetailResponse)
async def get_analysis_result(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get detailed analysis result"""

    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise NotFoundError("Analysis", analysis_id)

    # Get discrepancies (from analysis results table or separate discrepancies table)
    discrepancies = []
    if analysis.status == "completed" and analysis.discrepancy_data:
        # Parse stored discrepancy data
        for disc_data in analysis.discrepancy_data:
            discrepancies.append(
                SIMDiscrepancy(
                    sim_number=disc_data.get("sim_number", ""),
                    provider_status=disc_data.get("provider_status"),
                    techtool_status=disc_data.get("techtool_status"),
                    discrepancy_type=disc_data.get("discrepancy_type", "unknown"),
                    severity=disc_data.get("severity", "medium"),
                    details=disc_data.get("details", {}),
                )
            )

    # Calculate summary stats
    summary_stats = {
        "match_rate": 0,
        "discrepancy_rate": 0,
        "provider_coverage": 0,
        "techtool_coverage": 0,
    }

    if analysis.total_sims and analysis.total_sims > 0:
        summary_stats["match_rate"] = (
            (analysis.matched_sims or 0) / analysis.total_sims * 100
        )
        summary_stats["discrepancy_rate"] = (
            (analysis.discrepancies_count or 0) / analysis.total_sims * 100
        )

    return AnalysisDetailResponse(
        id=analysis.id,
        analysis_name=analysis.analysis_name,
        status=analysis.status,
        total_sims=analysis.total_sims or 0,
        matched_sims=analysis.matched_sims or 0,
        unmatched_provider=analysis.unmatched_provider or 0,
        unmatched_techtool=analysis.unmatched_techtool or 0,
        discrepancies_count=analysis.discrepancies_count or 0,
        created_at=analysis.created_at,
        completed_at=analysis.completed_at,
        discrepancies=discrepancies,
        summary_stats=summary_stats,
    )


@router.get("/results/{analysis_id}/progress")
async def get_analysis_progress(
    analysis_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get analysis progress"""

    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise NotFoundError("Analysis", analysis_id)

    progress_percent = 0.0
    current_step = "Unknown"

    if analysis.status == "pending":
        current_step = "Queued for processing"
        progress_percent = 0
    elif analysis.status == "processing":
        current_step = "Analyzing data"
        progress_percent = 50  # Could be more sophisticated
    elif analysis.status == "completed":
        current_step = "Analysis completed"
        progress_percent = 100
    elif analysis.status == "failed":
        current_step = "Analysis failed"
        progress_percent = 0

    return {
        "analysis_id": analysis.id,
        "status": analysis.status,
        "progress_percent": progress_percent,
        "current_step": current_step,
        "started_at": analysis.created_at,
        "estimated_completion": None,  # Could calculate based on data size
        "error_message": analysis.error_message,
    }


@router.get("/results/{analysis_id}/discrepancies")
async def get_analysis_discrepancies(
    analysis_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    severity: str = Query(None, description="Filter by severity"),
    discrepancy_type: str = Query(None, description="Filter by type"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get paginated discrepancies for an analysis"""

    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise NotFoundError("Analysis", analysis_id)

    # In a real implementation, discrepancies would be in a separate table
    # For now, return mock data based on the analysis
    discrepancies = []
    if analysis.discrepancy_data:
        for i, disc_data in enumerate(analysis.discrepancy_data):
            # Apply filters
            if severity and disc_data.get("severity") != severity:
                continue
            if (
                discrepancy_type
                and disc_data.get("discrepancy_type") != discrepancy_type
            ):
                continue

            discrepancies.append(
                {
                    "id": i + 1,
                    "sim_number": disc_data.get("sim_number", f"SIM_{i+1}"),
                    "provider_status": disc_data.get("provider_status"),
                    "techtool_status": disc_data.get("techtool_status"),
                    "discrepancy_type": disc_data.get(
                        "discrepancy_type", "status_mismatch"
                    ),
                    "severity": disc_data.get("severity", "medium"),
                    "details": disc_data.get("details", {}),
                    "created_at": analysis.created_at,
                }
            )

    # Apply pagination
    total = len(discrepancies)
    start = (page - 1) * size
    end = start + size
    paginated_discrepancies = discrepancies[start:end]

    pages = (total + size - 1) // size

    return {
        "data": paginated_discrepancies,
        "total": total,
        "page": page,
        "size": size,
        "pages": pages,
        "has_next": page < pages,
        "has_prev": page > 1,
    }


@router.delete("/results/{analysis_id}", response_model=BaseResponse)
async def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(require_permissions("analysis.delete")),
    db: Session = Depends(get_db),
) -> Any:
    """Delete an analysis result"""

    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise NotFoundError("Analysis", analysis_id)

    # Check if analysis is still running
    if analysis.status == "processing":
        raise ValidationError("Cannot delete analysis while processing")

    # Soft delete
    analysis.is_deleted = True
    db.commit()

    logger.info(f"Analysis deleted: {analysis_id} by user {current_user.email}")

    return BaseResponse(message=f"Analysis {analysis_id} deleted successfully")


@router.post("/results/{analysis_id}/rerun", response_model=AnalysisResultResponse)
async def rerun_analysis(
    analysis_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_permissions("analysis.create")),
    db: Session = Depends(get_db),
) -> Any:
    """Rerun an existing analysis with same parameters"""

    original_analysis = (
        db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    )
    if not original_analysis:
        raise NotFoundError("Analysis", analysis_id)

    # Create new analysis with same parameters
    new_analysis = AnalysisResult(
        analysis_name=f"{original_analysis.analysis_name}_rerun",
        description=f"Rerun of analysis {analysis_id}",
        status="pending",
        created_by=current_user.id,
        provider_batch_ids=original_analysis.provider_batch_ids,
        techtool_batch_ids=original_analysis.techtool_batch_ids,
        analysis_settings=original_analysis.analysis_settings,
    )

    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)

    # Start background analysis
    analysis_service = AnalysisService(db)
    background_tasks.add_task(
        analysis_service.run_analysis,
        new_analysis.id,
        original_analysis.analysis_settings,
    )

    logger.info(
        f"Analysis rerun: {new_analysis.id} (original: {analysis_id}) by user {current_user.email}"
    )

    return AnalysisResultResponse(
        id=new_analysis.id,
        analysis_name=new_analysis.analysis_name,
        status=new_analysis.status,
        total_sims=0,
        matched_sims=0,
        unmatched_provider=0,
        unmatched_techtool=0,
        discrepancies_count=0,
        created_at=new_analysis.created_at,
    )
