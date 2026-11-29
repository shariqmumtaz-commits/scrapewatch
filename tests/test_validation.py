
import pytest

from scrapewatch.validation import validate_book


@pytest.fixture
def valid_book():

    return {
        "title": "Example Book",
        "price": "£19.99",
        "availability": "In stock",
        "url": "https://example.com/book/1",
        "page": 1
    }


def test_valid_book(valid_book):

    assert validate_book(valid_book, set()) == []


@pytest.mark.parametrize(
    "field,value,expected_issue",
    [
        ("title", "", "missing_title"),
        ("price", "", "missing_price"),
        ("price", "Unknown", "invalid_price"),
        ("availability", "", "missing_availability"),
        ("url", "", "missing_url"),
        ("url", "invalid-url", "invalid_url")
    ]
)
def test_invalid_fields(
    valid_book,
    field,
    value,
    expected_issue
):

    valid_book[field] = value

    issues = validate_book(valid_book, set())

    assert expected_issue in issues


def test_duplicate_url(valid_book):

    seen_urls = set()

    assert validate_book(
        valid_book, seen_urls
    ) == []

    issues = validate_book(
        valid_book, seen_urls
    )

    assert "duplicate_url" in issues
