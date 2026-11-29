
from scrapewatch.database import get_runs


runs = get_runs()

print(f"\nTotal runs retrieved: {len(runs)}\n")

for run in runs:

    health = run["health"]

    quality = run.get("data_quality", {})

    print(
        f"Spider: {run['spider_name']} | "
        f"Scenario: {run['scenario']} | "
        f"Status: {health['status']} | "
        f"Items: {run['items_scraped']} | "
        f"Quality: {quality.get('quality_score')} | "
        f"Incidents: {health['incident_count']}"
    )
