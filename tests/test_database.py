
from scrapewatch.database import (
    save_run,
    get_runs,
    get_run
)


def test_save_and_retrieve(
    isolated_db,
    make_report
):

    report = make_report()

    save_run(report)

    result = get_run(report["run_id"])

    assert result is not None
    assert result["run_id"] == report["run_id"]
    assert result["items_scraped"] == 40


def test_duplicate_run_prevention(
    isolated_db,
    make_report
):

    report = make_report()

    save_run(report)
    save_run(report)

    assert len(get_runs()) == 1


def test_filter_by_status(
    isolated_db,
    make_report
):

    save_run(make_report(40, 0, "normal"))
    save_run(make_report(0, 0, "broken"))

    runs = get_runs(status="CRITICAL")

    assert len(runs) == 1
    assert runs[0]["scenario"] == "broken"


def test_filter_by_scenario(
    isolated_db,
    make_report
):

    save_run(make_report(40, 0, "normal"))
    save_run(make_report(20, 0, "partial"))

    runs = get_runs(scenario="partial")

    assert len(runs) == 1
    assert runs[0]["items_scraped"] == 20


def test_nonexistent_run(isolated_db):

    assert get_run("nonexistent") is None
