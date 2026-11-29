from scrapewatch.report_schema import build_data_quality


def test_quality_report_contract():
    report = build_data_quality(enabled=True, checked=40, valid=36, invalid=4)
    assert set(report) == {
        "enabled",
        "items_checked",
        "valid_items",
        "invalid_items",
        "quality_score",
        "issues",
    }
    assert report["items_checked"] == 40
    assert report["valid_items"] == 36
    assert report["invalid_items"] == 4
    assert report["quality_score"] == 90.0


def test_empty_quality_report():
    report = build_data_quality(enabled=True, checked=0, valid=0, invalid=0)
    assert report["quality_score"] is None
    assert report["items_checked"] == 0


def test_quality_issue_counts():
    report = build_data_quality(
        enabled=True, checked=2, valid=1, invalid=1, issues={"missing_title": 1}
    )
    assert report["issues"] == {
        "missing_title": 1,
        "missing_price": 0,
        "invalid_price": 0,
        "missing_availability": 0,
        "missing_url": 0,
        "invalid_url": 0,
        "duplicate_url": 0,
    }
