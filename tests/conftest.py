
import pytest

from uuid import uuid4
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from scrapewatch import database
from scrapewatch.health import evaluate_health


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):

    db_path = tmp_path / "test.db"

    engine = create_engine(
        f"sqlite:///{db_path}"
    )

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(database, "engine", engine)

    monkeypatch.setattr(
        database,
        "SessionLocal",
        sessionmaker(bind=engine)
    )

    database.init_db()

    yield

    engine.dispose()


@pytest.fixture
def make_report():

    def factory(
        items=40,
        invalid=0,
        scenario="normal"
    ):

        valid = items - invalid

        report = {
            "run_id": uuid4().hex,
            "spider_name": "demo_books",
            "scenario": scenario,
            "recorded_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "finish_reason": "finished",
            "finish_reason_error": False,
            "duration_seconds": 2.0,
            "items_scraped": items,
            "items_dropped": 0,
            "total_requests": 3,
            "total_responses": 3,
            "download_exceptions": 0,
            "retry_count": 0,
            "log_errors": 0,
            "http_status_codes": {"200": 3},
            "robots_status_codes": {"200": 1},
            
            "data_quality": {
            "enabled": True,
            "items_checked": items,
            "valid_items": valid,
            "invalid_items": invalid,
            "quality_score": (
        round(valid / items * 100, 2)
        if items else None
         ),
         "issues": {}
        }
 
            }
        

        report["health"] = evaluate_health(
            report,
            expected_items=40
        )

        return report

    return factory
