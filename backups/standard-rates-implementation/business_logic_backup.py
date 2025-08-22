"""
Business Logic Implementation for SIM Analytics Platform
Handles MTN/Vodacom data processing, merge algorithms, and analysis
"""

import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class Provider(Enum):
    MTN = "MTN"
    VODACOM = "Vodacom"


class MergeOption(Enum):
    SIM_AND_CELL = "sim-and-cell"


class AnalysisType(Enum):
    CANCELLED_SIMS = "cancelled-sims"
    ACTIVE_NOT_LINKED = "active-not-linked"
    PROVIDER_ONLY = "provider-only"
    TECHTOOL_ONLY = "techtool-only"


@dataclass
class SimRecord:
    """Standard SIM record structure"""

    sim_number: str
    cell_number: Optional[str] = None
    customer: Optional[str] = None
    provider: Optional[Provider] = None
    date_added: Optional[date] = None
    date_removed: Optional[date] = None
    status: Optional[str] = None
    source: str = "unknown"  # "provider" or "techtool"
    batch_id: Optional[str] = None


@dataclass
class AnalysisResult:
    """Analysis result structure"""

    type: AnalysisType
    sim_number: str
    cell_number: Optional[str] = None
    provider: Optional[Provider] = None
    customer: Optional[str] = None
    status: Optional[str] = None
    date_added: Optional[date] = None
    date_removed: Optional[date] = None
    potential_savings: Optional[Decimal] = None
    batch_id: str = ""
    created_at: Optional[datetime] = None


class DataProcessor:
    """Core data processing logic for SIM analytics"""

    def __init__(
        self,
        mtn_prefix_to_remove: str = "8927",
        sim_number_length: int = 20,
        cell_number_length: int = 20,
        standard_rates_service = None,
    ):
        self.mtn_prefix_to_remove = mtn_prefix_to_remove
        self.sim_number_length = sim_number_length
        self.cell_number_length = cell_number_length
        self.standard_rates_service = standard_rates_service

    def process_mtn_sim_number(self, sim_number: str) -> str:
        """
        Process MTN SIM number by removing 8927 prefix and padding to 20 digits

        Args:
            sim_number: Raw SIM number from MTN data

        Returns:
            Processed SIM number padded to 20 digits
        """
        # Remove any non-digit characters
        clean_number = re.sub(r"\D", "", str(sim_number))

        # Remove MTN prefix if present
        if clean_number.startswith(self.mtn_prefix_to_remove):
            clean_number = clean_number[len(self.mtn_prefix_to_remove) :]

        # Pad to required length
        return clean_number.ljust(self.sim_number_length, "0")

    def process_vodacom_sim_number(self, sim_number: str) -> str:
        """
        Process Vodacom SIM number by padding to 20 digits

        Args:
            sim_number: Raw SIM number from Vodacom data

        Returns:
            Processed SIM number padded to 20 digits
        """
        # Remove any non-digit characters
        clean_number = re.sub(r"\D", "", str(sim_number))

        # For Vodacom, we may also need to remove 8927 prefix
        if clean_number.startswith(self.mtn_prefix_to_remove):
            clean_number = clean_number[len(self.mtn_prefix_to_remove) :]

        # Pad to required length
        return clean_number.ljust(self.sim_number_length, "0")

    def process_cell_number(self, cell_number: str) -> str:
        """
        Process cell number by padding to 20 digits

        Args:
            cell_number: Raw cell number

        Returns:
            Processed cell number padded to 20 digits
        """
        # Remove any non-digit characters
        clean_number = re.sub(r"\D", "", str(cell_number))

        # Pad to required length
        return clean_number.ljust(self.cell_number_length, "0")

    def process_sim_record(
        self, record: Dict, provider: Provider, source: str
    ) -> SimRecord:
        """
        Process a raw data record into a standardized SimRecord

        Args:
            record: Raw data dictionary
            provider: Provider type (MTN/Vodacom)
            source: Data source ("provider" or "techtool")

        Returns:
            Processed SimRecord
        """
        # Process SIM number based on provider
        raw_sim = record.get("sim_number", "")
        if provider == Provider.MTN:
            processed_sim = self.process_mtn_sim_number(raw_sim)
        else:
            processed_sim = self.process_vodacom_sim_number(raw_sim)

        # Process cell number if present
        cell_number = None
        if "cell_number" in record and record["cell_number"]:
            cell_number = self.process_cell_number(record["cell_number"])

        # Parse dates
        date_added = None
        date_removed = None

        if record.get("date_added"):
            try:
                date_added = datetime.strptime(record["date_added"], "%Y-%m-%d").date()
            except (ValueError, TypeError):
                pass

        if record.get("date_removed"):
            try:
                date_removed = datetime.strptime(
                    record["date_removed"], "%Y-%m-%d"
                ).date()
            except (ValueError, TypeError):
                pass

        return SimRecord(
            sim_number=processed_sim,
            cell_number=cell_number,
            customer=record.get("customer"),
            provider=provider,
            date_added=date_added,
            date_removed=date_removed,
            status=record.get("status"),
            source=source,
            batch_id=record.get("batch_id"),
        )


class MergeEngine:
    """Handles merging of provider and TechTool data"""

    def __init__(self, processor: DataProcessor):
        self.processor = processor

    def merge_records(
        self, provider_records: List[SimRecord], techtool_records: List[SimRecord]
    ) -> Dict[str, List[SimRecord]]:
        """
        Merge provider and TechTool records based on SIM and Cell numbers

        Args:
            provider_records: List of provider records
            techtool_records: List of TechTool records
            merge_option: Always uses SIM_AND_CELL matching

        Returns:
            Dictionary with categorized merged records
        """
        # Create lookup dictionaries using SIM + Cell number combination
        provider_lookup = {
            f"{r.sim_number}_{r.cell_number or ''}": r for r in provider_records
        }
        techtool_lookup = {
            f"{r.sim_number}_{r.cell_number or ''}": r for r in techtool_records
        }

        # Find matches and categorize
        provider_keys = set(provider_lookup.keys())
        techtool_keys = set(techtool_lookup.keys())

        matched_keys = provider_keys & techtool_keys
        provider_only_keys = provider_keys - techtool_keys
        techtool_only_keys = techtool_keys - provider_keys

        return {
            "matched": [
                self._merge_record_pair(provider_lookup[key], techtool_lookup[key])
                for key in matched_keys
            ],
            "provider_only": [provider_lookup[key] for key in provider_only_keys],
            "techtool_only": [techtool_lookup[key] for key in techtool_only_keys],
        }

    def _merge_record_pair(
        self, provider_record: SimRecord, techtool_record: SimRecord
    ) -> SimRecord:
        """Merge a pair of matching records"""
        # Provider record takes precedence for most fields
        merged = SimRecord(
            sim_number=provider_record.sim_number,
            cell_number=provider_record.cell_number or techtool_record.cell_number,
            customer=provider_record.customer or techtool_record.customer,
            provider=provider_record.provider,
            date_added=provider_record.date_added or techtool_record.date_added,
            date_removed=provider_record.date_removed,
            status=provider_record.status,
            source="merged",
            batch_id=f"{provider_record.batch_id}_{techtool_record.batch_id}",
        )
        return merged


class AnalysisEngine:
    """Performs various analyses on SIM data"""

    def __init__(self, processor: DataProcessor, standard_rates_service=None):
        self.processor = processor
        self.standard_rates_service = standard_rates_service

    def run_cancellation_analysis(
        self, records: List[SimRecord]
    ) -> List[AnalysisResult]:
        """
        Identify cancelled SIMs and calculate potential savings

        Args:
            records: List of SIM records to analyze

        Returns:
            List of analysis results for cancelled SIMs
        """
        results = []

        for record in records:
            if record.date_removed:  # SIM is cancelled
                # Calculate potential monthly savings using standard rates
                savings = Decimal("0.00")
                
                if record.provider and self.standard_rates_service:
                    # Convert Provider enum to ProviderType enum for the service
                    from app.models import ProviderType
                    try:
                        provider_type = ProviderType(record.provider.value)
                        rate = self.standard_rates_service.get_rate_by_provider(provider_type)
                        if rate:
                            savings = rate
                    except (ValueError, AttributeError):
                        # Fallback to default if provider not found or invalid
                        savings = Decimal("3.80")  # Default fallback rate
                else:
                    # Fallback for when no standard rates service is available
                    savings = Decimal("3.80")  # Default fallback rate

                result = AnalysisResult(
                    type=AnalysisType.CANCELLED_SIMS,
                    sim_number=record.sim_number,
                    cell_number=record.cell_number,
                    provider=record.provider,
                    customer=record.customer,
                    status=record.status,
                    date_added=record.date_added,
                    date_removed=record.date_removed,
                    potential_savings=savings,
                    batch_id=record.batch_id or "",
                    created_at=datetime.now(),
                )
                results.append(result)

        return results

    def run_active_not_linked_analysis(
        self, provider_records: List[SimRecord], techtool_records: List[SimRecord]
    ) -> List[AnalysisResult]:
        """
        Find active SIMs in provider data that are not in TechTool data

        Args:
            provider_records: Provider data records
            techtool_records: TechTool data records

        Returns:
            List of analysis results for active unlinked SIMs
        """
        results = []

        # Create lookup set of TechTool SIM numbers
        techtool_sims = {r.sim_number for r in techtool_records}

        for record in provider_records:
            # Check if SIM is active (no removal date) and not in TechTool
            if (
                not record.date_removed
                and record.status != "Cancelled"
                and record.sim_number not in techtool_sims
            ):
                result = AnalysisResult(
                    type=AnalysisType.ACTIVE_NOT_LINKED,
                    sim_number=record.sim_number,
                    cell_number=record.cell_number,
                    provider=record.provider,
                    customer=record.customer,
                    status=record.status,
                    date_added=record.date_added,
                    batch_id=record.batch_id or "",
                    created_at=datetime.now(),
                )
                results.append(result)

        return results

    def run_provider_only_analysis(
        self, provider_only_records: List[SimRecord]
    ) -> List[AnalysisResult]:
        """
        Analyze records that exist only in provider data

        Args:
            provider_only_records: Records found only in provider data

        Returns:
            List of analysis results
        """
        results = []

        for record in provider_only_records:
            result = AnalysisResult(
                type=AnalysisType.PROVIDER_ONLY,
                sim_number=record.sim_number,
                cell_number=record.cell_number,
                provider=record.provider,
                customer=record.customer,
                status=record.status,
                date_added=record.date_added,
                date_removed=record.date_removed,
                batch_id=record.batch_id or "",
                created_at=datetime.now(),
            )
            results.append(result)

        return results

    def run_techtool_only_analysis(
        self, techtool_only_records: List[SimRecord]
    ) -> List[AnalysisResult]:
        """
        Analyze records that exist only in TechTool data

        Args:
            techtool_only_records: Records found only in TechTool data

        Returns:
            List of analysis results
        """
        results = []

        for record in techtool_only_records:
            result = AnalysisResult(
                type=AnalysisType.TECHTOOL_ONLY,
                sim_number=record.sim_number,
                cell_number=record.cell_number,
                provider=record.provider,
                customer=record.customer,
                status=record.status,
                date_added=record.date_added,
                batch_id=record.batch_id or "",
                created_at=datetime.now(),
            )
            results.append(result)

        return results

    def calculate_cost_savings(
        self, analysis_results: List[AnalysisResult]
    ) -> Dict[str, Any]:
        """
        Calculate total cost savings from analysis results

        Args:
            analysis_results: List of analysis results

        Returns:
            Dictionary with cost savings breakdown
        """
        total_savings = Decimal("0.00")
        sim_count = 0
        cell_count = 0

        for result in analysis_results:
            if result.potential_savings:
                total_savings += result.potential_savings
                sim_count += 1
                if result.cell_number:
                    cell_count += 1

        return {
            "total_monthly_savings": total_savings,
            "total_annual_savings": total_savings * 12,
            "cancelled_sim_count": sim_count,
            "cancelled_cell_count": cell_count,
            "average_savings_per_sim": total_savings / sim_count
            if sim_count > 0
            else Decimal("0.00"),
        }


class SimAnalyticsPlatform:
    """Main platform class that orchestrates all business logic"""

    def __init__(self, standard_rates_service=None, **config):
        """Initialize platform with configuration"""
        self.processor = DataProcessor(standard_rates_service=standard_rates_service, **config)
        self.merge_engine = MergeEngine(self.processor)
        self.analysis_engine = AnalysisEngine(self.processor, standard_rates_service=standard_rates_service)

    def process_upload(
        self, data: List[Dict], file_type: str, provider: Optional[Provider] = None
    ) -> List[SimRecord]:
        """
        Process uploaded data file

        Args:
            data: Raw data from uploaded file
            file_type: "provider" or "techtool"
            provider: Provider type for provider files

        Returns:
            List of processed SimRecord objects
        """
        records = []

        for row in data:
            if file_type == "provider" and provider:
                record = self.processor.process_sim_record(row, provider, "provider")
            else:  # techtool
                # For TechTool data, try to detect provider from SIM number
                detected_provider = self._detect_provider(row.get("sim_number", ""))
                record = self.processor.process_sim_record(
                    row, detected_provider, "techtool"
                )

            records.append(record)

        return records

    def _detect_provider(self, sim_number: str) -> Provider:
        """Attempt to detect provider from SIM number patterns"""
        # This is a simplified detection - in reality, you'd have more sophisticated logic
        clean_number = re.sub(r"\D", "", str(sim_number))

        # Example logic - adjust based on actual provider number ranges
        if clean_number.startswith("892710") or clean_number.startswith("892711"):
            return Provider.MTN
        elif clean_number.startswith("892720") or clean_number.startswith("892721"):
            return Provider.VODACOM
        else:
            return Provider.MTN  # Default fallback

    def run_comprehensive_analysis(
        self, provider_records: List[SimRecord], techtool_records: List[SimRecord]
    ) -> Dict[str, Any]:
        """
        Run comprehensive analysis on the data using SIM + Cell number matching

        Args:
            provider_records: Provider data records
            techtool_records: TechTool data records

        Returns:
            Dictionary with all analysis results
        """
        # Merge records using SIM + Cell number matching
        merged_data = self.merge_engine.merge_records(
            provider_records, techtool_records
        )

        # Run all analyses
        analyses = {}

        # Cancellation analysis on all provider records
        analyses["cancelled_sims"] = self.analysis_engine.run_cancellation_analysis(
            provider_records
        )

        # Active not linked analysis
        analyses[
            "active_not_linked"
        ] = self.analysis_engine.run_active_not_linked_analysis(
            provider_records, techtool_records
        )

        # Provider only analysis
        analyses["provider_only"] = self.analysis_engine.run_provider_only_analysis(
            merged_data["provider_only"]
        )

        # TechTool only analysis
        analyses["techtool_only"] = self.analysis_engine.run_techtool_only_analysis(
            merged_data["techtool_only"]
        )

        # Calculate cost savings
        cost_savings = self.analysis_engine.calculate_cost_savings(
            analyses["cancelled_sims"]
        )

        return {
            "analyses": analyses,
            "cost_savings": cost_savings,
            "merge_summary": {
                "matched_records": len(merged_data["matched"]),
                "provider_only_records": len(merged_data["provider_only"]),
                "techtool_only_records": len(merged_data["techtool_only"]),
                "total_provider_records": len(provider_records),
                "total_techtool_records": len(techtool_records),
            },
        }
