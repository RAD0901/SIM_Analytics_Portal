"""
Import service for handling data import operations
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd
from app.business_logic import DataProcessor, Provider
from app.core.exceptions import DatabaseError, FileProcessingError
from app.database.connection import get_db
from app.models import ImportBatch, ProviderData, TechToolData, User
from app.services.email import send_import_completion_email
from app.services.file_processor import FileProcessor
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class ImportService:
    """Handle data import operations"""

    def __init__(self, db: Session):
        self.db = db
        self.file_processor = FileProcessor()

    async def process_import(self, batch_id: int, import_request: Dict[str, Any]):
        """Process a data import batch"""

        try:
            # Get import batch
            batch = (
                self.db.query(ImportBatch).filter(ImportBatch.id == batch_id).first()
            )
            if not batch:
                raise DatabaseError(f"Import batch {batch_id} not found")

            # Update status to processing
            batch.status = "processing"
            batch.started_at = datetime.utcnow()
            self.db.commit()

            logger.info(f"Starting import processing for batch {batch_id}")

            # Process the file
            df, quality_report = await self.file_processor.process_file(
                batch.file_path, batch.provider, batch.import_settings
            )

            # Apply business logic data processing
            processed_df = self._apply_business_logic_processing(df, batch.provider)

            # Update batch with initial stats
            batch.total_records = len(processed_df)
            batch.processed_records = 0
            self.db.commit()

            # Import data to database
            success_count, error_count, errors = await self._import_to_database(
                processed_df, batch, import_request["provider"]
            )

            # Update batch with final results
            batch.processed_records = success_count
            batch.error_records = error_count
            batch.status = "completed" if error_count == 0 else "completed_with_errors"
            batch.completed_at = datetime.utcnow()
            batch.quality_report = quality_report

            if errors:
                batch.error_message = f"Import completed with {error_count} errors"
                batch.error_details = errors[:100]  # Store first 100 errors

            self.db.commit()

            logger.info(
                f"Import completed: batch {batch_id}, {success_count} records processed, {error_count} errors"
            )

            # Send notification email
            user = self.db.query(User).filter(User.id == batch.created_by).first()
            if user:
                await send_import_completion_email(user.email, batch_id, batch.status)

        except Exception as e:
            logger.error(f"Import processing failed for batch {batch_id}: {str(e)}")

            # Update batch with error status
            batch = (
                self.db.query(ImportBatch).filter(ImportBatch.id == batch_id).first()
            )
            if batch:
                batch.status = "failed"
                batch.error_message = str(e)
                batch.completed_at = datetime.utcnow()
                self.db.commit()

            raise e

    async def _import_to_database(
        self, df: pd.DataFrame, batch: ImportBatch, provider: str
    ) -> tuple[int, int, List[str]]:
        """Import DataFrame to database"""

        success_count = 0
        error_count = 0
        errors = []

        # Determine target model
        if provider == "cellhire":
            model_class = ProviderData
            data_mapper = self._map_cellhire_data
        elif provider == "techtool":
            model_class = TechToolData
            data_mapper = self._map_techtool_data
        else:
            raise ValueError(f"Unknown provider: {provider}")

        # Process records in batches
        batch_size = 1000
        total_batches = (len(df) + batch_size - 1) // batch_size

        for i in range(0, len(df), batch_size):
            batch_df = df.iloc[i : i + batch_size]

            try:
                # Map and validate data
                records = []
                for _, row in batch_df.iterrows():
                    try:
                        mapped_data = data_mapper(row, batch.id)
                        record = model_class(**mapped_data)
                        records.append(record)
                    except Exception as e:
                        error_count += 1
                        errors.append(f"Row {i + len(records) + 1}: {str(e)}")

                # Bulk insert
                if records:
                    self.db.bulk_save_objects(records)
                    self.db.commit()
                    success_count += len(records)

                # Update progress
                batch.processed_records = success_count
                self.db.commit()

                logger.info(
                    f"Processed batch {(i // batch_size) + 1}/{total_batches}, {success_count} records imported"
                )

            except Exception as e:
                logger.error(f"Batch import failed: {str(e)}")
                error_count += len(batch_df)
                errors.append(f"Batch {(i // batch_size) + 1}: {str(e)}")
                self.db.rollback()

        return success_count, error_count, errors

    def _map_cellhire_data(self, row: pd.Series, batch_id: int) -> Dict[str, Any]:
        """Map CellHire data to ProviderData model"""

        return {
            "import_batch_id": batch_id,
            "sim_number": row.get("sim_number"),
            "status": row.get("status"),
            "activation_date": row.get("date_activated"),
            "data_usage_mb": self._safe_float(row.get("data_usage")),
            "monthly_cost": self._safe_float(row.get("cost")),
            "plan_type": row.get("plan_type"),
            "last_activity_date": row.get("last_activity"),
            "provider_specific_data": {
                "original_row": row.to_dict(),
                "provider": "cellhire",
            },
        }

    def _map_techtool_data(self, row: pd.Series, batch_id: int) -> Dict[str, Any]:
        """Map TechTool data to TechToolData model"""

        return {
            "import_batch_id": batch_id,
            "sim_number": row.get("sim_number"),
            "device_id": row.get("device_id"),
            "device_type": row.get("device_type"),
            "status": row.get("status"),
            "location": row.get("location"),
            "last_seen_date": row.get("last_seen"),
            "signal_strength": self._safe_int(row.get("signal_strength")),
            "network_provider": row.get("network"),
            "techtool_specific_data": {
                "original_row": row.to_dict(),
                "provider": "techtool",
            },
        }

    def _safe_float(self, value) -> Optional[float]:
        """Safely convert value to float"""
        if pd.isna(value):
            return None
        try:
            return float(value)
        except (ValueError, TypeError):
            return None

    def _safe_int(self, value) -> Optional[int]:
        """Safely convert value to int"""
        if pd.isna(value):
            return None
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return None

    def _apply_business_logic_processing(
        self, df: pd.DataFrame, provider_name: str
    ) -> pd.DataFrame:
        """Apply business logic data processing to imported data"""

        # Create data processor
        processor = DataProcessor()

        # Determine provider
        provider = Provider.MTN if provider_name.upper() == "MTN" else Provider.VODACOM

        # Apply SIM number processing
        if "sim_number" in df.columns:
            if provider == Provider.MTN:
                df["sim_number"] = df["sim_number"].apply(
                    lambda x: processor.process_mtn_sim_number(str(x))
                    if pd.notna(x)
                    else x
                )
            else:  # Vodacom
                df["sim_number"] = df["sim_number"].apply(
                    lambda x: processor.process_vodacom_sim_number(str(x))
                    if pd.notna(x)
                    else x
                )

        # Apply cell number processing
        if "cell_number" in df.columns:
            df["cell_number"] = df["cell_number"].apply(
                lambda x: processor.process_cell_number(str(x)) if pd.notna(x) else x
            )

        # Add processed timestamp
        df["processed_at"] = datetime.utcnow()

        return df

    async def get_import_statistics(self, batch_id: int) -> Dict[str, Any]:
        """Get import statistics for a batch"""

        batch = self.db.query(ImportBatch).filter(ImportBatch.id == batch_id).first()
        if not batch:
            raise DatabaseError(f"Import batch {batch_id} not found")

        stats = {
            "batch_info": {
                "id": batch.id,
                "provider": batch.provider,
                "filename": batch.filename,
                "status": batch.status,
                "created_at": batch.created_at,
                "completed_at": batch.completed_at,
            },
            "record_counts": {
                "total": batch.total_records or 0,
                "processed": batch.processed_records or 0,
                "errors": batch.error_records or 0,
                "success_rate": 0,
            },
            "quality_report": batch.quality_report or {},
            "errors": batch.error_details or [],
        }

        # Calculate success rate
        if batch.total_records and batch.total_records > 0:
            success_rate = (batch.processed_records or 0) / batch.total_records * 100
            stats["record_counts"]["success_rate"] = round(success_rate, 2)

        # Get data distribution if completed
        if batch.status in ["completed", "completed_with_errors"]:
            if batch.provider == "cellhire":
                data_stats = self._get_provider_data_stats(batch_id)
            else:  # techtool
                data_stats = self._get_techtool_data_stats(batch_id)

            stats["data_distribution"] = data_stats

        return stats

    def _get_provider_data_stats(self, batch_id: int) -> Dict[str, Any]:
        """Get statistics for provider data"""

        from sqlalchemy import func

        # Status distribution
        status_dist = (
            self.db.query(
                ProviderData.status, func.count(ProviderData.id).label("count")
            )
            .filter(ProviderData.import_batch_id == batch_id)
            .group_by(ProviderData.status)
            .all()
        )

        # Date range
        date_range = (
            self.db.query(
                func.min(ProviderData.activation_date).label("min_date"),
                func.max(ProviderData.activation_date).label("max_date"),
            )
            .filter(ProviderData.import_batch_id == batch_id)
            .first()
        )

        # Usage statistics
        usage_stats = (
            self.db.query(
                func.avg(ProviderData.data_usage_mb).label("avg_usage"),
                func.sum(ProviderData.data_usage_mb).label("total_usage"),
                func.avg(ProviderData.monthly_cost).label("avg_cost"),
            )
            .filter(ProviderData.import_batch_id == batch_id)
            .first()
        )

        return {
            "status_distribution": {row.status: row.count for row in status_dist},
            "date_range": {
                "earliest_activation": date_range.min_date,
                "latest_activation": date_range.max_date,
            },
            "usage_statistics": {
                "average_usage_mb": float(usage_stats.avg_usage)
                if usage_stats.avg_usage
                else 0,
                "total_usage_mb": float(usage_stats.total_usage)
                if usage_stats.total_usage
                else 0,
                "average_cost": float(usage_stats.avg_cost)
                if usage_stats.avg_cost
                else 0,
            },
        }

    def _get_techtool_data_stats(self, batch_id: int) -> Dict[str, Any]:
        """Get statistics for TechTool data"""

        from sqlalchemy import func

        # Status distribution
        status_dist = (
            self.db.query(
                TechToolData.status, func.count(TechToolData.id).label("count")
            )
            .filter(TechToolData.import_batch_id == batch_id)
            .group_by(TechToolData.status)
            .all()
        )

        # Device type distribution
        device_dist = (
            self.db.query(
                TechToolData.device_type, func.count(TechToolData.id).label("count")
            )
            .filter(TechToolData.import_batch_id == batch_id)
            .group_by(TechToolData.device_type)
            .all()
        )

        # Location distribution (top 10)
        location_dist = (
            self.db.query(
                TechToolData.location, func.count(TechToolData.id).label("count")
            )
            .filter(TechToolData.import_batch_id == batch_id)
            .group_by(TechToolData.location)
            .order_by(func.count(TechToolData.id).desc())
            .limit(10)
            .all()
        )

        return {
            "status_distribution": {row.status: row.count for row in status_dist},
            "device_distribution": {
                row.device_type: row.count for row in device_dist if row.device_type
            },
            "top_locations": {
                row.location: row.count for row in location_dist if row.location
            },
        }
