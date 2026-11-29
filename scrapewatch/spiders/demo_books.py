
import os

from urllib.parse import urlsplit

from scrapewatch.spiders.books import BooksSpider


class DemoBooksSpider(BooksSpider):

    name = "demo_books"

    def __init__(
        self,
        scenario="normal",
        *args,
        **kwargs
    ):

        super().__init__(*args, **kwargs)

        if scenario not in {
            "normal",
            "partial",
            "dirty",
            "broken"
        }:
            raise ValueError("Invalid scenario")

        self.scenario = scenario

        base_url = os.getenv(
            "SCRAPEWATCH_DEMO_URL",
            "http://127.0.0.1:8000"
        ).rstrip("/")

        self.allowed_domains = [
            urlsplit(base_url).hostname
        ]

        self.start_urls = [
            f"{base_url}/demo/{scenario}/1"
        ]
