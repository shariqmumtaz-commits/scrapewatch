
from collections import Counter


def calculate_summary(runs):

    total_runs = len(runs)

    statuses = Counter(
        run["health"]["status"]
        for run in runs
    )

    total_items = sum(
        run["items_scraped"]
        for run in runs
    )

    total_incidents = sum(
        run["health"]["incident_count"]
        for run in runs
    )

    checked_items = sum(
        run.get("data_quality", {}).get(
            "items_checked", 0
        )
        for run in runs
    )

    valid_items = sum(
        run.get("data_quality", {}).get(
            "valid_items", 0
        )
        for run in runs
    )

    invalid_items = sum(
        run.get("data_quality", {}).get(
            "invalid_items", 0
        )
        for run in runs
    )

    total_duration = sum(
        run["duration_seconds"]
        for run in runs
    )

    issue_counts = Counter()
    incident_counts = Counter()

    for run in runs:

        issue_counts.update(
            run.get("data_quality", {}).get(
                "issues", {}
            )
        )

        for incident in run["health"]["incidents"]:

            incident_counts[incident["code"]] += 1

    return {

        "total_runs": total_runs,

        "monitored_spiders": len({
            run["spider_name"] for run in runs
        }),

        "healthy_runs": statuses["HEALTHY"],

        "warning_runs": statuses["WARNING"],

        "critical_runs": statuses["CRITICAL"],

        "healthy_run_rate": (
            round(
                statuses["HEALTHY"] / total_runs * 100,
                2
            )
            if total_runs else None
        ),

        "total_items": total_items,

        "checked_items": checked_items,

        "valid_items": valid_items,

        "invalid_items": invalid_items,

        "overall_quality_score": (
            round(valid_items / checked_items * 100, 2)
            if checked_items else None
        ),

        "average_duration_seconds": (
            round(total_duration / total_runs, 2)
            if total_runs else None
        ),

        "total_incidents": total_incidents,

        "issue_breakdown": dict(issue_counts),

        "incident_breakdown": dict(incident_counts)
    }


def extract_incidents(runs):

    incidents = []

    for run in runs:

        for incident in run["health"]["incidents"]:

            incidents.append({
                "run_id": run["run_id"],
                "spider_name": run["spider_name"],
                "scenario": run.get("scenario", "live"),
                "recorded_at": run["recorded_at"],
                **incident
            })

    return incidents
