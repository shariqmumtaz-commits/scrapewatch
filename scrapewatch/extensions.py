
import json
import logging

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

from scrapy import signals
from scrapewatch.health import evaluate_health
from scrapewatch.database import save_run
from sqlalchemy.exc import SQLAlchemyError


logger = logging.getLogger(__name__)

REPORT_DIR = Path(__file__).resolve().parents[1] / "reports"


class ScrapeWatchExtension:

    def __init__(self, crawler):

        self.crawler = crawler
        self.spider_name = None
        self.finish_reason = None
        self.scenario = None
        self.expected_items = None

    @classmethod
    def from_crawler(cls, crawler):

        extension = cls(crawler)

        crawler.signals.connect(
            extension.spider_closed,
            signal=signals.spider_closed
        )

        crawler.signals.connect(
            extension.engine_stopped,
            signal=signals.engine_stopped
        )

        return extension

    def spider_closed(self, spider, reason):

     self.spider_name = spider.name
     self.finish_reason = reason

     self.scenario = getattr(
        spider,
        "scenario",
        "live"
    )

     self.expected_items = getattr(
        spider,
        "expected_items",
        None
    )
    def engine_stopped(self):

        if self.spider_name is None:
            return

        stats = self.crawler.stats.get_stats()

        now = datetime.now(timezone.utc)

        run_id = uuid4().hex

        response_statuses = {
            key.rsplit("/", 1)[-1]: value
            for key, value in stats.items()
            if key.startswith(
                "downloader/response_status_count/"
            )
        }

        robots_statuses = {
            key.rsplit("/", 1)[-1]: value
            for key, value in stats.items()
            if key.startswith(
                "robotstxt/response_status_count/"
            )
        }

        report = {
            "run_id": run_id,

            "spider_name": self.spider_name,
            "scenario": self.scenario,

            "recorded_at": now.isoformat(),

            "finish_reason": self.finish_reason,

            "finish_reason_error": stats.get(
                "finish_reason_error"
            ),

            "duration_seconds": round(
                stats.get("elapsed_time_seconds", 0), 2
            ),

            "items_scraped": stats.get(
                "item_scraped_count", 0
            ),

            "items_dropped": stats.get(
                "item_dropped_count", 0
            ),

            "total_requests": stats.get(
                "downloader/request_count", 0
            ),

            "total_responses": stats.get(
                "downloader/response_count", 0
            ),

            "http_status_codes": response_statuses,

            "robots_status_codes": robots_statuses,

            "download_exceptions": stats.get(
                "downloader/exception_count", 0
            ),

            "retry_count": stats.get(
                "retry/count", 0
            ),

            "log_errors": stats.get(
                "log_count/ERROR", 0
            )
        }
        
        prefix = "scrapewatch/quality/"

        checked = stats.get(prefix + "checked", 0)
        valid = stats.get(prefix + "valid", 0)
        invalid = stats.get(prefix + "invalid", 0)

        report["data_quality"] = {
            "enabled": stats.get(
                prefix + "enabled", False
            ),

            "items_checked": checked,

            "valid_items": valid,

            "invalid_items": invalid,

            "quality_score": (
                round(valid / checked * 100, 2)
                if checked else None
            ),

            "issues": {
                issue: stats.get(prefix + issue, 0)
                for issue in [
                    "missing_title",
                    "missing_price",
                    "invalid_price",
                    "missing_availability",
                    "missing_url",
                    "invalid_url",
                    "duplicate_url"
                ]
            }
        }

        report["health"] = evaluate_health(
          report,
          expected_items=self.expected_items
        )
        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        filename = REPORT_DIR / (
            f"{self.spider_name}_{run_id}.json"
        )

        with filename.open("w", encoding="utf-8") as file:

            json.dump(report, file, indent=4)

        logger.info(
            "ScrapeWatch report saved: %s",
            filename
        )
        try:

            save_run(report)

            logger.info(
                "ScrapeWatch database record saved: %s",
                report["run_id"]
            )

        except SQLAlchemyError:

            logger.exception(
                "Failed to save ScrapeWatch database record"
            )
