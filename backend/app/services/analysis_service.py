"""
Analysis service for SIM data analysis operations
"""

import json
import logging
from datetime import datetime
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
from app.business_logic import AnalysisEngine, Provider, SimAnalyticsPlatform, SimRecord
from app.core.config import get_settings
from app.core.exceptions import DatabaseError, ValidationError
from app.models import AnalysisResult, ImportBatch, ProviderData, TechToolData, User
from app.services.email import send_analysis_completion_email
from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)
settings = get_settings()


class AnalysisService:
    """Handle SIM data analysis operations"""

    def __init__(self, db: Session):
        self.db = db

    async def run_analysis(self, analysis_id: int, analysis_request: Dict[str, Any]):
        """Run SIM data analysis using business logic"""

        try:
            # Get analysis record
            analysis = (
                self.db.query(AnalysisResult)
                .filter(AnalysisResult.id == analysis_id)
                .first()
            )
            if not analysis:
                raise DatabaseError(f"Analysis {analysis_id} not found")

            # Update status to processing
            analysis.status = "processing"
            analysis.started_at = datetime.utcnow()
            self.db.commit()

            logger.info(f"Starting analysis {analysis_id}")

            # Get data from import batches
            provider_data = self._get_provider_data(analysis.provider_batch_ids)
            techtool_data = self._get_techtool_data(analysis.techtool_batch_ids)

            logger.info(
                f"Loaded {len(provider_data)} provider records and {len(techtool_data)} TechTool records"
            )

            # Convert to SimRecord format for business logic
            provider_records = self._convert_to_sim_records(provider_data, "provider")
            techtool_records = self._convert_to_sim_records(techtool_data, "techtool")

            # Initialize platform with business logic
            platform = SimAnalyticsPlatform()

            # Perform analysis using business logic with SIM + Cell matching
            results = platform.run_comprehensive_analysis(
                provider_records=provider_records, techtool_records=techtool_records
            )

            # Extract summary statistics
            analyses = results.get("analyses", {})
            merge_summary = results.get("merge_summary", {})

            summary_stats = {
                "total_unique_sims": len(
                    set([r.sim_number for r in provider_records + techtool_records])
                ),
                "matched_sims": merge_summary.get("matched_records", 0),
                "unmatched_provider": merge_summary.get("provider_only_records", 0),
                "unmatched_techtool": merge_summary.get("techtool_only_records", 0),
                "cancelled_sims": len(analyses.get("cancelled_sims", [])),
                "cost_analysis": results.get("cost_savings", {}),
            }

            # Update analysis with results
            analysis.total_sims = summary_stats["total_unique_sims"]
            analysis.matched_sims = summary_stats["matched_sims"]
            analysis.unmatched_provider = summary_stats["unmatched_provider"]
            analysis.unmatched_techtool = summary_stats["unmatched_techtool"]
            analysis.discrepancies_count = (
                summary_stats["unmatched_provider"]
                + summary_stats["unmatched_techtool"]
            )
            analysis.status = "completed"
            analysis.completed_at = datetime.utcnow()

            # Store comprehensive results
            analysis.analysis_results = {
                "summary_stats": summary_stats,
                "business_logic_results": results,
            }

            # Convert analysis results to legacy discrepancy format for compatibility
            discrepancies = self._convert_results_to_discrepancies(results)
            analysis.discrepancy_data = discrepancies

            self.db.commit()

            logger.info(
                f"Analysis completed: {analysis_id}, found {len(discrepancies)} discrepancies"
            )

            # Send notification email
            user = self.db.query(User).filter(User.id == analysis.created_by).first()
            if user:
                await send_analysis_completion_email(
                    user.email, analysis_id, analysis.analysis_name
                )

        except Exception as e:
            logger.error(f"Analysis failed for {analysis_id}: {str(e)}")

            # Update analysis with error status
            analysis = (
                self.db.query(AnalysisResult)
                .filter(AnalysisResult.id == analysis_id)
                .first()
            )
            if analysis:
                analysis.status = "failed"
                analysis.error_message = str(e)
                analysis.completed_at = datetime.utcnow()
                self.db.commit()

            raise e

    def _get_provider_data(self, batch_ids: List[int]) -> List[Dict[str, Any]]:
        """Get provider data from specified batches"""

        provider_records = (
            self.db.query(ProviderData)
            .filter(ProviderData.import_batch_id.in_(batch_ids))
            .all()
        )

        data = []
        for record in provider_records:
            data.append(
                {
                    "id": record.id,
                    "sim_number": record.sim_number,
                    "status": record.status,
                    "activation_date": record.activation_date,
                    "data_usage_mb": record.data_usage_mb,
                    "monthly_cost": record.monthly_cost,
                    "plan_type": record.plan_type,
                    "last_activity_date": record.last_activity_date,
                    "batch_id": record.import_batch_id,
                    "source": "provider",
                }
            )

        return data

    def _get_techtool_data(self, batch_ids: List[int]) -> List[Dict[str, Any]]:
        """Get TechTool data from specified batches"""

        techtool_records = (
            self.db.query(TechToolData)
            .filter(TechToolData.import_batch_id.in_(batch_ids))
            .all()
        )

        data = []
        for record in techtool_records:
            data.append(
                {
                    "id": record.id,
                    "sim_number": record.sim_number,
                    "device_id": record.device_id,
                    "device_type": record.device_type,
                    "status": record.status,
                    "location": record.location,
                    "last_seen_date": record.last_seen_date,
                    "signal_strength": record.signal_strength,
                    "network_provider": record.network_provider,
                    "batch_id": record.import_batch_id,
                    "source": "techtool",
                }
            )

        return data

    def _convert_to_sim_records(
        self, data: List[Dict[str, Any]], source: str
    ) -> List[SimRecord]:
        """Convert database records to SimRecord format for business logic"""
        records = []

        for record in data:
            # Determine provider from data or source
            provider = None
            if "provider" in record and record["provider"]:
                provider = (
                    Provider.MTN
                    if record["provider"].upper() == "MTN"
                    else Provider.VODACOM
                )

            sim_record = SimRecord(
                sim_number=record.get("sim_number", ""),
                cell_number=record.get("cell_number"),
                customer=record.get("customer"),
                provider=provider,
                date_added=record.get("date_added"),
                date_removed=record.get("date_removed"),
                status=record.get("status"),
                source=source,
                batch_id=str(record.get("batch_id", "")),
            )
            records.append(sim_record)

        return records

    def _convert_results_to_discrepancies(
        self, results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Convert business logic results to legacy discrepancy format for compatibility"""
        discrepancies = []
        analyses = results.get("analyses", {})

        # Convert provider-only records
        for record in analyses.get("provider_only", []):
            discrepancies.append(
                {
                    "discrepancy_type": "provider_only",
                    "sim_number": record.sim_number,
                    "cell_number": record.cell_number,
                    "provider": record.provider.value if record.provider else None,
                    "customer": record.customer,
                    "status": record.status,
                    "severity": "medium",
                    "details": "SIM found in provider data but not in TechTool",
                }
            )

        # Convert techtool-only records
        for record in analyses.get("techtool_only", []):
            discrepancies.append(
                {
                    "discrepancy_type": "techtool_only",
                    "sim_number": record.sim_number,
                    "cell_number": record.cell_number,
                    "provider": record.provider.value if record.provider else None,
                    "customer": record.customer,
                    "status": record.status,
                    "severity": "medium",
                    "details": "SIM found in TechTool but not in provider data",
                }
            )

        # Convert cancelled SIMs
        for record in analyses.get("cancelled_sims", []):
            discrepancies.append(
                {
                    "discrepancy_type": "cancelled_sims",
                    "sim_number": record.sim_number,
                    "cell_number": record.cell_number,
                    "provider": record.provider.value if record.provider else None,
                    "customer": record.customer,
                    "status": record.status,
                    "severity": "high",
                    "details": "SIM appears to be cancelled based on analysis criteria",
                }
            )

        # Convert active not linked
        for record in analyses.get("active_not_linked", []):
            discrepancies.append(
                {
                    "discrepancy_type": "active_not_linked",
                    "sim_number": record.sim_number,
                    "cell_number": record.cell_number,
                    "provider": record.provider.value if record.provider else None,
                    "customer": record.customer,
                    "status": record.status,
                    "severity": "medium",
                    "details": "SIM is active but not linked to cell number",
                }
            )

        return discrepancies

    async def _match_sims(
        self,
        provider_data: List[Dict[str, Any]],
        techtool_data: List[Dict[str, Any]],
        threshold: float,
    ) -> Dict[str, Any]:
        """Match SIMs between provider and TechTool data"""

        # Create lookup dictionaries
        provider_sims = {record["sim_number"]: record for record in provider_data}
        techtool_sims = {record["sim_number"]: record for record in techtool_data}

        # Find exact matches
        exact_matches = []
        provider_matched = set()
        techtool_matched = set()

        for sim_number in provider_sims:
            if sim_number in techtool_sims:
                exact_matches.append(
                    {
                        "sim_number": sim_number,
                        "provider_record": provider_sims[sim_number],
                        "techtool_record": techtool_sims[sim_number],
                        "match_type": "exact",
                        "confidence": 1.0,
                    }
                )
                provider_matched.add(sim_number)
                techtool_matched.add(sim_number)

        # Find fuzzy matches for unmatched SIMs
        fuzzy_matches = []
        unmatched_provider = {
            k: v for k, v in provider_sims.items() if k not in provider_matched
        }
        unmatched_techtool = {
            k: v for k, v in techtool_sims.items() if k not in techtool_matched
        }

        for provider_sim in unmatched_provider:
            best_match = None
            best_score = 0

            for techtool_sim in unmatched_techtool:
                # Calculate similarity
                similarity = SequenceMatcher(None, provider_sim, techtool_sim).ratio()

                if similarity > best_score and similarity >= threshold:
                    best_score = similarity
                    best_match = techtool_sim

            if best_match and best_score >= threshold:
                fuzzy_matches.append(
                    {
                        "sim_number": provider_sim,
                        "matched_sim": best_match,
                        "provider_record": unmatched_provider[provider_sim],
                        "techtool_record": unmatched_techtool[best_match],
                        "match_type": "fuzzy",
                        "confidence": best_score,
                    }
                )
                # Remove from unmatched to prevent duplicate matches
                del unmatched_techtool[best_match]

        # Remaining unmatched records
        remaining_provider = {
            k: v
            for k, v in unmatched_provider.items()
            if not any(fm["sim_number"] == k for fm in fuzzy_matches)
        }
        remaining_techtool = {
            k: v
            for k, v in unmatched_techtool.items()
            if not any(fm["matched_sim"] == k for fm in fuzzy_matches)
        }

        return {
            "exact_matches": exact_matches,
            "fuzzy_matches": fuzzy_matches,
            "unmatched_provider": list(remaining_provider.values()),
            "unmatched_techtool": list(remaining_techtool.values()),
            "match_summary": {
                "total_provider": len(provider_data),
                "total_techtool": len(techtool_data),
                "exact_matches": len(exact_matches),
                "fuzzy_matches": len(fuzzy_matches),
                "unmatched_provider": len(remaining_provider),
                "unmatched_techtool": len(remaining_techtool),
            },
        }

    async def _analyze_discrepancies(
        self, match_results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Analyze discrepancies in matched SIM data"""

        discrepancies = []

        # Check exact matches for status discrepancies
        for match in match_results["exact_matches"]:
            provider_record = match["provider_record"]
            techtool_record = match["techtool_record"]

            # Status discrepancy
            if provider_record["status"] != techtool_record["status"]:
                discrepancies.append(
                    {
                        "sim_number": match["sim_number"],
                        "discrepancy_type": "status_mismatch",
                        "severity": self._calculate_severity("status_mismatch"),
                        "provider_status": provider_record["status"],
                        "techtool_status": techtool_record["status"],
                        "details": {
                            "provider_record_id": provider_record["id"],
                            "techtool_record_id": techtool_record["id"],
                            "match_type": "exact",
                        },
                    }
                )

            # Date discrepancies (if both have dates)
            if provider_record.get("activation_date") and techtool_record.get(
                "last_seen_date"
            ):
                # Check if TechTool last seen is significantly older than activation
                activation_date = provider_record["activation_date"]
                last_seen_date = techtool_record["last_seen_date"]

                if isinstance(activation_date, str):
                    activation_date = datetime.fromisoformat(
                        activation_date.replace("Z", "+00:00")
                    )
                if isinstance(last_seen_date, str):
                    last_seen_date = datetime.fromisoformat(
                        last_seen_date.replace("Z", "+00:00")
                    )

                if last_seen_date < activation_date:
                    discrepancies.append(
                        {
                            "sim_number": match["sim_number"],
                            "discrepancy_type": "date_inconsistency",
                            "severity": "medium",
                            "provider_status": provider_record["status"],
                            "techtool_status": techtool_record["status"],
                            "details": {
                                "issue": "Last seen date before activation date",
                                "activation_date": activation_date.isoformat(),
                                "last_seen_date": last_seen_date.isoformat(),
                                "provider_record_id": provider_record["id"],
                                "techtool_record_id": techtool_record["id"],
                            },
                        }
                    )

        # Check fuzzy matches - these are potential data quality issues
        for match in match_results["fuzzy_matches"]:
            discrepancies.append(
                {
                    "sim_number": match["sim_number"],
                    "discrepancy_type": "sim_format_variance",
                    "severity": "low",
                    "provider_status": match["provider_record"]["status"],
                    "techtool_status": match["techtool_record"]["status"],
                    "details": {
                        "issue": "SIM number format differs between systems",
                        "provider_sim": match["sim_number"],
                        "techtool_sim": match["matched_sim"],
                        "confidence": match["confidence"],
                        "provider_record_id": match["provider_record"]["id"],
                        "techtool_record_id": match["techtool_record"]["id"],
                    },
                }
            )

        # Unmatched records are also discrepancies
        for record in match_results["unmatched_provider"]:
            discrepancies.append(
                {
                    "sim_number": record["sim_number"],
                    "discrepancy_type": "provider_only",
                    "severity": self._calculate_severity("provider_only"),
                    "provider_status": record["status"],
                    "techtool_status": None,
                    "details": {
                        "issue": "SIM exists in provider data but not in TechTool",
                        "provider_record_id": record["id"],
                    },
                }
            )

        for record in match_results["unmatched_techtool"]:
            discrepancies.append(
                {
                    "sim_number": record["sim_number"],
                    "discrepancy_type": "techtool_only",
                    "severity": self._calculate_severity("techtool_only"),
                    "provider_status": None,
                    "techtool_status": record["status"],
                    "details": {
                        "issue": "SIM exists in TechTool but not in provider data",
                        "techtool_record_id": record["id"],
                    },
                }
            )

        return discrepancies

    def _calculate_severity(self, discrepancy_type: str) -> str:
        """Calculate severity level for different discrepancy types"""

        severity_map = {
            "status_mismatch": "high",
            "date_inconsistency": "medium",
            "sim_format_variance": "low",
            "provider_only": "medium",
            "techtool_only": "medium",
        }

        return severity_map.get(discrepancy_type, "medium")

    def _calculate_summary_stats(
        self,
        provider_data: List[Dict[str, Any]],
        techtool_data: List[Dict[str, Any]],
        match_results: Dict[str, Any],
        discrepancies: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Calculate summary statistics for the analysis"""

        # Get unique SIM numbers across both datasets
        all_sims = set()
        for record in provider_data:
            all_sims.add(record["sim_number"])
        for record in techtool_data:
            all_sims.add(record["sim_number"])

        # Calculate match rates
        total_matches = len(match_results["exact_matches"]) + len(
            match_results["fuzzy_matches"]
        )
        match_rate = (total_matches / len(all_sims)) * 100 if len(all_sims) > 0 else 0

        # Severity distribution
        severity_counts = {"high": 0, "medium": 0, "low": 0}
        for disc in discrepancies:
            severity_counts[disc["severity"]] += 1

        # Discrepancy type distribution
        type_counts = {}
        for disc in discrepancies:
            disc_type = disc["discrepancy_type"]
            type_counts[disc_type] = type_counts.get(disc_type, 0) + 1

        return {
            "total_provider_records": len(provider_data),
            "total_techtool_records": len(techtool_data),
            "total_unique_sims": len(all_sims),
            "matched_sims": total_matches,
            "unmatched_provider": len(match_results["unmatched_provider"]),
            "unmatched_techtool": len(match_results["unmatched_techtool"]),
            "match_rate_percent": round(match_rate, 2),
            "exact_match_rate": round(
                (len(match_results["exact_matches"]) / len(all_sims)) * 100, 2
            )
            if len(all_sims) > 0
            else 0,
            "total_discrepancies": len(discrepancies),
            "discrepancy_rate_percent": round(
                (len(discrepancies) / len(all_sims)) * 100, 2
            )
            if len(all_sims) > 0
            else 0,
            "severity_distribution": severity_counts,
            "discrepancy_type_distribution": type_counts,
        }

    async def get_analysis_details(self, analysis_id: int) -> Dict[str, Any]:
        """Get detailed analysis results"""

        analysis = (
            self.db.query(AnalysisResult)
            .filter(AnalysisResult.id == analysis_id)
            .first()
        )
        if not analysis:
            raise DatabaseError(f"Analysis {analysis_id} not found")

        return {
            "analysis_info": {
                "id": analysis.id,
                "name": analysis.analysis_name,
                "description": analysis.description,
                "status": analysis.status,
                "created_at": analysis.created_at,
                "completed_at": analysis.completed_at,
                "created_by": analysis.created_by,
            },
            "results": analysis.analysis_results or {},
            "discrepancies": analysis.discrepancy_data or [],
            "batch_info": {
                "provider_batches": analysis.provider_batch_ids,
                "techtool_batches": analysis.techtool_batch_ids,
            },
        }
