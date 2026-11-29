
import re

from urllib.parse import urlsplit


def has_text(value):

    return isinstance(value, str) and bool(value.strip())


def validate_book(item, seen_urls):

    issues = []

    title = item.get("title")
    price = item.get("price")
    availability = item.get("availability")
    url = item.get("url")


    if not has_text(title):
        issues.append("missing_title")


    if not has_text(price):
        issues.append("missing_price")

    elif not re.fullmatch(
        r"£[0-9]+\.[0-9]{2}",
        price.strip()
    ):
        issues.append("invalid_price")


    if not has_text(availability):
        issues.append("missing_availability")


    if not has_text(url):

        issues.append("missing_url")

    else:

        url = url.strip()

        try:

            parsed = urlsplit(url)

            valid_url = (
                parsed.scheme in {"http", "https"}
                and bool(parsed.hostname)
            )

        except ValueError:

            valid_url = False

        if not valid_url:

            issues.append("invalid_url")

        elif url in seen_urls:

            issues.append("duplicate_url")

        else:

            seen_urls.add(url)

    return issues
