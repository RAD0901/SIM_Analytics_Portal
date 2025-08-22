"""
File processing service for handling data imports
"""

import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
from app.core.exceptions import FileProcessingError, ValidationError
from app.utils.data_processing import normalize_sim_number, validate_sim_format
from app.utils.helpers import (
    clean_column_names,
    parse_date_flexible,
    standardize_status,
)

logger = logging.getLogger(__name__)


class FileProcessor:
    """Handle file processing and validation"""

    PROVIDER_SCHEMAS = {
        "cellhire": {
            "required_columns": ["sim_number", "status", "date_activated"],
            "optional_columns": ["data_usage", "cost", "plan_type", "last_activity"],
            "column_mappings": {
                "sim number": "sim_number",
                "sim_card": "sim_number",
                "iccid": "sim_number",
                "activation_date": "date_activated",
                "activated": "date_activated",
                "current_status": "status",
                "state": "status",
            },
        },
        "techtool": {
            "required_columns": ["sim_number", "device_id", "status", "location"],
            "optional_columns": [
                "last_seen",
                "device_type",
                "signal_strength",
                "network",
            ],
            "column_mappings": {
                "sim": "sim_number",
                "sim_card": "sim_number",
                "iccid": "sim_number",
                "device": "device_id",
                "device_name": "device_id",
                "last_update": "last_seen",
                "last_contact": "last_seen",
                "current_status": "status",
                "state": "status",
            },
        },
    }

    def __init__(self):
        self.supported_formats = [".csv", ".xlsx", ".xls"]

    async def validate_file(self, file_path: str, provider: str) -> Dict[str, Any]:
        """Validate file format and structure"""

        try:
            # Check file exists
            if not os.path.exists(file_path):
                raise FileProcessingError("File not found")

            # Check file extension
            file_ext = Path(file_path).suffix.lower()
            if file_ext not in self.supported_formats:
                raise FileProcessingError(f"Unsupported file format: {file_ext}")

            # Read file sample
            df = self._read_file_sample(file_path, provider)

            # Validate schema
            validation_result = self._validate_schema(df, provider)

            # Get file stats
            file_stats = self._get_file_stats(file_path, df)

            return {
                "valid": validation_result["valid"],
                "errors": validation_result["errors"],
                "warnings": validation_result["warnings"],
                "file_stats": file_stats,
                "column_mapping": validation_result["column_mapping"],
                "sample_data": df.head(5).to_dict("records") if not df.empty else [],
            }

        except Exception as e:
            logger.error(f"File validation failed: {str(e)}")
            raise FileProcessingError(f"File validation failed: {str(e)}")

    def _read_file_sample(
        self, file_path: str, provider: str, sample_size: int = 1000
    ) -> pd.DataFrame:
        """Read a sample of the file"""

        file_ext = Path(file_path).suffix.lower()

        try:
            if file_ext == ".csv":
                # Try different encodings
                for encoding in ["utf-8", "latin-1", "cp1252"]:
                    try:
                        df = pd.read_csv(
                            file_path, nrows=sample_size, encoding=encoding
                        )
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    raise FileProcessingError("Could not decode CSV file")

            elif file_ext in [".xlsx", ".xls"]:
                df = pd.read_excel(file_path, nrows=sample_size)
            else:
                raise FileProcessingError(f"Unsupported file format: {file_ext}")

            # Clean column names
            df.columns = clean_column_names(df.columns.tolist())

            return df

        except Exception as e:
            raise FileProcessingError(f"Could not read file: {str(e)}")

    def _validate_schema(self, df: pd.DataFrame, provider: str) -> Dict[str, Any]:
        """Validate file schema against provider requirements"""

        if provider not in self.PROVIDER_SCHEMAS:
            raise ValidationError(f"Unknown provider: {provider}")

        schema = self.PROVIDER_SCHEMAS[provider]
        errors = []
        warnings = []
        column_mapping = {}

        # Get available columns
        available_columns = df.columns.tolist()

        # Apply column mappings
        mapped_columns = available_columns.copy()
        for col in available_columns:
            col_lower = col.lower()
            if col_lower in schema["column_mappings"]:
                mapped_name = schema["column_mappings"][col_lower]
                column_mapping[col] = mapped_name
                mapped_columns[mapped_columns.index(col)] = mapped_name

        # Check required columns
        missing_required = []
        for required_col in schema["required_columns"]:
            if required_col not in mapped_columns:
                missing_required.append(required_col)

        if missing_required:
            errors.append(f"Missing required columns: {', '.join(missing_required)}")

        # Check for empty data
        if df.empty:
            errors.append("File contains no data")

        # Validate SIM number format (sample check)
        if "sim_number" in mapped_columns and not df.empty:
            sim_col = None
            for orig_col, mapped_col in column_mapping.items():
                if mapped_col == "sim_number":
                    sim_col = orig_col
                    break

            if sim_col and sim_col in df.columns:
                sample_sims = df[sim_col].dropna().head(10)
                invalid_sims = []

                for sim in sample_sims:
                    try:
                        normalized = normalize_sim_number(str(sim))
                        if not validate_sim_format(normalized):
                            invalid_sims.append(str(sim))
                    except:
                        invalid_sims.append(str(sim))

                if invalid_sims:
                    warnings.append(
                        f"Invalid SIM number format detected in samples: {', '.join(invalid_sims[:3])}"
                    )

        # Check for duplicate columns
        if len(available_columns) != len(set(available_columns)):
            warnings.append("Duplicate column names detected")

        # Additional validations based on provider
        if provider == "cellhire":
            self._validate_cellhire_specific(df, column_mapping, warnings)
        elif provider == "techtool":
            self._validate_techtool_specific(df, column_mapping, warnings)

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "column_mapping": column_mapping,
        }

    def _validate_cellhire_specific(
        self, df: pd.DataFrame, column_mapping: Dict[str, str], warnings: List[str]
    ):
        """CellHire specific validations"""

        # Check date format
        date_col = None
        for orig_col, mapped_col in column_mapping.items():
            if mapped_col == "date_activated":
                date_col = orig_col
                break

        if date_col and date_col in df.columns:
            sample_dates = df[date_col].dropna().head(5)
            invalid_dates = 0

            for date_val in sample_dates:
                try:
                    parse_date_flexible(str(date_val))
                except:
                    invalid_dates += 1

            if invalid_dates > 0:
                warnings.append(
                    f"Invalid date format detected in {invalid_dates} sample records"
                )

        # Check status values
        status_col = None
        for orig_col, mapped_col in column_mapping.items():
            if mapped_col == "status":
                status_col = orig_col
                break

        if status_col and status_col in df.columns:
            unique_statuses = df[status_col].dropna().unique()
            unknown_statuses = []

            for status in unique_statuses:
                try:
                    standardize_status(str(status), "cellhire")
                except:
                    unknown_statuses.append(str(status))

            if unknown_statuses:
                warnings.append(
                    f"Unknown status values: {', '.join(unknown_statuses[:3])}"
                )

    def _validate_techtool_specific(
        self, df: pd.DataFrame, column_mapping: Dict[str, str], warnings: List[str]
    ):
        """TechTool specific validations"""

        # Check device ID format
        device_col = None
        for orig_col, mapped_col in column_mapping.items():
            if mapped_col == "device_id":
                device_col = orig_col
                break

        if device_col and device_col in df.columns:
            sample_devices = df[device_col].dropna().head(10)
            empty_devices = sample_devices.apply(lambda x: str(x).strip() == "").sum()

            if empty_devices > 0:
                warnings.append(f"Empty device IDs detected in sample data")

        # Check location data
        location_col = None
        for orig_col, mapped_col in column_mapping.items():
            if mapped_col == "location":
                location_col = orig_col
                break

        if location_col and location_col in df.columns:
            sample_locations = df[location_col].dropna().head(10)
            empty_locations = sample_locations.apply(
                lambda x: str(x).strip() == ""
            ).sum()

            if empty_locations > 0:
                warnings.append(f"Empty location data detected in sample records")

    def _get_file_stats(self, file_path: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Get file statistics"""

        file_size = os.path.getsize(file_path)

        return {
            "file_size": file_size,
            "file_size_mb": round(file_size / (1024 * 1024), 2),
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "column_names": df.columns.tolist(),
            "has_null_values": df.isnull().any().any(),
            "estimated_total_rows": self._estimate_total_rows(file_path, len(df)),
        }

    def _estimate_total_rows(self, file_path: str, sample_rows: int) -> Optional[int]:
        """Estimate total rows in file"""

        try:
            file_ext = Path(file_path).suffix.lower()

            if file_ext == ".csv":
                # Count lines in CSV
                with open(file_path, "r", encoding="utf-8") as f:
                    return sum(1 for _ in f) - 1  # Subtract header
            else:
                # For Excel files, return None (would need to read entire file)
                return None

        except:
            return None

    async def process_file(
        self, file_path: str, provider: str, import_settings: Dict[str, Any]
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Process file and return cleaned DataFrame"""

        try:
            # Read full file
            df = self._read_full_file(file_path, import_settings)

            # Apply column mappings
            df = self._apply_column_mappings(df, provider)

            # Clean and normalize data
            df = self._clean_data(df, provider)

            # Validate data quality
            quality_report = self._generate_quality_report(df, provider)

            return df, quality_report

        except Exception as e:
            logger.error(f"File processing failed: {str(e)}")
            raise FileProcessingError(f"File processing failed: {str(e)}")

    def _read_full_file(
        self, file_path: str, import_settings: Dict[str, Any]
    ) -> pd.DataFrame:
        """Read the complete file"""

        file_ext = Path(file_path).suffix.lower()

        if file_ext == ".csv":
            df = pd.read_csv(
                file_path,
                encoding=import_settings.get("encoding", "utf-8"),
                delimiter=import_settings.get("delimiter", ","),
                header=0 if import_settings.get("has_header", True) else None,
            )
        elif file_ext in [".xlsx", ".xls"]:
            df = pd.read_excel(
                file_path, header=0 if import_settings.get("has_header", True) else None
            )

        # Clean column names
        df.columns = clean_column_names(df.columns.tolist())

        return df

    def _apply_column_mappings(self, df: pd.DataFrame, provider: str) -> pd.DataFrame:
        """Apply column mappings for the provider"""

        schema = self.PROVIDER_SCHEMAS[provider]
        rename_dict = {}

        for col in df.columns:
            col_lower = col.lower()
            if col_lower in schema["column_mappings"]:
                rename_dict[col] = schema["column_mappings"][col_lower]

        return df.rename(columns=rename_dict)

    def _clean_data(self, df: pd.DataFrame, provider: str) -> pd.DataFrame:
        """Clean and normalize data"""

        # Normalize SIM numbers
        if "sim_number" in df.columns:
            df["sim_number"] = df["sim_number"].apply(
                lambda x: normalize_sim_number(str(x)) if pd.notna(x) else x
            )

        # Standardize status values
        if "status" in df.columns:
            df["status"] = df["status"].apply(
                lambda x: standardize_status(str(x), provider) if pd.notna(x) else x
            )

        # Parse dates
        date_columns = ["date_activated", "last_seen", "last_activity"]
        for col in date_columns:
            if col in df.columns:
                df[col] = df[col].apply(
                    lambda x: parse_date_flexible(str(x)) if pd.notna(x) else x
                )

        # Remove duplicates based on SIM number
        if "sim_number" in df.columns:
            initial_count = len(df)
            df = df.drop_duplicates(subset=["sim_number"], keep="first")
            final_count = len(df)

            if initial_count != final_count:
                logger.info(
                    f"Removed {initial_count - final_count} duplicate SIM records"
                )

        return df

    def _generate_quality_report(
        self, df: pd.DataFrame, provider: str
    ) -> Dict[str, Any]:
        """Generate data quality report"""

        report = {
            "total_records": len(df),
            "null_counts": df.isnull().sum().to_dict(),
            "duplicate_sims": 0,
            "invalid_formats": {},
            "data_completeness": {},
        }

        # Check for remaining duplicates
        if "sim_number" in df.columns:
            report["duplicate_sims"] = df["sim_number"].duplicated().sum()

        # Calculate completeness
        for col in df.columns:
            total = len(df)
            non_null = df[col].notna().sum()
            report["data_completeness"][col] = (
                round((non_null / total) * 100, 2) if total > 0 else 0
            )

        # Validate formats
        if "sim_number" in df.columns:
            invalid_sims = 0
            for sim in df["sim_number"].dropna():
                if not validate_sim_format(str(sim)):
                    invalid_sims += 1
            report["invalid_formats"]["sim_number"] = invalid_sims

        return report
