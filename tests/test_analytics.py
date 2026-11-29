
from scrapewatch.analytics import (
    calculate_summary,
    extract_incidents
)


def test_summary(make_report):

    runs = [
        make_report(40, 0, "normal"),
        make_report(20, 0, "partial"),
        make_report(40, 4, "dirty"),
        make_report(0, 0, "broken")
    ]

    summary = calculate_summary(runs)

    assert summary["total_runs"] == 4
    assert summary["monitored_spiders"] == 1

    assert summary["healthy_runs"] == 1
    assert summary["warning_runs"] == 2
    assert summary["critical_runs"] == 1

    assert summary["total_items"] == 100
    assert summary["healthy_run_rate"] == 25
    assert summary["overall_quality_score"] == 96
    assert summary["total_incidents"] == 3


def test_empty_summary():

    summary = calculate_summary([])

    assert summary["total_runs"] == 0
    assert summary["total_items"] == 0
    assert summary["overall_quality_score"] is None


def test_extract_incidents(make_report):

    runs = [
        make_report(40, 0, "normal"),
        make_report(20, 0, "partial"),
        make_report(40, 4, "dirty"),
        make_report(0, 0, "broken")
    ]

    incidents = extract_incidents(runs)

    assert len(incidents) == 3

    codes = {
        incident["code"]
        for incident in incidents
    }

    assert codes == {
        "ZERO_ITEMS",
        "LOW_DATA_QUALITY",
        "LOW_COMPLETENESS"
    }
