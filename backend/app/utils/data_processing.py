"""
Data Processing Utilities for SIM Analytics Platform
Handles SIM and Cell number normalization according to business rules
"""

import re
from enum import Enum
from typing import Optional, Tuple


class ProviderType(Enum):
    MTN = "MTN"
    VODACOM = "Vodacom"


def normalize_sim_number(raw_sim: str, provider: ProviderType) -> Tuple[str, str]:
    """
    Normalize SIM number according to provider-specific rules

    Args:
        raw_sim: Original SIM number from file
        provider: Provider type (MTN or Vodacom)

    Returns:
        Tuple of (normalized_sim, original_sim)
    """
    if not raw_sim:
        return "", raw_sim or ""

    # Store original for reference
    original = str(raw_sim).strip()

    # Remove any quotes and whitespace
    normalized = re.sub(r'["\'\s]', "", original)

    # Provider-specific processing
    if provider == ProviderType.MTN:
        # Remove "8927" prefix for MTN
        if normalized.startswith("8927"):
            normalized = normalized[4:]

    # Remove any non-numeric characters except during processing
    normalized = re.sub(r"[^\d]", "", normalized)

    # Pad to 20 digits with leading zeros
    normalized = normalized.zfill(20)

    return normalized, original


def normalize_cell_number(raw_cell: str, provider: ProviderType) -> Tuple[str, str]:
    """
    Normalize Cell number according to provider-specific rules

    Args:
        raw_cell: Original cell number from file
        provider: Provider type (MTN or Vodacom)

    Returns:
        Tuple of (normalized_cell, original_cell)
    """
    if not raw_cell:
        return "", raw_cell or ""

    # Store original for reference
    original = str(raw_cell).strip()

    # Remove any quotes and whitespace
    normalized = re.sub(r'["\'\s]', "", original)

    # Remove leading zeros and "27" prefix for both providers
    normalized = re.sub(r"^0+", "", normalized)  # Remove leading zeros
    if normalized.startswith("27"):
        normalized = normalized[2:]

    # Remove any non-numeric characters
    normalized = re.sub(r"[^\d]", "", normalized)

    # Pad to 20 digits with leading zeros
    normalized = normalized.zfill(20)

    return normalized, original


def validate_sim_format(sim_number: str) -> bool:
    """
    Validate that SIM number is in correct format

    Args:
        sim_number: Normalized SIM number

    Returns:
        True if valid format, False otherwise
    """
    if not sim_number:
        return False

    # Should be exactly 20 digits
    if len(sim_number) != 20:
        return False

    # Should contain only digits
    if not sim_number.isdigit():
        return False

    return True


def validate_cell_format(cell_number: str) -> bool:
    """
    Validate that Cell number is in correct format

    Args:
        cell_number: Normalized cell number

    Returns:
        True if valid format, False otherwise
    """
    if not cell_number:
        return False

    # Should be exactly 20 digits
    if len(cell_number) != 20:
        return False

    # Should contain only digits
    if not cell_number.isdigit():
        return False

    return True


def detect_column_mapping(headers: list) -> dict:
    """
    Auto-detect column mapping from file headers

    Args:
        headers: List of column headers from Excel/CSV

    Returns:
        Dictionary mapping standard fields to column indices
    """
    mapping = {}

    # Convert headers to lowercase for matching
    lower_headers = [str(h).lower().strip() for h in headers]

    # SIM Number variations
    sim_patterns = [
        "sim number",
        "sim no",
        "sim_number",
        "sim_no",
        "simnumber",
        "iccid",
        "sim",
        "sim card",
        "sim_card",
    ]

    # Cell Number variations
    cell_patterns = [
        "cell number",
        "cell no",
        "cell_number",
        "cell_no",
        "cellnumber",
        "msisdn",
        "phone",
        "mobile",
        "number",
        "tel",
        "telephone",
    ]

    # Status variations (for TechTool data)
    status_patterns = ["status", "state", "condition", "sim status", "sim_status"]

    # Customer variations (for TechTool data)
    customer_patterns = [
        "customer",
        "client",
        "account",
        "customer name",
        "customer_name",
    ]

    # Date patterns
    date_added_patterns = [
        "date added",
        "date_added",
        "created",
        "created_date",
        "start_date",
        "activation_date",
        "dateadded",
    ]

    date_removed_patterns = [
        "date removed",
        "date_removed",
        "removed",
        "removed_date",
        "end_date",
        "deactivation_date",
        "dateremoved",
    ]

    # Find matches
    for i, header in enumerate(lower_headers):
        # SIM Number
        if any(pattern in header for pattern in sim_patterns):
            mapping["sim_number"] = i

        # Cell Number
        elif any(pattern in header for pattern in cell_patterns):
            mapping["cell_number"] = i

        # Status
        elif any(pattern in header for pattern in status_patterns):
            mapping["status"] = i

        # Customer
        elif any(pattern in header for pattern in customer_patterns):
            mapping["customer"] = i

        # Date Added
        elif any(pattern in header for pattern in date_added_patterns):
            mapping["date_added"] = i

        # Date Removed
        elif any(pattern in header for pattern in date_removed_patterns):
            mapping["date_removed"] = i

    return mapping


def validate_required_columns(mapping: dict, file_type: str) -> list:
    """
    Validate that required columns are present

    Args:
        mapping: Column mapping dictionary
        file_type: 'provider' or 'techtool'

    Returns:
        List of missing required columns
    """
    missing = []

    if file_type == "provider":
        required = ["sim_number", "cell_number"]
    elif file_type == "techtool":
        required = ["sim_number", "cell_number", "status"]
    else:
        return ["Invalid file type"]

    for field in required:
        if field not in mapping:
            missing.append(field)

    return missing


def calculate_potential_savings(sim_count: int, monthly_rate: float = 15.0) -> float:
    """
    Calculate potential monthly savings for cancelled SIMs

    Args:
        sim_count: Number of cancelled SIMs still being billed
        monthly_rate: Monthly rate per SIM (default R15)

    Returns:
        Total potential monthly savings
    """
    return sim_count * monthly_rate


def format_currency(amount: float, currency: str = "R") -> str:
    """
    Format currency amount for display

    Args:
        amount: Numeric amount
        currency: Currency symbol (default "R" for ZAR)

    Returns:
        Formatted currency string
    """
    return f"{currency}{amount:,.2f}"
