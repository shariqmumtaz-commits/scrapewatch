
from typing import Literal

from fastapi import FastAPI, HTTPException, Query

from scrapewatch.database import get_runs, get_run

from scrapewatch.analytics import (
    calculate_summary,
    extract_incidents
)


app = FastAPI(
    title="ScrapeWatch Monitoring API",
    description=(
        "Web scraping health monitoring, "
        "historical analytics and incident detection."
    ),
    version="1.0.0"
)

HealthStatus = Literal[
    "HEALTHY",
    "WARNING",
    "CRITICAL"
]


@app.get("/")
def root():

    return {
        "service": "ScrapeWatch",
        "status": "online",
        "version": "1.0.0"
    }


@app.get("/runs")
def list_runs(
    limit: int = Query(100, ge=1, le=1000),
    spider_name: str | None = None,
    status: HealthStatus | None = None,
    scenario: str | None = None
):

    runs = get_runs(
        limit=limit,
        spider_name=spider_name,
        status=status,
        scenario=scenario
    )

    return {
        "count": len(runs),
        "runs": runs
    }


@app.get("/runs/{run_id}")
def run_details(run_id: str):

    run = get_run(run_id)

    if run is None:

        raise HTTPException(
            status_code=404,
            detail="Scraping run not found"
        )

    return run


@app.get("/summary")
def summary(
    limit: int = Query(100, ge=1, le=1000),
    spider_name: str | None = None,
    scenario: str | None = None
):

    runs = get_runs(
        limit=limit,
        spider_name=spider_name,
        scenario=scenario
    )

    return calculate_summary(runs)


@app.get("/incidents")
def list_incidents(
    limit: int = Query(100, ge=1, le=1000),
    severity: Literal[
        "WARNING", "CRITICAL"
    ] | None = None,
    spider_name: str | None = None,
    scenario: str | None = None
):

    runs = get_runs(
        limit=limit,
        spider_name=spider_name,
        scenario=scenario
    )

    incidents = extract_incidents(runs)

    if severity:

        incidents = [
            incident for incident in incidents
            if incident["severity"] == severity
        ]

    return {
        "count": len(incidents),
        "incidents": incidents
    }
