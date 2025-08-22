"""
Tests for business logic components
"""

from datetime import date, datetime
from decimal import Decimal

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


class TestDataProcessor:
    """Test data processing logic"""

    def setup_method(self):
        """Set up test instance"""
        self.processor = DataProcessor()

    def test_process_mtn_sim_number(self):
        """Test MTN SIM number processing"""
        # Test with 8927 prefix
        result = self.processor.process_mtn_sim_number("89270123456789")
        assert result == "01234567890000000000"

        # Test without prefix
        result = self.processor.process_mtn_sim_number("0123456789")
        assert result == "01234567890000000000"

        # Test with non-digits
        result = self.processor.process_mtn_sim_number("8927-012-345-6789")
        assert result == "01234567890000000000"

    def test_process_vodacom_sim_number(self):
        """Test Vodacom SIM number processing"""
        result = self.processor.process_vodacom_sim_number("89272123456789")
        assert result == "21234567890000000000"

    def test_process_cell_number(self):
        """Test cell number processing"""
        result = self.processor.process_cell_number("27821234567")
        assert result == "27821234567000000000"

        # Test with formatting
        result = self.processor.process_cell_number("278-212-34567")
        assert result == "27821234567000000000"

    def test_process_sim_record(self):
        """Test SIM record processing"""
        data = {
            "sim_number": "89270123456789",
            "customer": "Test Customer",
            "date_added": "2024-01-15",
            "status": "Active",
        }

        record = self.processor.process_sim_record(data, Provider.MTN, "provider")

        assert record.sim_number == "01234567890000000000"
        assert record.customer == "Test Customer"
        assert record.provider == Provider.MTN
        assert record.date_added == date(2024, 1, 15)
        assert record.status == "Active"
        assert record.source == "provider"


class TestMergeEngine:
    """Test merge engine logic"""

    def setup_method(self):
        """Set up test instance"""
        self.processor = DataProcessor()
        self.merge_engine = MergeEngine(self.processor)

    def test_merge_sim_and_cell_only(self):
        """Test SIM and Cell merge (now the only option)"""
        provider_records = [
            SimRecord(
                sim_number="01234567890000000000",
                provider=Provider.MTN,
                source="provider",
            ),
            SimRecord(
                sim_number="09876543210000000000",
                provider=Provider.MTN,
                source="provider",
            ),
        ]

        techtool_records = [
            SimRecord(
                sim_number="01234567890000000000",
                cell_number="27821234567000000000",
                source="techtool",
            ),
            SimRecord(
                sim_number="11111111110000000000",
                cell_number="27827654321000000000",
                source="techtool",
            ),
        ]

        result = self.merge_engine.merge_records(provider_records, techtool_records)

        # With SIM+Cell matching, no matches since provider records don't have cell numbers
        assert len(result["matched"]) == 0
        assert len(result["provider_only"]) == 2
        assert len(result["techtool_only"]) == 2

    def test_merge_sim_and_cell(self):
        """Test SIM and Cell merge"""
        provider_records = [
            SimRecord(
                sim_number="01234567890000000000",
                cell_number="27821234567000000000",
                provider=Provider.MTN,
                source="provider",
            ),
        ]

        techtool_records = [
            SimRecord(
                sim_number="01234567890000000000",
                cell_number="27821234567000000000",
                source="techtool",
            ),
            SimRecord(
                sim_number="01234567890000000000",
                cell_number="27829999999000000000",
                source="techtool",
            ),
        ]

        result = self.merge_engine.merge_records(provider_records, techtool_records)

        assert len(result["matched"]) == 1
        assert len(result["provider_only"]) == 0
        assert len(result["techtool_only"]) == 1


class TestAnalysisEngine:
    """Test analysis engine logic"""

    def setup_method(self):
        """Set up test instance"""
        self.processor = DataProcessor()
        self.analysis_engine = AnalysisEngine(self.processor)

    def test_cancellation_analysis(self):
        """Test cancellation analysis"""
        records = [
            SimRecord(
                sim_number="01234567890000000000",
                provider=Provider.MTN,
                date_added=date(2024, 1, 15),
                date_removed=date(2024, 3, 15),
                source="provider",
            ),
            SimRecord(
                sim_number="09876543210000000000",
                provider=Provider.MTN,
                date_added=date(2024, 2, 1),
                source="provider",
            ),
        ]

        results = self.analysis_engine.run_cancellation_analysis(records)

        assert len(results) == 1
        assert results[0].type == AnalysisType.CANCELLED_SIMS
        assert results[0].sim_number == "01234567890000000000"
        assert results[0].potential_savings == Decimal("50.00")  # Default SIM cost

    def test_cancellation_analysis_with_cell(self):
        """Test cancellation analysis with cell number"""
        records = [
            SimRecord(
                sim_number="01234567890000000000",
                cell_number="27821234567000000000",
                provider=Provider.MTN,
                date_removed=date(2024, 3, 15),
                source="provider",
            ),
        ]

        results = self.analysis_engine.run_cancellation_analysis(records)

        assert len(results) == 1
        # Should include both SIM and Cell costs
        assert results[0].potential_savings == Decimal("125.00")  # 50 + 75

    def test_active_not_linked_analysis(self):
        """Test active not linked analysis"""
        provider_records = [
            SimRecord(
                sim_number="01234567890000000000",
                provider=Provider.MTN,
                status="Active",
                source="provider",
            ),
            SimRecord(
                sim_number="09876543210000000000",
                provider=Provider.MTN,
                status="Active",
                source="provider",
            ),
        ]

        techtool_records = [
            SimRecord(sim_number="01234567890000000000", source="techtool"),
        ]

        results = self.analysis_engine.run_active_not_linked_analysis(
            provider_records, techtool_records
        )

        assert len(results) == 1
        assert results[0].type == AnalysisType.ACTIVE_NOT_LINKED
        assert results[0].sim_number == "09876543210000000000"

    def test_calculate_cost_savings(self):
        """Test cost savings calculation"""
        analysis_results = [
            AnalysisResult(
                type=AnalysisType.CANCELLED_SIMS,
                sim_number="01234567890000000000",
                potential_savings=Decimal("50.00"),
                batch_id="test",
            ),
            AnalysisResult(
                type=AnalysisType.CANCELLED_SIMS,
                sim_number="09876543210000000000",
                potential_savings=Decimal("125.00"),
                batch_id="test",
            ),
        ]

        savings = self.analysis_engine.calculate_cost_savings(analysis_results)

        assert savings["total_monthly_savings"] == Decimal("175.00")
        assert savings["total_annual_savings"] == Decimal("2100.00")
        assert savings["cancelled_sim_count"] == 2
        assert savings["average_savings_per_sim"] == Decimal("87.50")


class TestSimAnalyticsPlatform:
    """Test the main platform integration"""

    def setup_method(self):
        """Set up test instance"""
        self.platform = SimAnalyticsPlatform()

    def test_process_mtn_upload(self):
        """Test processing MTN upload"""
        data = [
            {
                "sim_number": "89270123456789",
                "customer": "Customer A",
                "date_added": "2024-01-15",
                "status": "Active",
            },
            {
                "sim_number": "89270987654321",
                "customer": "Customer B",
                "date_added": "2024-02-20",
                "status": "Cancelled",
                "date_removed": "2024-03-15",
            },
        ]

        records = self.platform.process_upload(data, "provider", Provider.MTN)

        assert len(records) == 2
        assert records[0].sim_number == "01234567890000000000"
        assert records[1].sim_number == "09876543210000000000"
        assert all(r.provider == Provider.MTN for r in records)

    def test_process_techtool_upload(self):
        """Test processing TechTool upload"""
        data = [
            {
                "sim_number": "89270123456789",
                "cell_number": "27821234567",
                "customer": "Customer A",
                "date_added": "2024-01-15",
            }
        ]

        records = self.platform.process_upload(data, "techtool")

        assert len(records) == 1
        assert records[0].sim_number == "01234567890000000000"
        assert records[0].cell_number == "27821234567000000000"
        assert records[0].source == "techtool"

    def test_comprehensive_analysis(self):
        """Test comprehensive analysis workflow"""
        provider_data = [
            {
                "sim_number": "89270123456789",
                "customer": "Customer A",
                "date_added": "2024-01-15",
                "status": "Active",
            },
            {
                "sim_number": "89270987654321",
                "customer": "Customer B",
                "date_added": "2024-02-20",
                "status": "Cancelled",
                "date_removed": "2024-03-15",
            },
        ]

        techtool_data = [
            {
                "sim_number": "89270123456789",
                "cell_number": "27821234567",
                "customer": "Customer A",
                "date_added": "2024-01-15",
            }
        ]

        provider_records = self.platform.process_upload(
            provider_data, "provider", Provider.MTN
        )
        techtool_records = self.platform.process_upload(techtool_data, "techtool")

        results = self.platform.run_comprehensive_analysis(
            provider_records, techtool_records
        )

        # Check structure
        assert "analyses" in results
        assert "cost_savings" in results
        assert "merge_summary" in results

        # Check analyses
        analyses = results["analyses"]
        assert "cancelled_sims" in analyses
        assert "active_not_linked" in analyses
        assert "provider_only" in analyses
        assert "techtool_only" in analyses

        # Check merge summary
        merge_summary = results["merge_summary"]
        assert merge_summary["total_provider_records"] == 2
        assert merge_summary["total_techtool_records"] == 1
        assert merge_summary["matched_records"] == 1
        assert merge_summary["provider_only_records"] == 1
        assert merge_summary["techtool_only_records"] == 0
