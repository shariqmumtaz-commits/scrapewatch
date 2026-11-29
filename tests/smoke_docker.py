"""Verify the demo crawl-to-API path in a fresh Docker checkout.

Run only after executing the four scenarios once against an empty database.
This is a CI smoke script, not a tool for resetting local data.
"""

import json
from pathlib import Path
import time
from urllib.request import urlopen

API = "http://127.0.0.1:8001"
DASHBOARD = "http://127.0.0.1:8501/_stcore/health"
EXPECTED = {
    "normal": (40, 100, 100, "HEALTHY", None),
    "partial": (20, 50, 100, "WARNING", "LOW_COMPLETENESS"),
    "dirty": (40, 100, 90, "WARNING", "LOW_DATA_QUALITY"),
    "broken": (0, 0, None, "CRITICAL", "ZERO_ITEMS"),
}


def get_json(path):
    with urlopen(API + path, timeout=10) as response:
        return json.load(response)


def wait_for_dashboard():
    for _ in range(30):
        try:
            with urlopen(DASHBOARD, timeout=3) as response:
                if response.status == 200:
                    return
        except OSError:
            pass
        time.sleep(2)
    raise RuntimeError("Dashboard did not become ready")


def main():
    wait_for_dashboard()
    runs = get_json("/runs")
    assert runs["count"] == 4, runs
    assert {r["scenario"] for r in runs["runs"]} == set(EXPECTED)
    for report in runs["runs"]:
        scenario = report["scenario"]
        count, completeness, quality, status, incident = EXPECTED[scenario]
        assert report["items_scraped"] == count, report
        assert report["finish_reason"] == "finished", report
        assert report["data_quality"]["items_checked"] == count, report
        assert report["data_quality"]["quality_score"] == quality, report
        assert report["health"]["completeness_percent"] == completeness, report
        assert report["health"]["status"] == status, report
        codes = {i["code"] for i in report["health"]["incidents"]}
        assert codes == ({incident} if incident else set()), report
        assert get_json("/runs/" + report["run_id"]) == report
        exported = Path("data") / f"{scenario}.json"
        assert len(json.loads(exported.read_text(encoding="utf-8"))) == count
        saved = Path("reports") / f"demo_books_{report['run_id']}.json"
        assert json.loads(saved.read_text(encoding="utf-8")) == report
    summary = get_json("/summary")
    assert summary["total_runs"] == 4, summary
    assert summary["total_items"] == 100, summary
    assert summary["checked_items"] == 100, summary
    assert summary["valid_items"] == 96, summary
    assert summary["invalid_items"] == 4, summary
    assert summary["overall_quality_score"] == 96, summary
    assert summary["total_incidents"] == 3, summary
    assert summary["healthy_run_rate"] == 25, summary
    assert get_json("/incidents?severity=CRITICAL")["count"] == 1
    print(
        "Docker smoke test passed: four scenarios, persisted reports, API and dashboard readiness."
    )


if __name__ == "__main__":
    main()
