# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface

from itemadapter import ItemAdapter

from scrapewatch.validation import validate_book


class DataQualityPipeline:

    def __init__(self, stats):

        self.stats = stats
        self.seen_urls = set()

    @classmethod
    def from_crawler(cls, crawler):

        crawler.stats.set_value(
            "scrapewatch/quality/enabled",
            True
        )

        return cls(crawler.stats)

    def process_item(self, item, spider=None):

        adapter = ItemAdapter(item)

        self.stats.inc_value(
            "scrapewatch/quality/checked"
        )

        issues = validate_book(
            adapter,
            self.seen_urls
        )

        if issues:

            self.stats.inc_value(
                "scrapewatch/quality/invalid"
            )

            for issue in issues:

                self.stats.inc_value(
                    f"scrapewatch/quality/{issue}"
                )

        else:

            self.stats.inc_value(
                "scrapewatch/quality/valid"
            )

        return item
