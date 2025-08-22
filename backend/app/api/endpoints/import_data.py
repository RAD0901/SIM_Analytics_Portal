"""
Data Import endpoints
"""

import logging
import os
import uuid
from typing import Any, List

from app.core.config import get_settings
from app.core.exceptions import FileProcessingError, ValidationError
from app.core.security import get_current_active_user, require_permissions
from app.database.connection import get_db
from app.models import ImportBatch, User
from app.schemas import (
    BaseResponse,
    FileUploadResponse,
    ImportBatchResponse,
    ImportProgress,
    ImportRequest,
    PaginatedResponse,
)
from app.services.file_processor import FileProcessor
from app.services.import_service import ImportService
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

router = APIRouter()
settings = get_settings()
logger = logging.getLogger(__name__)


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(require_permissions("data.import")),
) -> Any:
    """Upload a file for import"""

    # Validate file
    if not file.filename:
        raise ValidationError("No file selected")

    # Check file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        raise ValidationError(
            f"File type not allowed. Supported types: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )

    # Check file size
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise ValidationError(
            f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE // (1024*1024)}MB"
        )

    # Generate unique file ID
    file_id = str(uuid.uuid4())

    # Ensure upload directory exists
    upload_dir = os.path.join(settings.UPLOAD_DIR)
    os.makedirs(upload_dir, exist_ok=True)

    # Save file
    file_path = os.path.join(upload_dir, f"{file_id}_{file.filename}")
    with open(file_path, "wb") as f:
        f.write(content)

    logger.info(f"File uploaded: {file.filename} by user {current_user.email}")

    return FileUploadResponse(
        filename=file.filename,
        file_id=file_id,
        size=len(content),
        content_type=file.content_type or "application/octet-stream",
    )


@router.post("/import", response_model=ImportBatchResponse)
async def start_import(
    import_request: ImportRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_permissions("data.import")),
    db: Session = Depends(get_db),
) -> Any:
    """Start data import process"""

    # Validate file exists
    file_path = None
    upload_dir = settings.UPLOAD_DIR

    for filename in os.listdir(upload_dir):
        if filename.startswith(import_request.file_id):
            file_path = os.path.join(upload_dir, filename)
            original_filename = filename.split("_", 1)[1]  # Remove UUID prefix
            break

    if not file_path:
        raise ValidationError("File not found", field="file_id")

    # Create import batch record
    import_batch = ImportBatch(
        provider=import_request.provider.value,
        filename=original_filename,
        file_path=file_path,
        status="pending",
        created_by=current_user.id,
        description=import_request.description,
        import_settings={
            "has_header": import_request.has_header,
            "delimiter": import_request.delimiter,
            "encoding": import_request.encoding,
        },
    )

    db.add(import_batch)
    db.commit()
    db.refresh(import_batch)

    # Start background import process
    import_service = ImportService(db)
    background_tasks.add_task(
        import_service.process_import, import_batch.id, import_request.dict()
    )

    logger.info(f"Import started: batch {import_batch.id} by user {current_user.email}")

    return ImportBatchResponse(
        id=import_batch.id,
        provider=import_batch.provider,
        filename=import_batch.filename,
        status=import_batch.status,
        created_at=import_batch.created_at,
    )


@router.get("/batches", response_model=PaginatedResponse)
async def list_import_batches(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    provider: str = Query(None, description="Filter by provider"),
    status: str = Query(None, description="Filter by status"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """List import batches with pagination"""

    query = db.query(ImportBatch)

    # Apply filters
    if provider:
        query = query.filter(ImportBatch.provider == provider)
    if status:
        query = query.filter(ImportBatch.status == status)

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * size
    batches = query.offset(offset).limit(size).all()

    # Convert to response format
    batch_list = []
    for batch in batches:
        batch_list.append(
            ImportBatchResponse(
                id=batch.id,
                provider=batch.provider,
                filename=batch.filename,
                status=batch.status,
                total_records=batch.total_records,
                processed_records=batch.processed_records,
                error_records=batch.error_records,
                created_at=batch.created_at,
                completed_at=batch.completed_at,
                error_message=batch.error_message,
            )
        )

    pages = (total + size - 1) // size

    return PaginatedResponse(
        data=batch_list,
        total=total,
        page=page,
        size=size,
        pages=pages,
        has_next=page < pages,
        has_prev=page > 1,
    )


@router.get("/batches/{batch_id}", response_model=ImportBatchResponse)
async def get_import_batch(
    batch_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get import batch details"""

    batch = db.query(ImportBatch).filter(ImportBatch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Import batch not found")

    return ImportBatchResponse(
        id=batch.id,
        provider=batch.provider,
        filename=batch.filename,
        status=batch.status,
        total_records=batch.total_records,
        processed_records=batch.processed_records,
        error_records=batch.error_records,
        created_at=batch.created_at,
        completed_at=batch.completed_at,
        error_message=batch.error_message,
    )


@router.get("/batches/{batch_id}/progress", response_model=ImportProgress)
async def get_import_progress(
    batch_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get import batch progress"""

    batch = db.query(ImportBatch).filter(ImportBatch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Import batch not found")

    # Calculate progress
    progress_percent = 0.0
    if batch.total_records and batch.total_records > 0:
        progress_percent = (batch.processed_records or 0) / batch.total_records * 100

    current_step = "Unknown"
    if batch.status == "pending":
        current_step = "Queued for processing"
    elif batch.status == "processing":
        current_step = "Processing data"
    elif batch.status == "completed":
        current_step = "Completed"
        progress_percent = 100.0
    elif batch.status == "failed":
        current_step = "Failed"

    errors = []
    if batch.error_message:
        errors.append(batch.error_message)

    return ImportProgress(
        batch_id=batch.id,
        status=batch.status,
        progress_percent=progress_percent,
        current_step=current_step,
        total_records=batch.total_records,
        processed_records=batch.processed_records,
        errors=errors,
    )


@router.delete("/batches/{batch_id}", response_model=BaseResponse)
async def delete_import_batch(
    batch_id: int,
    current_user: User = Depends(require_permissions("data.delete")),
    db: Session = Depends(get_db),
) -> Any:
    """Delete an import batch"""

    batch = db.query(ImportBatch).filter(ImportBatch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Import batch not found")

    # Check if batch is still processing
    if batch.status == "processing":
        raise ValidationError("Cannot delete batch while processing")

    # Delete associated data (implement cascade delete in models)
    # For now, just mark as deleted
    batch.is_deleted = True
    db.commit()

    logger.info(f"Import batch deleted: {batch_id} by user {current_user.email}")

    return BaseResponse(message=f"Import batch {batch_id} deleted successfully")


@router.post("/validate", response_model=dict)
async def validate_file_format(
    file: UploadFile = File(...),
    provider: str = Query(..., description="Provider type for validation"),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Validate file format before import"""

    try:
        # Read file content
        content = await file.read()

        # Create temporary file for validation
        temp_file = f"/tmp/{uuid.uuid4()}_{file.filename}"
        with open(temp_file, "wb") as f:
            f.write(content)

        # Use file processor to validate
        processor = FileProcessor()
        validation_result = await processor.validate_file(temp_file, provider)

        # Clean up temporary file
        os.remove(temp_file)

        return validation_result

    except Exception as e:
        logger.error(f"File validation failed: {str(e)}")
        raise FileProcessingError(f"File validation failed: {str(e)}")


@router.get("/templates/{provider}")
async def download_template(
    provider: str, current_user: User = Depends(get_current_active_user)
) -> Any:
    """Download template file for specific provider"""

    # Return template info (in production, serve actual file)
    templates = {
        "cellhire": {
            "filename": "cellhire_template.csv",
            "columns": ["SIM Number", "Status", "Date Activated", "Data Usage", "Cost"],
            "description": "Template for CellHire data import",
        },
        "techtool": {
            "filename": "techtool_template.csv",
            "columns": ["SIM", "Device", "Status", "Location", "Last Seen"],
            "description": "Template for TechTool data import",
        },
    }

    if provider not in templates:
        raise HTTPException(status_code=404, detail="Template not found")

    return templates[provider]
