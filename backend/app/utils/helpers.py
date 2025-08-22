"""
Utility functions for data processing and normalization
"""

import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)


def normalize_sim_number(sim_number: str) -> str:
    """Normalize SIM number format"""
    if not sim_number or pd.isna(sim_number):
        return ""

    # Convert to string and remove all non-alphanumeric characters
    sim_clean = re.sub(r"[^0-9A-Za-z]", "", str(sim_number))

    # Convert to uppercase
    sim_clean = sim_clean.upper()

    # Remove common prefixes
    prefixes_to_remove = ["SIM", "ICCID", "ID"]
    for prefix in prefixes_to_remove:
        if sim_clean.startswith(prefix):
            sim_clean = sim_clean[len(prefix) :]

    return sim_clean


def validate_sim_format(sim_number: str) -> bool:
    """Validate SIM number format"""
    if not sim_number:
        return False

    # SIM numbers are typically 19-20 digits long
    # But can vary by provider, so we'll be lenient
    clean_sim = re.sub(r"[^0-9]", "", sim_number)

    # Should be at least 10 digits and at most 25 digits
    return 10 <= len(clean_sim) <= 25


def clean_column_names(columns: List[str]) -> List[str]:
    """Clean and normalize column names"""
    cleaned = []

    for col in columns:
        if not col or pd.isna(col):
            col = "unnamed_column"

        # Convert to string
        col = str(col)

        # Remove extra whitespace
        col = col.strip()

        # Convert to lowercase
        col = col.lower()

        # Replace spaces and special characters with underscores
        col = re.sub(r"[^a-z0-9_]", "_", col)

        # Remove multiple underscores
        col = re.sub(r"_+", "_", col)

        # Remove leading/trailing underscores
        col = col.strip("_")

        # Ensure it's not empty
        if not col:
            col = "unnamed_column"

        cleaned.append(col)

    return cleaned


def parse_date_flexible(date_str: str) -> Optional[datetime]:
    """Parse date from various formats"""
    if not date_str or pd.isna(date_str):
        return None

    date_str = str(date_str).strip()

    # Common date formats to try
    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%Y-%m-%d %H:%M:%S",
        "%d/%m/%Y %H:%M:%S",
        "%m/%d/%Y %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%d-%m-%Y",
        "%d.%m.%Y",
        "%m.%d.%Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    # Try pandas date parser as last resort
    try:
        return pd.to_datetime(date_str, infer_datetime_format=True)
    except:
        logger.warning(f"Could not parse date: {date_str}")
        return None


def standardize_status(status: str, provider: str) -> str:
    """Standardize status values across providers"""
    if not status or pd.isna(status):
        return "unknown"

    status = str(status).lower().strip()

    # Common status mappings
    status_mappings = {
        "cellhire": {
            "active": "active",
            "activated": "active",
            "live": "active",
            "working": "active",
            "online": "active",
            "on": "active",
            "inactive": "inactive",
            "deactivated": "inactive",
            "suspended": "inactive",
            "disabled": "inactive",
            "off": "inactive",
            "offline": "inactive",
            "pending": "pending",
            "provisioning": "pending",
            "setup": "pending",
            "cancelled": "cancelled",
            "canceled": "cancelled",
            "terminated": "cancelled",
            "closed": "cancelled",
        },
        "techtool": {
            "online": "active",
            "connected": "active",
            "active": "active",
            "up": "active",
            "running": "active",
            "offline": "inactive",
            "disconnected": "inactive",
            "inactive": "inactive",
            "down": "inactive",
            "stopped": "inactive",
            "unknown": "unknown",
            "unreachable": "unknown",
            "error": "error",
            "fault": "error",
        },
    }

    provider_mappings = status_mappings.get(provider, {})
    return provider_mappings.get(status, status)


def calculate_similarity(str1: str, str2: str) -> float:
    """Calculate similarity between two strings using Levenshtein distance"""
    if not str1 or not str2:
        return 0.0

    str1 = str1.lower().strip()
    str2 = str2.lower().strip()

    if str1 == str2:
        return 1.0

    # Use Levenshtein distance
    len1, len2 = len(str1), len(str2)
    if len1 == 0:
        return 0.0
    if len2 == 0:
        return 0.0

    # Create matrix
    matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]

    # Initialize first row and column
    for i in range(len1 + 1):
        matrix[i][0] = i
    for j in range(len2 + 1):
        matrix[0][j] = j

    # Fill matrix
    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            if str1[i - 1] == str2[j - 1]:
                cost = 0
            else:
                cost = 1

            matrix[i][j] = min(
                matrix[i - 1][j] + 1,  # deletion
                matrix[i][j - 1] + 1,  # insertion
                matrix[i - 1][j - 1] + cost,  # substitution
            )

    # Calculate similarity (1 - normalized distance)
    max_len = max(len1, len2)
    distance = matrix[len1][len2]
    similarity = 1 - (distance / max_len)

    return max(0.0, similarity)


def validate_phone_number(phone: str) -> bool:
    """Validate phone number format"""
    if not phone:
        return False

    # Remove all non-digits
    digits = re.sub(r"[^0-9]", "", phone)

    # Should be between 10 and 15 digits
    return 10 <= len(digits) <= 15


def validate_email(email: str) -> bool:
    """Validate email format"""
    if not email:
        return False

    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(email_pattern, email))


def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"

    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024
        i += 1

    return f"{size_bytes:.1f} {size_names[i]}"


def generate_analysis_name(
    provider_batches: List[int], techtool_batches: List[int]
) -> str:
    """Generate a meaningful analysis name"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    provider_count = len(provider_batches)
    techtool_count = len(techtool_batches)

    return f"Analysis_{timestamp}_P{provider_count}_T{techtool_count}"


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split a list into chunks of specified size"""
    for i in range(0, len(lst), chunk_size):
        yield lst[i : i + chunk_size]


def safe_division(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safely divide two numbers, returning default if denominator is zero"""
    try:
        if denominator == 0:
            return default
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return default


def extract_numeric_value(value: Any) -> Optional[float]:
    """Extract numeric value from mixed data"""
    if pd.isna(value):
        return None

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, str):
        # Remove currency symbols and common formatting
        cleaned = re.sub(r"[^\d.-]", "", value)
        try:
            return float(cleaned)
        except ValueError:
            return None

    return None


def mask_sensitive_data(data: str, mask_char: str = "*", visible_chars: int = 4) -> str:
    """Mask sensitive data, showing only first/last few characters"""
    if not data or len(data) <= visible_chars * 2:
        return mask_char * len(data) if data else ""

    start = data[:visible_chars]
    end = data[-visible_chars:]
    middle = mask_char * (len(data) - visible_chars * 2)

    return f"{start}{middle}{end}"


def create_column_mapping_suggestions(
    columns: List[str], schema: Dict[str, Any]
) -> Dict[str, str]:
    """Suggest column mappings based on similarity"""
    suggestions = {}
    required_columns = schema.get("required_columns", [])
    optional_columns = schema.get("optional_columns", [])
    all_target_columns = required_columns + optional_columns

    for target_col in all_target_columns:
        best_match = None
        best_score = 0.0

        for source_col in columns:
            score = calculate_similarity(source_col, target_col)

            # Also check for common variations
            variations = [
                target_col.replace("_", " "),
                target_col.replace("_", ""),
                target_col.replace("number", "num"),
                target_col.replace("id", "identifier"),
            ]

            for variation in variations:
                var_score = calculate_similarity(source_col, variation)
                score = max(score, var_score)

            if score > best_score and score > 0.6:  # Minimum threshold
                best_score = score
                best_match = source_col

        if best_match:
            suggestions[best_match] = target_col

    return suggestions
