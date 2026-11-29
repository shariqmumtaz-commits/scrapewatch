"""Shared data-quality report contract used by the crawler and test fixtures."""

from typing import TypedDict

ISSUE_CODES = (
    "missing_title",
    "missing_price",
    "invalid_price",
    "missing_availability",
    "missing_url",
    "invalid_url",
    "duplicate_url",
)


class DataQualityReport(TypedDict):
    enabled: bool
    items_checked: int
    valid_items: int
    invalid_items: int
    quality_score: float | None
    issues: dict[str, int]


def build_data_quality(
    *,
    enabled: bool,
    checked: int,
    valid: int,
    invalid: int,
    issues: dict[str, int] | None = None,
) -> DataQualityReport:
    """Keep persisted field names stable and preserve unavailable scores."""
    return {
        "enabled": enabled,
        "items_checked": checked,
        "valid_items": valid,
        "invalid_items": invalid,
        "quality_score": round(valid / checked * 100, 2) if checked else None,
        "issues": {code: (issues or {}).get(code, 0) for code in ISSUE_CODES},
    }
