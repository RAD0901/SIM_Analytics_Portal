"""
SIM Analytics Platform - Database Models
SQLAlchemy ORM models for PostgreSQL backend
"""

import uuid
from datetime import datetime, timezone
from enum import Enum as PyEnum
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, relationship
from sqlalchemy.sql import func

Base = declarative_base()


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

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)


# Standard Rates Model
class StandardRate(BaseModel):
    __tablename__ = "standard_rates"

    provider = Column(Enum(ProviderType), unique=True, nullable=False)
    monthly_rate = Column(Numeric(10, 2), nullable=False)
    effective_date = Column(DateTime(timezone=True), nullable=False, default=func.now)
    notes = Column(Text, nullable=True)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Relationships
    updated_by_user = relationship("User", back_populates="updated_rates")

    __table_args__ = (
        Index("idx_standard_rates_provider", "provider"),
        CheckConstraint("monthly_rate > 0", name="ck_monthly_rate_positive"),
    )


# User Management Models
class Role(BaseModel):
    __tablename__ = "roles"

    # Use custom safe enum type that handles database values properly
    from app.database.custom_types import DatabaseUserRole

    name = Column(DatabaseUserRole(UserRole), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    # Relationships
    users = relationship("User", back_populates="role")
    role_permissions = relationship(
        "RolePermission", back_populates="role", cascade="all, delete-orphan"
    )


class Permission(BaseModel):
    __tablename__ = "permissions"

    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    resource = Column(String(50), nullable=False)  # e.g., 'users', 'imports', 'reports'
    action = Column(
        String(50), nullable=False
    )  # e.g., 'create', 'read', 'update', 'delete'

    # Relationships
    role_permissions = relationship(
        "RolePermission", back_populates="permission", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("resource", "action", name="uq_permission_resource_action"),
    )


class RolePermission(BaseModel):
    __tablename__ = "role_permissions"

    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id"), nullable=False)
    permission_id = Column(
        UUID(as_uuid=True), ForeignKey("permissions.id"), nullable=False
    )

    # Relationships
    role = relationship("Role", back_populates="role_permissions")
    permission = relationship("Permission", back_populates="role_permissions")

    __table_args__ = (
        UniqueConstraint("role_id", "permission_id", name="uq_role_permission"),
    )


class User(BaseModel):
    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id"), nullable=False)

    # Relationships
    role = relationship("Role", back_populates="users")
    import_batches = relationship("ImportBatch", back_populates="uploaded_by_user")
    reports = relationship("ReportHistory", back_populates="generated_by_user")
    audit_logs = relationship("AuditLog", back_populates="user")
    updated_rates = relationship("StandardRate", back_populates="updated_by_user")


# Data Import Models
class ImportBatch(BaseModel):
    __tablename__ = "import_batches"

    batch_type = Column(String(20), nullable=False)  # 'provider' or 'techtool'
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    provider = Column(Enum(ProviderType), nullable=True)  # Only for provider batches
    record_count = Column(Integer, default=0, nullable=False)
    processed_count = Column(Integer, default=0, nullable=False)
    error_count = Column(Integer, default=0, nullable=False)
    status = Column(Enum(BatchStatus), default=BatchStatus.PENDING, nullable=False)
    merge_option = Column(Enum(MergeOption), nullable=True)
    error_message = Column(Text, nullable=True)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    uploaded_by_user = relationship("User", back_populates="import_batches")
    provider_data = relationship(
        "ProviderData", back_populates="batch", cascade="all, delete-orphan"
    )
    techtool_data = relationship(
        "TechToolData", back_populates="batch", cascade="all, delete-orphan"
    )
    analysis_results = relationship("AnalysisResult", back_populates="batch")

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
    provider = Column(Enum(ProviderType), nullable=False)
    raw_sim_number = Column(String(50), nullable=True)  # Original format from file
    raw_cell_number = Column(String(50), nullable=True)  # Original format from file
    batch_id = Column(
        UUID(as_uuid=True), ForeignKey("import_batches.id"), nullable=False
    )
    row_number = Column(Integer, nullable=False)  # Original row in Excel/CSV

    # Relationships
    batch = relationship("ImportBatch", back_populates="provider_data")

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
    status = Column(Enum(SimStatus), nullable=False)
    customer = Column(String(255), nullable=True)
    date_added = Column(DateTime(timezone=True), nullable=False)
    date_removed = Column(DateTime(timezone=True), nullable=True)
    raw_sim_number = Column(String(50), nullable=True)  # Original format from file
    raw_cell_number = Column(String(50), nullable=True)  # Original format from file
    batch_id = Column(
        UUID(as_uuid=True), ForeignKey("import_batches.id"), nullable=False
    )
    row_number = Column(Integer, nullable=False)  # Original row in CSV

    # Relationships
    batch = relationship("ImportBatch", back_populates="techtool_data")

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

    analysis_type = Column(Enum(AnalysisType), nullable=False)
    sim_number = Column(String(20), nullable=False, index=True)
    cell_number = Column(String(20), nullable=False, index=True)
    provider = Column(Enum(ProviderType), nullable=True)
    status = Column(Enum(SimStatus), nullable=True)
    customer = Column(String(255), nullable=True)
    date_added = Column(DateTime(timezone=True), nullable=True)
    date_removed = Column(DateTime(timezone=True), nullable=True)
    potential_savings = Column(
        Numeric(10, 2), nullable=True
    )  # Monthly savings in currency
    batch_id = Column(
        UUID(as_uuid=True), ForeignKey("import_batches.id"), nullable=False
    )
    provider_batch_id = Column(UUID(as_uuid=True), nullable=True)
    techtool_batch_id = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    batch = relationship("ImportBatch", back_populates="analysis_results")

    __table_args__ = (
        Index("idx_analysis_type_provider", "analysis_type", "provider"),
        Index("idx_analysis_sim_cell", "sim_number", "cell_number"),
        Index("idx_analysis_batch_type", "batch_id", "analysis_type"),
        Index("idx_analysis_savings", "potential_savings"),
    )


# Reporting Models
class ReportHistory(BaseModel):
    __tablename__ = "report_history"

    name = Column(String(255), nullable=False)
    report_type = Column(Enum(ReportType), nullable=False)
    status = Column(Enum(ReportStatus), default=ReportStatus.GENERATING, nullable=False)
    file_path = Column(String(500), nullable=True)
    download_url = Column(String(500), nullable=True)
    file_size = Column(Integer, nullable=True)  # File size in bytes
    parameters = Column(Text, nullable=True)  # JSON string of report parameters
    generated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    downloaded_count = Column(Integer, default=0, nullable=False)
    error_message = Column(Text, nullable=True)

    # Relationships
    generated_by_user = relationship("User", back_populates="reports")

    __table_args__ = (
        Index("idx_report_status_expires", "status", "expires_at"),
        Index("idx_report_user_created", "generated_by", "created_at"),
    )


# Audit Logging Model
class AuditLog(BaseModel):
    __tablename__ = "audit_logs"

    table_name = Column(String(100), nullable=False)
    record_id = Column(UUID(as_uuid=True), nullable=False)
    action = Column(String(20), nullable=False)  # INSERT, UPDATE, DELETE
    old_values = Column(Text, nullable=True)  # JSON string of old values
    new_values = Column(Text, nullable=True)  # JSON string of new values
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent = Column(String(500), nullable=True)

    # Relationships
    user = relationship("User", back_populates="audit_logs")

    __table_args__ = (
        Index("idx_audit_table_record", "table_name", "record_id"),
        Index("idx_audit_user_action", "user_id", "action"),
        Index("idx_audit_created_at", "created_at"),
    )


# Dashboard Metrics View (Materialized View)
class DashboardMetrics(Base):
    __tablename__ = "dashboard_metrics"

    id = Column(Integer, primary_key=True)
    metric_date = Column(DateTime(timezone=True), nullable=False)
    total_cancelled_sims = Column(Integer, default=0)
    total_active_not_linked = Column(Integer, default=0)
    total_provider_only = Column(Integer, default=0)
    total_techtool_only = Column(Integer, default=0)
    potential_monthly_savings = Column(Numeric(12, 2), default=0)
    last_import_date = Column(DateTime(timezone=True), nullable=True)
    mtn_sim_count = Column(Integer, default=0)
    vodacom_sim_count = Column(Integer, default=0)

    __table_args__ = (
        Index("idx_dashboard_metrics_date", "metric_date"),
        UniqueConstraint("metric_date", name="uq_dashboard_metrics_date"),
    )
