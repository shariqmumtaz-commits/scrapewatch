
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse

app = FastAPI(title="ScrapeWatch Test Website")

SCENARIOS = {
    "normal",
    "partial",
    "dirty",
    "broken"
}


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots():

    return "User-agent: *\nAllow: /"


@app.get(
    "/demo/{scenario}/{page}",
    response_class=HTMLResponse
)
def products(scenario: str, page: int):

    if scenario not in SCENARIOS:
        raise HTTPException(
            status_code=404,
            detail="Unknown scenario"
        )

    if page not in {1, 2}:
        raise HTTPException(status_code=404)

    product_count = (
        10 if scenario == "partial" else 20
    )

    cards = []

    for index in range(product_count):

        product_id = (page - 1) * 20 + index + 1

        title = f"Demo Book {product_id}"
        price = "£19.99"
        availability = "In stock"
        url = f"/book/{product_id}"

        if scenario == "dirty":

            if product_id == 2:
                title = ""

            elif product_id == 3:
                price = ""

            elif product_id == 4:
                price = "Unknown"

            elif product_id == 5:
                url = "/book/1"

        card_class = (
            "changed_product"
            if scenario == "broken"
            else "product_pod"
        )

        cards.append(f"""
            <article class="{card_class}">
                <h3>
                    <a href="{url}" title="{title}">
                        Demo Book {product_id}
                    </a>
                </h3>

                <p class="price_color">{price}</p>

                <p class="instock availability">
                    {availability}
                </p>
            </article>
        """)

    pagination = ""

    if page == 1:

        pagination = f"""
            <ul>
                <li class="next">
                    <a href="/demo/{scenario}/2">
                        Next
                    </a>
                </li>
            </ul>
        """

    return f"""
        <html>
            <head>
                <title>ScrapeWatch - {scenario}</title>
            </head>
            <body>
                <h1>Scenario: {scenario}</h1>
                {''.join(cards)}
                {pagination}
            </body>
        </html>
    """
