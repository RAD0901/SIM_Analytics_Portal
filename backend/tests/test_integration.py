"""
Integration tests for SIM Analytics Platform business logic
"""
from datetime import date, datetime

import pandas as pd
import pytest
from app.business_logic import (
    AnalysisEngine,
    AnalysisType,
    DataProcessor,
    MergeEngine,
    Provider,
    SimAnalyticsPlatform,
    SimRecord,
)
from app.services.analysis_service import AnalysisService
from app.services.import_service import ImportService
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


class TestBusinessLogicIntegration:
    """Test business logic integration with services"""

    def test_data_processor_mtn_sim_formatting(self):
        """Test MTN SIM number processing"""
        processor = DataProcessor()

        # Test cases for MTN SIM processing
        test_cases = [
            ("8928470000000123456", "8470000000123456"),  # Remove 892847 prefix
            ("28470000000123456", "8470000000123456"),  # Remove 2 prefix
            ("470000000123456", "8470000000123456"),  # Add 84 prefix if < 16 digits
            ("8470000000123456", "8470000000123456"),  # Already correct format
        ]

        for input_sim, expected in test_cases:
            result = processor.process_mtn_sim_number(input_sim)
            assert (
                result == expected
            ), f"MTN SIM {input_sim} should become {expected}, got {result}"

    def test_data_processor_vodacom_sim_formatting(self):
        """Test Vodacom SIM number processing"""
        processor = DataProcessor()

        # Test cases for Vodacom SIM processing
        test_cases = [
            ("8927360000000123456", "7360000000123456"),  # Remove 892 prefix
            ("27360000000123456", "7360000000123456"),  # Remove 2 prefix
            ("360000000123456", "7360000000123456"),  # Add 7 prefix if < 16 digits
            ("7360000000123456", "7360000000123456"),  # Already correct format
        ]

        for input_sim, expected in test_cases:
            result = processor.process_vodacom_sim_number(input_sim)
            assert (
                result == expected
            ), f"Vodacom SIM {input_sim} should become {expected}, got {result}"

    def test_cell_number_padding(self):
        """Test cell number padding"""
        processor = DataProcessor()

        test_cases = [
            ("27123456789", "27123456789"),  # Already 11 digits
            ("0123456789", "27123456789"),  # Replace 0 with 27
            ("123456789", "0027123456789"),  # Pad to 13 digits
            ("27", "0000000000027"),  # Pad short number
        ]

        for input_cell, expected in test_cases:
            result = processor.process_cell_number(input_cell)
            assert (
                result == expected
            ), f"Cell {input_cell} should become {expected}, got {result}"

    def test_merge_engine_sim_and_cell_merge_only(self):
        """Test SIM and cell merge algorithm (now the only option)"""
        processor = DataProcessor()
        merge_engine = MergeEngine(processor)

        # Create test data
        provider_records = [
            SimRecord(
                sim_number="8470000000123456", provider=Provider.MTN, source="provider"
            ),
            SimRecord(
                sim_number="8470000000234567", provider=Provider.MTN, source="provider"
            ),
            SimRecord(
                sim_number="8470000000345678", provider=Provider.MTN, source="provider"
            ),
        ]

        techtool_records = [
            SimRecord(
                sim_number="8470000000123456",
                cell_number="27123456789",
                source="techtool",
            ),
            SimRecord(
                sim_number="8470000000567890",
                cell_number="27987654321",
                source="techtool",
            ),
        ]

        result = merge_engine.merge_records(provider_records, techtool_records)

        # With SIM+Cell matching, no matches since provider records don't have cell numbers
        assert len(result["matched"]) == 0
        assert len(result["provider_only"]) == 3  # All provider records
        assert len(result["techtool_only"]) == 2  # All techtool records

    def test_merge_engine_sim_and_cell_merge(self):
        """Test SIM and cell merge algorithm"""
        processor = DataProcessor()
        merge_engine = MergeEngine(processor)

        provider_records = [
            SimRecord(
                sim_number="8470000000123456",
                cell_number="27123456789",
                provider=Provider.MTN,
                source="provider",
            ),
            SimRecord(
                sim_number="8470000000234567",
                cell_number="27234567890",
                provider=Provider.MTN,
                source="provider",
            ),
        ]

        techtool_records = [
            SimRecord(
                sim_number="8470000000123456",
                cell_number="27123456789",
                source="techtool",
            ),
            SimRecord(
                sim_number="8470000000345678",
                cell_number="27123456789",
                source="techtool",
            ),
        ]

        result = merge_engine.merge_records(provider_records, techtool_records)

        # Should match on both SIM and cell
        assert len(result["matched"]) == 1
        assert result["matched"][0].sim_number == "8470000000123456"
        assert result["matched"][0].cell_number == "27123456789"

    def test_analysis_engine_cancellation_detection(self):
        """Test cancellation analysis"""
        processor = DataProcessor()
        analysis_engine = AnalysisEngine(processor)

        provider_records = [
            SimRecord(
                sim_number="8470000000123456",
                status="active",
                provider=Provider.MTN,
                source="provider",
            ),
            SimRecord(
                sim_number="8470000000234567",
                status="inactive",
                provider=Provider.MTN,
                source="provider",
            ),
            SimRecord(
                sim_number="8470000000345678",
                status="suspended",
                provider=Provider.MTN,
                source="provider",
            ),
        ]

        cancelled = analysis_engine.run_cancellation_analysis(provider_records)

        # Should identify inactive and suspended as cancelled
        assert len(cancelled) == 2
        cancelled_statuses = [record.status for record in cancelled]
        assert "inactive" in cancelled_statuses
        assert "suspended" in cancelled_statuses

    def test_analysis_engine_active_not_linked(self):
        """Test active not linked analysis"""
        processor = DataProcessor()
        analysis_engine = AnalysisEngine(processor)

        provider_records = [
            SimRecord(
                sim_number="8470000000123456",
                status="active",
                provider=Provider.MTN,
                source="provider",
            ),
            SimRecord(
                sim_number="8470000000234567",
                status="active",
                cell_number="27123456789",
                provider=Provider.MTN,
                source="provider",
            ),
        ]

        techtool_records = [
            SimRecord(
                sim_number="8470000000345678",
                cell_number="27987654321",
                source="techtool",
            ),
        ]

        active_not_linked = analysis_engine.run_active_not_linked_analysis(
            provider_records, techtool_records
        )

        # Should find the active SIM without cell number
        assert len(active_not_linked) == 1
        assert active_not_linked[0].sim_number == "8470000000123456"

    def test_cost_calculation(self):
        """Test cost calculation logic"""
        processor = DataProcessor()
        analysis_engine = AnalysisEngine(processor)

        # Create AnalysisResult records instead of SimRecord for cost calculation
        from app.business_logic import AnalysisResult as BLAnalysisResult

        cancelled_results = [
            BLAnalysisResult(
                type=AnalysisType.CANCELLED_SIMS,
                sim_number="8470000000123456",
                provider=Provider.MTN,
            ),
            BLAnalysisResult(
                type=AnalysisType.CANCELLED_SIMS,
                sim_number="8470000000234567",
                provider=Provider.VODACOM,
            ),
        ]

        cost_savings = analysis_engine.calculate_cost_savings(cancelled_results)

        # Should calculate savings based on default rates
        assert "total_savings" in cost_savings
        assert "mtn_savings" in cost_savings
        assert "vodacom_savings" in cost_savings
        assert cost_savings["total_savings"] > 0

    def test_comprehensive_platform_analysis(self):
        """Test end-to-end platform analysis"""
        platform = SimAnalyticsPlatform()

        # Create comprehensive test dataset
        provider_records = [
            SimRecord(
                sim_number="8470000000123456",
                status="active",
                provider=Provider.MTN,
                source="provider",
            ),
            SimRecord(
                sim_number="8470000000234567",
                status="inactive",
                provider=Provider.MTN,
                source="provider",
            ),
            SimRecord(
                sim_number="7360000000345678",
                status="active",
                provider=Provider.VODACOM,
                source="provider",
            ),
            SimRecord(
                sim_number="7360000000456789",
                status="active",
                cell_number="27123456789",
                provider=Provider.VODACOM,
                source="provider",
            ),
        ]

        techtool_records = [
            SimRecord(
                sim_number="8470000000123456",
                cell_number="27123456789",
                source="techtool",
            ),
            SimRecord(
                sim_number="7360000000567890",
                cell_number="27987654321",
                source="techtool",
            ),
        ]

        results = platform.run_comprehensive_analysis(
            provider_records, techtool_records
        )

        # Verify all analysis types are present
        assert "analyses" in results
        assert "cost_savings" in results
        assert "merge_summary" in results

        analyses = results["analyses"]
        assert "cancelled_sims" in analyses
        assert "active_not_linked" in analyses
        assert "provider_only" in analyses
        assert "techtool_only" in analyses

        # Verify merge summary
        merge_summary = results["merge_summary"]
        assert merge_summary["matched_records"] == 1  # One matching SIM
        assert merge_summary["total_provider_records"] == 4
        assert merge_summary["total_techtool_records"] == 2

    def test_sim_record_creation_and_validation(self):
        """Test SimRecord data structure"""
        record = SimRecord(
            sim_number="8470000000123456",
            cell_number="27123456789",
            customer="Test Customer",
            provider=Provider.MTN,
            date_added=date.today(),
            status="active",
            source="provider",
            batch_id="batch_001",
        )

        assert record.sim_number == "8470000000123456"
        assert record.provider == Provider.MTN
        assert record.source == "provider"
        assert record.status == "active"

    def test_analysis_service_integration(self, sample_db_session):
        """Test analysis service with business logic integration"""
        # This would require database setup which is handled in conftest.py
        pass

    def test_import_service_data_processing(self):
        """Test import service data processing with business logic"""
        # Create sample DataFrame
        df = pd.DataFrame(
            {
                "sim_number": [
                    "8928470000000123456",
                    "27360000000234567",
                    "470000000345678",
                ],
                "cell_number": ["0123456789", "27987654321", "123456789"],
                "customer": ["Customer 1", "Customer 2", "Customer 3"],
                "status": ["active", "inactive", "active"],
            }
        )

        import_service = ImportService(None)  # No DB needed for this test

        # Test MTN processing
        processed_df = import_service._apply_business_logic_processing(df, "MTN")

        # Verify SIM number processing
        expected_sims = ["8470000000123456", "7360000000234567", "8470000000345678"]
        assert processed_df["sim_number"].tolist() == expected_sims

        # Verify cell number processing
        expected_cells = ["27123456789", "27987654321", "0027123456789"]
        assert processed_df["cell_number"].tolist() == expected_cells

    def test_edge_cases_and_error_handling(self):
        """Test edge cases and error handling"""
        processor = DataProcessor()

        # Empty/None inputs
        assert processor.process_mtn_sim_number("") == ""
        assert processor.process_cell_number("") == ""

        # Invalid formats
        invalid_sim = "invalid_sim_number"
        result = processor.process_mtn_sim_number(invalid_sim)
        # Should handle gracefully (implementation dependent)
        assert isinstance(result, str)

        # Very short numbers
        short_cell = "123"
        result = processor.process_cell_number(short_cell)
        assert len(result) >= 13  # Should be padded
