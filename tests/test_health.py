
import pytest

from scrapewatch.health import evaluate_health


@pytest.mark.parametrize(
    "scenario,items,invalid,expected_status",
    [
        ("normal", 40, 0, "HEALTHY"),
        ("partial", 20, 0, "WARNING"),
        ("dirty", 40, 4, "WARNING"),
        ("broken", 0, 0, "CRITICAL")
    ]
)
def test_scenario_health(
    make_report,
    scenario,
    items,
    invalid,
    expected_status
):

    report = make_report(
        items=items,
        invalid=invalid,
        scenario=scenario
    )

    assert report["health"]["status"] == expected_status


def test_zero_items_incident(make_report):

    report = make_report(items=0)

    codes = [
        incident["code"]
        for incident in report["health"]["incidents"]
    ]

    assert "ZERO_ITEMS" in codes


def test_low_completeness(make_report):

    report = make_report(items=20)

    assert report["health"]["completeness_percent"] == 50

    codes = [
        incident["code"]
        for incident in report["health"]["incidents"]
    ]

    assert "LOW_COMPLETENESS" in codes


def test_low_data_quality(make_report):

    report = make_report(items=40, invalid=4)

    codes = [
        incident["code"]
        for incident in report["health"]["incidents"]
    ]

    assert "LOW_DATA_QUALITY" in codes


def test_robots_404_does_not_trigger_warning(
    make_report
):

    report = make_report()

    report["http_status_codes"] = {
        "200": 2,
        "404": 1
    }

    report["robots_status_codes"] = {
        "404": 1
    }

    health = evaluate_health(
        report,
        expected_items=40
    )

    assert health["status"] == "HEALTHY"


def test_http_403_triggers_warning(make_report):

    report = make_report()

    report["http_status_codes"]["403"] = 1

    health = evaluate_health(
        report,
        expected_items=40
    )

    assert health["status"] == "WARNING"


def test_download_exception(make_report):

    report = make_report()

    report["download_exceptions"] = 1

    health = evaluate_health(
        report,
        expected_items=40
    )

    assert health["status"] == "WARNING"
