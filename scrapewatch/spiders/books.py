
import scrapy


class BooksSpider(scrapy.Spider):

    name = "books"
    expected_items = 40

    allowed_domains = ["books.toscrape.com"]

    start_urls = [
        "https://books.toscrape.com/"
    ]

    
    custom_settings = {
    "DOWNLOAD_DELAY": 1,
    "CONCURRENT_REQUESTS_PER_DOMAIN": 2,
    "ROBOTSTXT_OBEY": True,

    "ITEM_PIPELINES": {
        "scrapewatch.pipelines.DataQualityPipeline": 300
    }
}

    def parse(self, response, page=1):

        books = response.css("article.product_pod")

        for book in books:

            relative_url = book.css(
                "h3 a::attr(href)"
            ).get()

            yield {
                "title": book.css(
                    "h3 a::attr(title)"
                ).get(),

                "price": book.css(
                    "p.price_color::text"
                ).get(),

                "availability": book.css(
                    "p.instock.availability"
                ).xpath("normalize-space(.)").get(),

                "url": (
                    response.urljoin(relative_url)
                    if relative_url else None
                ),

                "page": page
            }

        next_page = response.css(
            "li.next a::attr(href)"
        ).get()

        if next_page and page < 2:

            yield response.follow(
                next_page,
                callback=self.parse,
                cb_kwargs={"page": page + 1}
            )
