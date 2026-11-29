
import pytest

from fastapi.testclient import TestClient

from monitor_api import app
from scrapewatch.database import save_run


@pytest.fixture
def client(isolated_db):

    with TestClient(app) as test_client:
        yield test_client


def test_api_is_running(client):

    response = client.get("/")

    assert response.status_code == 200


def test_get_runs(client, make_report):

    save_run(make_report())

    response = client.get("/runs")

    assert response.status_code == 200
    assert response.json()["count"] == 1


def test_get_individual_run(client, make_report):

    report = make_report()

    save_run(report)

    response = client.get(
        f"/runs/{report['run_id']}"
    )

    assert response.status_code == 200

    assert response.json()["run_id"] == report["run_id"]


def test_missing_run(client):

    response = client.get("/runs/nonexistent")

    assert response.status_code == 404


def test_summary_endpoint(client, make_report):

    save_run(make_report())

    response = client.get("/summary")

    assert response.status_code == 200
    assert response.json()["total_runs"] == 1


def test_status_filter(client, make_report):

    save_run(make_report(40, 0, "normal"))
    save_run(make_report(0, 0, "broken"))

    response = client.get(
        "/runs",
        params={"status": "CRITICAL"}
    )

    assert response.status_code == 200
    assert response.json()["count"] == 1


def test_invalid_status(client):

    response = client.get(
        "/runs",
        params={"status": "INVALID"}
    )

    assert response.status_code == 422


def test_invalid_limit(client):

    response = client.get(
        "/runs",
        params={"limit": 0}
    )

    assert response.status_code == 422
