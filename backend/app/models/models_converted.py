"""
SIM Analytics Platform - Database Models
SQLAlchemy ORM models for PostgreSQL backend
Using modern SQLAlchemy 2.0+ declarative style with type annotations
"""

import uuid
from datetime import datetime, timezone
from enum import Enum as PyEnum
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Modern SQLAlchemy 2.0+ declarative base"""
    pass


# Enums
class ProviderType(PyEnum):
    MTN = "MTN"
    VODACOM = "Vodacom"


class SimStatus(PyEnum):
    ACTIVE = "Active"
    PROVISIONED = "Provisioned"
    CANCELED = "Canceled"
    SUSPENDED = "Suspended"


class UserRole(PyEnum):
    ADMIN = "Admin"
    ANALYST = "Analyst"
    VIEWER = "Viewer"


class BatchStatus(PyEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class MergeOption(PyEnum):
    SIM_AND_CELL = "sim-and-cell"


class AnalysisType(PyEnum):
    CANCELLED_SIMS = "cancelled-sims"
    ACTIVE_NOT_LINKED = "active-not-linked"
    PROVIDER_ONLY = "provider-only"
    TECHTOOL_ONLY = "techtool-only"


class ReportType(PyEnum):
    EXCEL = "excel"
    CSV = "csv"


class ReportStatus(PyEnum):
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


# Base model with common fields
class BaseModel(Base):
    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


# Standard Rates Model
class StandardRate(BaseModel):
    __tablename__ = "standard_rates"

    provider: Mapped[ProviderType] = mapped_column(Enum(ProviderType), unique=True, nullable=False)
    monthly_rate: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    effective_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=func.now)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Relationships
    updated_by_user: Mapped["User"] = relationship("User", back_populates="updated_rates")

    __table_args__ = (
        Index("idx_standard_rates_provider", "provider"),
        CheckConstraint("monthly_rate > 0", name="ck_monthly_rate_positive"),
    )


# User Management Models
class Role(BaseModel):
    __tablename__ = "roles"

    # Use custom safe enum type that handles database values properly
    from app.database.custom_types import DatabaseUserRole

    name: Mapped[UserRole] = mapped_column(DatabaseUserRole(UserRole), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    users: Mapped[List["User"]] = relationship("User", back_populates="role")
    role_permissions: Mapped[List["RolePermission"]] = relationship(
        "RolePermission", back_populates="role", cascade="all, delete-orphan"
    )


class Permission(BaseModel):
    __tablename__ = "permissions"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resource: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., 'users', 'imports', 'reports'
    action: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # e.g., 'create', 'read', 'update', 'delete'

    # Relationships
    role_permissions: Mapped[List["RolePermission"]] = relationship(
        "RolePermission", back_populates="permission", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("resource", "action", name="uq_permission_resource_action"),
    )


class RolePermission(BaseModel):
    __tablename__ = "role_permissions"

    role_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("roles.id"), nullable=False)
    permission_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("permissions.id"), nullable=False
    )

    # Relationships
    role: Mapped["Role"] = relationship("Role", back_populates="role_permissions")
    permission: Mapped["Permission"] = relationship("Permission", back_populates="role_permissions")

    __table_args__ = (
        UniqueConstraint("role_id", "permission_id", name="uq_role_permission"),
    )


class User(BaseModel):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    role_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("roles.id"), nullable=False)

    # Password reset fields
    password_reset_token: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Relationships
    role: Mapped["Role"] = relationship("Role", back_populates="users")
    import_batches: Mapped[List["ImportBatch"]] = relationship("ImportBatch", back_populates="uploaded_by_user")
    reports: Mapped[List["ReportHistory"]] = relationship("ReportHistory", back_populates="generated_by_user")
    audit_logs: Mapped[List["AuditLog"]] = relationship("AuditLog", back_populates="user")
    updated_rates: Mapped[List["StandardRate"]] = relationship("StandardRate", back_populates="updated_by_user")


# Data Import Models
class ImportBatch(BaseModel):
    __tablename__ = "import_batches"

    batch_type: Mapped[str] = mapped_column(String(20), nullable=False)  # 'provider' or 'techtool'
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    provider: Mapped[Optional[ProviderType]] = mapped_column(Enum(ProviderType), nullable=True)  # Only for provider batches
    record_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    processed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[BatchStatus] = mapped_column(Enum(BatchStatus), default=BatchStatus.PENDING, nullable=False)
    merge_option: Mapped[Optional[MergeOption]] = mapped_column(Enum(MergeOption), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    uploaded_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    uploaded_by_user: Mapped["User"] = relationship("User", back_populates="import_batches")
    provider_data = relationship(
        "ProviderData", back_populates="batch", cascade="all, delete-orphan"
    )
    techtool_data = relationship(
        "TechToolData", back_populates="batch", cascade="all, delete-orphan"
    )
    analysis_results: Mapped[List["AnalysisResult"]] = relationship("AnalysisResult", back_populates="batch")

    __table_args__ = (
        Index("idx_import_batch_status", "status"),
        Index("idx_import_batch_type_provider", "batch_type", "provider"),
        CheckConstraint(
            "(batch_type = 'provider' AND provider IS NOT NULL) OR (batch_type = 'techtool' AND provider IS NULL)",
            name="ck_provider_batch_type",
        ),
    )


# Core Data Models
class ProviderData(BaseModel):
    __tablename__ = "provider_data"

    sim_number = Column(
        String(20), nullable=False, index=True
    )  # Normalized to 20 digits
    cell_number = Column(
        String(20), nullable=False, index=True
    )  # Normalized to 20 digits
    provider: Mapped[ProviderType] = mapped_column(Enum(ProviderType), nullable=False)
    raw_sim_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # Original format from file
    raw_cell_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # Original format from file
    batch_id = Column(
        UUID(as_uuid=True), ForeignKey("import_batches.id"), nullable=False
    )
    row_number: Mapped[int] = mapped_column(Integer, nullable=False)  # Original row in Excel/CSV

    # Relationships
    batch: Mapped["ImportBatch"] = relationship("ImportBatch", back_populates="provider_data")

    __table_args__ = (
        Index("idx_provider_sim_cell", "sim_number", "cell_number"),
        Index("idx_provider_sim_only", "sim_number"),
        Index("idx_provider_batch_provider", "batch_id", "provider"),
        UniqueConstraint(
            "sim_number", "cell_number", "batch_id", name="uq_provider_sim_cell_batch"
        ),
    )


class TechToolData(BaseModel):
    __tablename__ = "techtool_data"

    sim_number = Column(
        String(20), nullable=False, index=True
    )  # Normalized to 20 digits
    cell_number = Column(
        String(20), nullable=False, index=True
    )  # Normalized to 20 digits
    status: Mapped[SimStatus] = mapped_column(Enum(SimStatus), nullable=False)
    customer: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    date_added: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    date_removed: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    raw_sim_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # Original format from file
    raw_cell_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # Original format from file
    batch_id = Column(
        UUID(as_uuid=True), ForeignKey("import_batches.id"), nullable=False
    )
    row_number: Mapped[int] = mapped_column(Integer, nullable=False)  # Original row in CSV

    # Relationships
    batch: Mapped["ImportBatch"] = relationship("ImportBatch", back_populates="techtool_data")

    __table_args__ = (
        Index("idx_techtool_sim_cell", "sim_number", "cell_number"),
        Index("idx_techtool_sim_only", "sim_number"),
        Index("idx_techtool_status", "status"),
        Index("idx_techtool_customer", "customer"),
        Index("idx_techtool_batch_status", "batch_id", "status"),
        UniqueConstraint(
            "sim_number", "cell_number", "batch_id", name="uq_techtool_sim_cell_batch"
        ),
    )


# Analysis Results Model
class AnalysisResult(BaseModel):
    __tablename__ = "analysis_results"

    analysis_type: Mapped[AnalysisType] = mapped_column(Enum(AnalysisType), nullable=False)
    sim_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    cell_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    provider: Mapped[Optional[ProviderType]] = mapped_column(Enum(ProviderType), nullable=True)
    status: Mapped[Optional[SimStatus]] = mapped_column(Enum(SimStatus), nullable=True)
    customer: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    date_added: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    date_removed: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    potential_savings = Column(
        Numeric(10, 2), nullable=True
    )  # Monthly savings in currency
    batch_id = Column(
        UUID(as_uuid=True), ForeignKey("import_batches.id"), nullable=False
    )
    provider_batch_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    techtool_batch_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)

    # Relationships
    batch: Mapped["ImportBatch"] = relationship("ImportBatch", back_populates="analysis_results")

    __table_args__ = (
        Index("idx_analysis_type_provider", "analysis_type", "provider"),
        Index("idx_analysis_sim_cell", "sim_number", "cell_number"),
        Index("idx_analysis_batch_type", "batch_id", "analysis_type"),
        Index("idx_analysis_savings", "potential_savings"),
    )


# Reporting Models
class ReportHistory(BaseModel):
    __tablename__ = "report_history"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    report_type: Mapped[ReportType] = mapped_column(Enum(ReportType), nullable=False)
    status: Mapped[ReportStatus] = mapped_column(Enum(ReportStatus), default=ReportStatus.GENERATING, nullable=False)
    file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    download_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # File size in bytes
    parameters: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string of report parameters
    generated_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    downloaded_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    generated_by_user: Mapped["User"] = relationship("User", back_populates="reports")

    __table_args__ = (
        Index("idx_report_status_expires", "status", "expires_at"),
        Index("idx_report_user_created", "generated_by", "created_at"),
    )


# Audit Logging Model
class AuditLog(BaseModel):
    __tablename__ = "audit_logs"

    table_name: Mapped[str] = mapped_column(String(100), nullable=False)
    record_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    action: Mapped[str] = mapped_column(String(20), nullable=False)  # INSERT, UPDATE, DELETE
    old_values: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string of old values
    new_values: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string of new values
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="audit_logs")

    __table_args__ = (
        Index("idx_audit_table_record", "table_name", "record_id"),
        Index("idx_audit_user_action", "user_id", "action"),
        Index("idx_audit_created_at", "created_at"),
    )


# Dashboard Metrics View (Materialized View)
class DashboardMetrics(Base):
    __tablename__ = "dashboard_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    metric_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    total_cancelled_sims: Mapped[int] = mapped_column(Integer, default=0)
    total_active_not_linked: Mapped[int] = mapped_column(Integer, default=0)
    total_provider_only: Mapped[int] = mapped_column(Integer, default=0)
    total_techtool_only: Mapped[int] = mapped_column(Integer, default=0)
    potential_monthly_savings: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    last_import_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    mtn_sim_count: Mapped[int] = mapped_column(Integer, default=0)
    vodacom_sim_count: Mapped[int] = mapped_column(Integer, default=0)

    __table_args__ = (
        Index("idx_dashboard_metrics_date", "metric_date"),
        UniqueConstraint("metric_date", name="uq_dashboard_metrics_date"),
    )
