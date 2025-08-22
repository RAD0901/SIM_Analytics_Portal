"""
Pydantic schemas for API request/response models
"""

from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from uuid import UUID
from pydantic import BaseModel, validator, Field
from enum import Enum

# Base schemas
class BaseResponse(BaseModel):
    """Base response model"""
    success: bool = True
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class PaginationParams(BaseModel):
    """Pagination parameters"""
    page: int = Field(1, ge=1, description="Page number")
    size: int = Field(20, ge=1, le=100, description="Page size")

class PaginatedResponse(BaseResponse):
    """Paginated response model"""
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_prev: bool

# Auth schemas
class UserLogin(BaseModel):
    """User login request"""
    email: str
    password: str

class UserRegister(BaseModel):
    """User registration request"""
    email: str
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    phone: Optional[str] = None
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v

class UserResponse(BaseModel):
    """User response model"""
    id: UUID
    email: str
    name: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    roles: List[str] = []
    
    class Config:
        from_attributes = True

class FrontendUserResponse(BaseModel):
    """Frontend-compatible user response model"""
    id: str
    email: str
    name: str
    role: str
    permissions: List[str] = []
    createdAt: str
    lastLogin: Optional[str] = None
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    """Token response model"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class LoginResponse(BaseModel):
    """Login response with user data"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: "UserResponse"

class RefreshTokenRequest(BaseModel):
    """Refresh token request"""
    refresh_token: str

class PasswordResetRequest(BaseModel):
    """Password reset request"""
    email: str

class PasswordResetConfirm(BaseModel):
    """Password reset confirmation"""
    token: str
    new_password: str = Field(..., min_length=8)

# File Upload schemas
class FileUploadResponse(BaseModel):
    """File upload response"""
    filename: str
    file_id: str
    size: int
    content_type: str
    upload_url: Optional[str] = None

# Data Import schemas
class ImportProvider(str, Enum):
    """Supported data providers"""
    CELLHIRE = "cellhire"
    TECHTOOL = "techtool"

class ImportRequest(BaseModel):
    """Data import request"""
    provider: ImportProvider
    file_id: str
    has_header: bool = True
    delimiter: str = ","
    encoding: str = "utf-8"
    description: Optional[str] = None

class ImportBatchResponse(BaseModel):
    """Import batch response"""
    id: int
    provider: str
    filename: str
    status: str
    total_records: Optional[int] = None
    processed_records: Optional[int] = None
    error_records: Optional[int] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    
    class Config:
        from_attributes = True

class ImportProgress(BaseModel):
    """Import progress response"""
    batch_id: int
    status: str
    progress_percent: float
    current_step: str
    total_records: Optional[int] = None
    processed_records: Optional[int] = None
    errors: List[str] = []

# Analysis schemas
class AnalysisRequest(BaseModel):
    """Analysis request"""
    provider_batch_ids: List[int]
    techtool_batch_ids: List[int]
    match_threshold: Optional[float] = Field(0.95, ge=0.0, le=1.0)
    analysis_name: Optional[str] = None
    description: Optional[str] = None

class SIMDiscrepancy(BaseModel):
    """SIM discrepancy model"""
    sim_number: str
    provider_status: Optional[str] = None
    techtool_status: Optional[str] = None
    discrepancy_type: str
    severity: str
    details: Dict[str, Any] = {}

class AnalysisResultResponse(BaseModel):
    """Analysis result response"""
    id: int
    analysis_name: str
    status: str
    total_sims: int
    matched_sims: int
    unmatched_provider: int
    unmatched_techtool: int
    discrepancies_count: int
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class AnalysisDetailResponse(AnalysisResultResponse):
    """Detailed analysis result response"""
    discrepancies: List[SIMDiscrepancy] = []
    summary_stats: Dict[str, Any] = {}

# Report schemas
class ReportType(str, Enum):
    """Report types"""
    SUMMARY = "summary"
    DETAILED = "detailed"
    DISCREPANCIES = "discrepancies"
    COMPARISON = "comparison"

class ReportRequest(BaseModel):
    """Report generation request"""
    analysis_id: int
    report_type: ReportType
    format: str = Field("excel", description="Report format (excel, pdf)")
    include_charts: bool = True
    filters: Optional[Dict[str, Any]] = None

class ReportResponse(BaseModel):
    """Report response"""
    id: int
    analysis_id: int
    report_type: str
    format: str
    status: str
    filename: Optional[str] = None
    download_url: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Dashboard schemas
class DashboardMetrics(BaseModel):
    """Dashboard metrics for SIM Analytics"""
    totalCancelledSims: int = Field(alias="total_cancelled_sims")
    totalActiveNotLinked: int = Field(alias="total_active_not_linked")
    totalProviderOnly: int = Field(alias="total_provider_only")
    totalTechToolOnly: int = Field(alias="total_techtool_only")
    potentialMonthlySavings: float = Field(alias="potential_monthly_savings")
    lastImportDate: Optional[datetime] = Field(alias="last_import_date")
    monthlyTrend: List[Dict[str, Any]] = Field(alias="monthly_trend", default=[])
    
    class Config:
        populate_by_name = True

class ImportTrend(BaseModel):
    """Import trend data"""
    date: str
    provider_imports: int
    techtool_imports: int
    total_records: int

class DiscrepancyTrend(BaseModel):
    """Discrepancy trend data"""
    date: str
    new_discrepancies: int
    resolved_discrepancies: int
    total_active: int

class DashboardData(BaseModel):
    """Dashboard data response"""
    metrics: DashboardMetrics
    import_trends: List[ImportTrend]
    discrepancy_trends: List[DiscrepancyTrend]
    recent_analyses: List[AnalysisResultResponse]

# Admin schemas
class RoleCreate(BaseModel):
    """Role creation request"""
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    permissions: List[str] = []

class RoleResponse(BaseModel):
    """Role response"""
    id: int
    name: str
    description: Optional[str]
    permissions: List[str] = []
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    """User update request"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    roles: Optional[List[str]] = None

class SystemHealth(BaseModel):
    """System health response"""
    database: str
    redis: str
    disk_usage: Dict[str, Any]
    memory_usage: Dict[str, Any]
    uptime: str
    version: str

# Standard Rate schemas
class StandardRateCreate(BaseModel):
    """Standard rate creation request"""
    provider: str = Field(..., description="Provider name (MTN, VODACOM, VODAFONE)")
    monthly_rate: float = Field(..., gt=0, description="Monthly rate in currency")
    notes: Optional[str] = None

class StandardRateUpdate(BaseModel):
    """Standard rate update request"""
    monthly_rate: Optional[float] = Field(None, gt=0, description="Monthly rate in currency")
    notes: Optional[str] = None

class StandardRateResponse(BaseModel):
    """Standard rate response"""
    id: str
    provider: str
    monthly_rate: float
    effective_date: datetime
    notes: Optional[str]
    updated_by: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Error schemas
class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
