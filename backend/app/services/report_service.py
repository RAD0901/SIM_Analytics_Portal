"""
Report generation service
"""

import io
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import openpyxl
import pandas as pd
from app.core.config import get_settings
from app.core.exceptions import DatabaseError, ValidationError
from app.models import AnalysisResult, ReportHistory, User
from app.services.analysis_service import AnalysisService
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.worksheet import Worksheet
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)
settings = get_settings()


class ReportService:
    """Handle report generation operations"""

    def __init__(self, db: Session):
        self.db = db
        self.analysis_service = AnalysisService(db)

    async def generate_report(self, report_id: int, report_request: Dict[str, Any]):
        """Generate a report"""

        try:
            # Get report record
            report = (
                self.db.query(ReportHistory)
                .filter(ReportHistory.id == report_id)
                .first()
            )
            if not report:
                raise DatabaseError(f"Report {report_id} not found")

            # Update status to processing
            report.status = "processing"
            report.started_at = datetime.utcnow()
            self.db.commit()

            logger.info(f"Starting report generation {report_id}")

            # Get analysis data
            analysis_data = await self.analysis_service.get_analysis_details(
                report.analysis_id
            )

            # Generate report based on type
            if report.format == "excel":
                file_path = await self._generate_excel_report(
                    report, analysis_data, report_request
                )
            else:
                raise ValidationError(f"Unsupported report format: {report.format}")

            # Update report with file info
            filename = os.path.basename(file_path)
            report.filename = filename
            report.file_path = file_path
            report.file_size = os.path.getsize(file_path)
            report.status = "completed"
            report.completed_at = datetime.utcnow()

            self.db.commit()

            logger.info(f"Report generation completed: {report_id}")

        except Exception as e:
            logger.error(f"Report generation failed for {report_id}: {str(e)}")

            # Update report with error status
            report = (
                self.db.query(ReportHistory)
                .filter(ReportHistory.id == report_id)
                .first()
            )
            if report:
                report.status = "failed"
                report.error_message = str(e)
                report.completed_at = datetime.utcnow()
                self.db.commit()

            raise e

    async def _generate_excel_report(
        self,
        report: ReportHistory,
        analysis_data: Dict[str, Any],
        report_request: Dict[str, Any],
    ) -> str:
        """Generate Excel report"""

        # Create reports directory
        reports_dir = os.path.join(settings.UPLOAD_DIR, "reports")
        os.makedirs(reports_dir, exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{report.id}_{timestamp}.xlsx"
        file_path = os.path.join(reports_dir, filename)

        # Create workbook
        wb = openpyxl.Workbook()

        # Generate different sheets based on report type
        if report.report_type == "summary":
            await self._create_summary_sheet(wb, analysis_data)
        elif report.report_type == "detailed":
            await self._create_detailed_sheets(wb, analysis_data)
        elif report.report_type == "discrepancies":
            await self._create_discrepancies_sheet(wb, analysis_data)
        elif report.report_type == "comparison":
            await self._create_comparison_sheet(wb, analysis_data)

        # Add charts if requested
        if report_request.get("include_charts", True):
            await self._add_charts(wb, analysis_data, report.report_type)

        # Save workbook
        wb.save(file_path)

        return file_path

    async def _create_summary_sheet(
        self, wb: openpyxl.Workbook, analysis_data: Dict[str, Any]
    ):
        """Create summary sheet"""

        ws = wb.active
        ws.title = "Executive Summary"

        # Title
        ws["A1"] = "SIM Analytics Summary Report"
        ws["A1"].font = Font(size=16, bold=True)
        ws["A1"].alignment = Alignment(horizontal="center")
        ws.merge_cells("A1:F1")

        # Analysis info
        analysis_info = analysis_data["analysis_info"]
        row = 3

        info_data = [
            ("Analysis Name:", analysis_info["name"]),
            ("Analysis ID:", analysis_info["id"]),
            ("Status:", analysis_info["status"]),
            (
                "Created:",
                analysis_info["created_at"].strftime("%Y-%m-%d %H:%M")
                if analysis_info["created_at"]
                else "N/A",
            ),
            (
                "Completed:",
                analysis_info["completed_at"].strftime("%Y-%m-%d %H:%M")
                if analysis_info["completed_at"]
                else "N/A",
            ),
        ]

        for label, value in info_data:
            ws[f"A{row}"] = label
            ws[f"A{row}"].font = Font(bold=True)
            ws[f"B{row}"] = value
            row += 1

        # Summary statistics
        row += 2
        ws[f"A{row}"] = "Summary Statistics"
        ws[f"A{row}"].font = Font(size=14, bold=True)
        row += 1

        results = analysis_data.get("results", {})
        summary_stats = results.get("summary_stats", {})

        stats_data = [
            ("Total Provider Records:", summary_stats.get("total_provider_records", 0)),
            ("Total TechTool Records:", summary_stats.get("total_techtool_records", 0)),
            ("Total Unique SIMs:", summary_stats.get("total_unique_sims", 0)),
            ("Matched SIMs:", summary_stats.get("matched_sims", 0)),
            ("Match Rate:", f"{summary_stats.get('match_rate_percent', 0)}%"),
            ("Total Discrepancies:", summary_stats.get("total_discrepancies", 0)),
            (
                "Discrepancy Rate:",
                f"{summary_stats.get('discrepancy_rate_percent', 0)}%",
            ),
        ]

        for label, value in stats_data:
            ws[f"A{row}"] = label
            ws[f"A{row}"].font = Font(bold=True)
            ws[f"B{row}"] = value

            # Color code based on values
            if "Rate" in label and isinstance(value, str):
                rate_val = float(value.replace("%", ""))
                if "Match" in label:
                    # Green for high match rates
                    if rate_val >= 90:
                        ws[f"B{row}"].fill = PatternFill(
                            start_color="90EE90", end_color="90EE90", fill_type="solid"
                        )
                    elif rate_val >= 75:
                        ws[f"B{row}"].fill = PatternFill(
                            start_color="FFFF99", end_color="FFFF99", fill_type="solid"
                        )
                    else:
                        ws[f"B{row}"].fill = PatternFill(
                            start_color="FFB6C1", end_color="FFB6C1", fill_type="solid"
                        )
                else:  # Discrepancy rate
                    # Red for high discrepancy rates
                    if rate_val >= 25:
                        ws[f"B{row}"].fill = PatternFill(
                            start_color="FFB6C1", end_color="FFB6C1", fill_type="solid"
                        )
                    elif rate_val >= 10:
                        ws[f"B{row}"].fill = PatternFill(
                            start_color="FFFF99", end_color="FFFF99", fill_type="solid"
                        )
                    else:
                        ws[f"B{row}"].fill = PatternFill(
                            start_color="90EE90", end_color="90EE90", fill_type="solid"
                        )

            row += 1

        # Discrepancy breakdown
        row += 2
        ws[f"A{row}"] = "Discrepancy Breakdown"
        ws[f"A{row}"].font = Font(size=14, bold=True)
        row += 1

        severity_dist = summary_stats.get("severity_distribution", {})
        type_dist = summary_stats.get("discrepancy_type_distribution", {})

        # Severity breakdown
        ws[f"A{row}"] = "By Severity:"
        ws[f"A{row}"].font = Font(bold=True)
        row += 1

        for severity, count in severity_dist.items():
            ws[f"B{row}"] = f"{severity.title()}:"
            ws[f"C{row}"] = count
            row += 1

        # Type breakdown
        row += 1
        ws[f"A{row}"] = "By Type:"
        ws[f"A{row}"].font = Font(bold=True)
        row += 1

        for disc_type, count in type_dist.items():
            ws[f"B{row}"] = f"{disc_type.replace('_', ' ').title()}:"
            ws[f"C{row}"] = count
            row += 1

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = max_length + 2
            ws.column_dimensions[column[0].column_letter].width = adjusted_width

    async def _create_detailed_sheets(
        self, wb: openpyxl.Workbook, analysis_data: Dict[str, Any]
    ):
        """Create detailed analysis sheets"""

        # Summary sheet
        await self._create_summary_sheet(wb, analysis_data)

        # Matched SIMs sheet
        results = analysis_data.get("results", {})
        match_results = results.get("match_results", {})

        # Exact matches
        if match_results.get("exact_matches"):
            ws_exact = wb.create_sheet("Exact Matches")
            await self._create_matches_sheet(
                ws_exact, match_results["exact_matches"], "exact"
            )

        # Fuzzy matches
        if match_results.get("fuzzy_matches"):
            ws_fuzzy = wb.create_sheet("Fuzzy Matches")
            await self._create_matches_sheet(
                ws_fuzzy, match_results["fuzzy_matches"], "fuzzy"
            )

        # Unmatched provider
        if match_results.get("unmatched_provider"):
            ws_unmatched_p = wb.create_sheet("Unmatched Provider")
            await self._create_unmatched_sheet(
                ws_unmatched_p, match_results["unmatched_provider"], "provider"
            )

        # Unmatched TechTool
        if match_results.get("unmatched_techtool"):
            ws_unmatched_t = wb.create_sheet("Unmatched TechTool")
            await self._create_unmatched_sheet(
                ws_unmatched_t, match_results["unmatched_techtool"], "techtool"
            )

    async def _create_discrepancies_sheet(
        self, wb: openpyxl.Workbook, analysis_data: Dict[str, Any]
    ):
        """Create discrepancies sheet"""

        ws = wb.active
        ws.title = "Discrepancies Report"

        # Title
        ws["A1"] = "SIM Data Discrepancies"
        ws["A1"].font = Font(size=16, bold=True)
        ws.merge_cells("A1:H1")

        # Headers
        headers = [
            "SIM Number",
            "Discrepancy Type",
            "Severity",
            "Provider Status",
            "TechTool Status",
            "Details",
            "Issue Description",
        ]

        row = 3
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(
                start_color="D3D3D3", end_color="D3D3D3", fill_type="solid"
            )

        # Discrepancy data
        discrepancies = analysis_data.get("discrepancies", [])
        row = 4

        for disc in discrepancies:
            ws.cell(row=row, column=1, value=disc.get("sim_number", ""))
            ws.cell(
                row=row,
                column=2,
                value=disc.get("discrepancy_type", "").replace("_", " ").title(),
            )

            # Color code severity
            severity_cell = ws.cell(
                row=row, column=3, value=disc.get("severity", "").title()
            )
            severity = disc.get("severity", "").lower()
            if severity == "high":
                severity_cell.fill = PatternFill(
                    start_color="FFB6C1", end_color="FFB6C1", fill_type="solid"
                )
            elif severity == "medium":
                severity_cell.fill = PatternFill(
                    start_color="FFFF99", end_color="FFFF99", fill_type="solid"
                )
            else:
                severity_cell.fill = PatternFill(
                    start_color="90EE90", end_color="90EE90", fill_type="solid"
                )

            ws.cell(row=row, column=4, value=disc.get("provider_status", ""))
            ws.cell(row=row, column=5, value=disc.get("techtool_status", ""))

            # Details
            details = disc.get("details", {})
            details_str = (
                details.get("issue", "") if isinstance(details, dict) else str(details)
            )
            ws.cell(row=row, column=6, value=details_str)

            row += 1

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min((max_length + 2), 50)  # Cap at 50
            ws.column_dimensions[column[0].column_letter].width = adjusted_width

    async def _create_comparison_sheet(
        self, wb: openpyxl.Workbook, analysis_data: Dict[str, Any]
    ):
        """Create comparison sheet"""

        # Create summary first
        await self._create_summary_sheet(wb, analysis_data)

        # Add comparison analysis
        ws_comp = wb.create_sheet("Provider Comparison")

        ws_comp["A1"] = "Provider vs TechTool Comparison"
        ws_comp["A1"].font = Font(size=16, bold=True)
        ws_comp.merge_cells("A1:D1")

        # Comparison metrics
        results = analysis_data.get("results", {})
        summary_stats = results.get("summary_stats", {})

        row = 3
        comparison_data = [
            ("Metric", "Provider Data", "TechTool Data", "Variance"),
            (
                "Total Records",
                summary_stats.get("total_provider_records", 0),
                summary_stats.get("total_techtool_records", 0),
                abs(
                    summary_stats.get("total_provider_records", 0)
                    - summary_stats.get("total_techtool_records", 0)
                ),
            ),
            (
                "Coverage Rate",
                f"{(summary_stats.get('matched_sims', 0) / max(summary_stats.get('total_provider_records', 1), 1) * 100):.1f}%",
                f"{(summary_stats.get('matched_sims', 0) / max(summary_stats.get('total_techtool_records', 1), 1) * 100):.1f}%",
                "See Analysis",
            ),
        ]

        for row_data in comparison_data:
            for col, value in enumerate(row_data, 1):
                cell = ws_comp.cell(row=row, column=col, value=value)
                if row == 3:  # Header row
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(
                        start_color="D3D3D3", end_color="D3D3D3", fill_type="solid"
                    )
            row += 1

        # Auto-adjust column widths
        for column in ws_comp.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = max_length + 2
            ws_comp.column_dimensions[column[0].column_letter].width = adjusted_width

    async def _create_matches_sheet(
        self, ws: Worksheet, matches: List[Dict], match_type: str
    ):
        """Create sheet for matched SIMs"""

        ws.title = f"{match_type.title()} Matches"

        # Headers
        headers = ["SIM Number", "Provider Status", "TechTool Status", "Match Type"]
        if match_type == "fuzzy":
            headers.extend(["Matched SIM", "Confidence"])

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(
                start_color="D3D3D3", end_color="D3D3D3", fill_type="solid"
            )

        # Data
        for row, match in enumerate(matches, 2):
            ws.cell(row=row, column=1, value=match.get("sim_number", ""))
            ws.cell(
                row=row,
                column=2,
                value=match.get("provider_record", {}).get("status", ""),
            )
            ws.cell(
                row=row,
                column=3,
                value=match.get("techtool_record", {}).get("status", ""),
            )
            ws.cell(row=row, column=4, value=match.get("match_type", "").title())

            if match_type == "fuzzy":
                ws.cell(row=row, column=5, value=match.get("matched_sim", ""))
                ws.cell(row=row, column=6, value=f"{match.get('confidence', 0):.2f}")

    async def _create_unmatched_sheet(
        self, ws: Worksheet, unmatched: List[Dict], source: str
    ):
        """Create sheet for unmatched SIMs"""

        ws.title = f"Unmatched {source.title()}"

        # Headers based on source
        if source == "provider":
            headers = [
                "SIM Number",
                "Status",
                "Activation Date",
                "Plan Type",
                "Monthly Cost",
            ]
        else:  # techtool
            headers = ["SIM Number", "Device ID", "Status", "Location", "Last Seen"]

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(
                start_color="D3D3D3", end_color="D3D3D3", fill_type="solid"
            )

        # Data
        for row, record in enumerate(unmatched, 2):
            ws.cell(row=row, column=1, value=record.get("sim_number", ""))

            if source == "provider":
                ws.cell(row=row, column=2, value=record.get("status", ""))
                ws.cell(row=row, column=3, value=record.get("activation_date", ""))
                ws.cell(row=row, column=4, value=record.get("plan_type", ""))
                ws.cell(row=row, column=5, value=record.get("monthly_cost", ""))
            else:  # techtool
                ws.cell(row=row, column=2, value=record.get("device_id", ""))
                ws.cell(row=row, column=3, value=record.get("status", ""))
                ws.cell(row=row, column=4, value=record.get("location", ""))
                ws.cell(row=row, column=5, value=record.get("last_seen_date", ""))

    async def _add_charts(
        self, wb: openpyxl.Workbook, analysis_data: Dict[str, Any], report_type: str
    ):
        """Add charts to the workbook"""

        # Create charts sheet
        ws_charts = wb.create_sheet("Charts")

        results = analysis_data.get("results", {})
        summary_stats = results.get("summary_stats", {})

        # Match rate pie chart
        match_chart = PieChart()
        match_chart.title = "SIM Match Distribution"

        # Data for pie chart
        matched = summary_stats.get("matched_sims", 0)
        unmatched_provider = summary_stats.get("unmatched_provider", 0)
        unmatched_techtool = summary_stats.get("unmatched_techtool", 0)

        # Add data to worksheet for chart
        chart_data = [
            ["Category", "Count"],
            ["Matched", matched],
            ["Provider Only", unmatched_provider],
            ["TechTool Only", unmatched_techtool],
        ]

        start_row = 2
        for row, data in enumerate(chart_data, start_row):
            for col, value in enumerate(data, 1):
                ws_charts.cell(row=row, column=col, value=value)

        # Create chart
        data_ref = Reference(
            ws_charts,
            min_col=2,
            min_row=start_row + 1,
            max_row=start_row + len(chart_data) - 1,
        )
        labels_ref = Reference(
            ws_charts,
            min_col=1,
            min_row=start_row + 1,
            max_row=start_row + len(chart_data) - 1,
        )

        match_chart.add_data(data_ref, titles_from_data=False)
        match_chart.set_categories(labels_ref)

        ws_charts.add_chart(match_chart, "D2")

        # Severity distribution bar chart if discrepancies exist
        severity_dist = summary_stats.get("severity_distribution", {})
        if severity_dist:
            severity_chart = BarChart()
            severity_chart.title = "Discrepancy Severity Distribution"
            severity_chart.x_axis.title = "Severity Level"
            severity_chart.y_axis.title = "Count"

            # Add severity data
            severity_start = start_row + len(chart_data) + 3
            severity_data = [["Severity", "Count"]]
            for severity, count in severity_dist.items():
                severity_data.append([severity.title(), count])

            for row, data in enumerate(severity_data, severity_start):
                for col, value in enumerate(data, 1):
                    ws_charts.cell(row=row, column=col, value=value)

            # Create severity chart
            sev_data_ref = Reference(
                ws_charts,
                min_col=2,
                min_row=severity_start + 1,
                max_row=severity_start + len(severity_data) - 1,
            )
            sev_labels_ref = Reference(
                ws_charts,
                min_col=1,
                min_row=severity_start + 1,
                max_row=severity_start + len(severity_data) - 1,
            )

            severity_chart.add_data(sev_data_ref, titles_from_data=False)
            severity_chart.set_categories(sev_labels_ref)

            ws_charts.add_chart(severity_chart, "D15")
