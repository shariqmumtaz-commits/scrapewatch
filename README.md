# ScrapeWatch

[![ScrapeWatch CI](https://github.com/shariqmumtaz-commits/scrapewatch/actions/workflows/ci.yml/badge.svg)](https://github.com/shariqmumtaz-commits/scrapewatch/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB)
![Scrapy](https://img.shields.io/badge/Scrapy-Web%20Crawling-60A839)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**A self-hosted monitoring and data quality toolkit for Scrapy workloads.**

ScrapeWatch captures scraper execution metrics, validates extracted records, detects rule-based anomalies and stores historical run reports. A REST API and Streamlit dashboard make it possible to investigate extraction failures, incomplete datasets and declining data quality.

## Why ScrapeWatch?

A successful HTTP response or a spider that finishes normally does not guarantee a usable dataset. Changes in page structure, missing fields and duplicate records can cause silent data loss. ScrapeWatch evaluates both extraction completeness and record quality, rather than relying on HTTP status codes alone.

## Dashboard

![ScrapeWatch dashboard with five controlled demo runs](docs/screenshots/dashboard.png)

*Demonstration: five runs (four controlled scenarios plus a successful repeat of the normal scenario), 140 extracted records, 97.14% aggregate data quality and three detected incidents.*

### Historical performance and data quality

![Historical extraction performance, execution duration and data quality history](docs/screenshots/analytics.png)

*The extraction chart shows the expected 40 records per run, incomplete extraction, a zero-record failure and a subsequent successful run.*

![Data quality issues detected by ScrapeWatch](docs/screenshots/quality_issues.png)

*The dirty scenario produces four distinct validation issues.*

## Features

- **Scrapy instrumentation:** custom extension collects run duration, item counts, response status codes, retries, download exceptions and execution errors.
- **Data quality validation:** item pipeline detects missing fields, invalid prices, malformed URLs and duplicate URLs; invalid records are counted rather than silently discarded.
- **Rule-based health classification:** classifies runs as HEALTHY, WARNING or CRITICAL with incident codes and troubleshooting recommendations.
- **Persistent run history:** JSON reports and SQLite storage via SQLAlchemy, with idempotent insertion by run ID.
- **REST monitoring API:** retrieve run details, filter run history, calculate aggregate metrics and list detected incidents.
- **Interactive dashboard:** historical performance charts, run filters, incident details, individual JSON reports and CSV export.
- **Reproducible failure simulation:** four deterministic scenarios hosted by a local FastAPI demo service.
- **Containerized execution:** Docker Compose services for the demo website, monitoring API, dashboard and on-demand crawler.
- **Automated testing:** 41 Pytest cases covering validation, health rules, analytics, persistence, the shared data-quality schema and API behavior; GitHub Actions exercises the four-scenario Docker integration flow.

## Architecture

```mermaid
flowchart TD
    A[Books to Scrape / Local demo website] --> B[Scrapy spider]
    B --> C[Data quality pipeline]
    B --> D[Scrapy monitoring extension]
    C -->|Validation statistics| D
    D --> E[Rule-based health engine]
    E --> F[(SQLite run history)]
    E --> G[JSON run reports]
    C --> H[Extracted records]
    F --> I[FastAPI monitoring API]
    I --> J[Streamlit dashboard]
    J --> K[Charts / incidents / CSV export]
```

The crawler, API and dashboard use the same codebase. Docker Compose provides an internal network; the crawler and API share a host-mounted SQLite database. Generated datasets and reports are intentionally excluded from Git.

## Quick start — Docker Compose

**Requirements:** Git, Docker with the Compose plugin, and free local ports 8000, 8001 and 8501.

```bash
git clone https://github.com/shariqmumtaz-commits/scrapewatch.git
cd scrapewatch
mkdir -p data reports

docker compose build api
docker compose up -d --no-build --wait
```

| Service | Address |
| --- | --- |
| Dashboard | http://localhost:8501 |
| Monitoring API (Swagger UI) | http://localhost:8001/docs |
| Demo website (normal scenario) | http://localhost:8000/demo/normal/1 |

A fresh installation has no historical runs. Generate the four controlled scenarios:

```bash
for scenario in normal partial dirty broken; do
  docker compose run --rm crawler \
    scrapy crawl demo_books -a scenario="$scenario" \
    -O "data/$scenario.json"
done
```

Open the dashboard and refresh it to see the results. Repeating the commands adds new run history; the exported JSON dataset for each scenario is overwritten.

Check service status or logs:

```bash
docker compose ps
docker compose logs api dashboard
```

Stop the services:

```bash
docker compose down
```

The `data/` and `reports/` directories persist on the host.

## Controlled failure scenarios

Each demo run expects 40 items across two pages.

| Scenario | Extracted | Completeness | Data quality | Health | Incident |
| --- | ---: | ---: | ---: | --- | --- |
| `normal` | 40 | 100% | 100% | HEALTHY | None |
| `partial` | 20 | 50% | 100% | WARNING | `LOW_COMPLETENESS` |
| `dirty` | 40 | 100% | 90% | WARNING | `LOW_DATA_QUALITY` |
| `broken` | 0 | 0% | N/A | CRITICAL | `ZERO_ITEMS` |

The dirty scenario simulates a missing title, a missing price, an invalid price and a duplicate URL. The broken scenario changes the card selector while still serving an HTTP response.

The aggregate quality score is weighted by the number of records checked: one execution of each of the four scenarios produces 96 valid records out of 100 checked (96%), not an unweighted average of per-run percentages. The five-run dashboard example includes an additional successful normal run, producing 136 valid records out of 140 checked (97.14%). A run with zero records has no data quality score.

![Detected incidents and run history](docs/screenshots/incidents.png)

## Health rules

The default completeness warning threshold is below 80%, with critical severity below 50%. The default data quality warning threshold is below 95%, with critical severity below 80%. Zero extracted items are critical. The health engine also evaluates abnormal termination, download exceptions, HTTP failures and logged errors. HTTP counts attributed to robots.txt are separated from page-response error checks.

The expected item count is configured by the spider; this is a deterministic threshold-based system, not a machine learning anomaly detector.

## Monitoring API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Service status |
| GET | `/runs` | Run history; optional spider, status and scenario filters |
| GET | `/runs/{run_id}` | Full report for one run |
| GET | `/summary` | Aggregated statistics over selected recent runs |
| GET | `/incidents` | Incidents from selected recent runs; optional severity filter |

Example requests:

```bash
curl 'http://localhost:8001/runs?spider_name=demo_books&status=CRITICAL'
curl 'http://localhost:8001/summary?spider_name=demo_books'
curl 'http://localhost:8001/incidents?severity=WARNING'
```

The API supports a `limit` query parameter for recent runs (1–1000, default 100). On `/incidents`, this limits the runs inspected, not the number of returned incidents.

[Swagger UI response example](docs/screenshots/api.png) · [Individual JSON run report](docs/screenshots/run_details.png) · [Critical incident and troubleshooting recommendation](docs/screenshots/critical_incident.png)

## Local development — without Docker

Python 3.13 is the development and CI target.

```bash
python3.13 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p data reports
```

Start the following in separate terminals from the project root (with the virtual environment activated in each):

```bash
# Terminal 1: demo site
uvicorn demo_site:app --host 127.0.0.1 --port 8000
```

```bash
# Terminal 2: monitoring API
uvicorn monitor_api:app --host 127.0.0.1 --port 8001
```

```bash
# Terminal 3: dashboard
streamlit run dashboard.py --server.address 127.0.0.1
```

```bash
# Terminal 4: controlled scraper
scrapy crawl demo_books -a scenario=normal -O data/normal.json

# Optional: public scraping practice website (two pages)
scrapy crawl books -O data/books.json
```

Do not run these local services and the corresponding Docker services on the same ports simultaneously.

### Configuration

| Environment variable | Local default | Docker value |
| --- | --- | --- |
| `SCRAPEWATCH_DEMO_URL` | `http://127.0.0.1:8000` | `http://demo:8000` |
| `SCRAPEWATCH_API_URL` | `http://127.0.0.1:8001` | `http://api:8001` |

## Testing

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m ruff format scrapewatch tests dashboard.py demo_site.py monitor_api.py inspect_db.py
python -m pytest tests/ -v
```

| Test category | Cases |
| --- | ---: |
| Record validation | 8 |
| Health engine | 10 |
| Historical analytics | 3 |
| SQLite persistence | 5 |
| API endpoints | 12 |
| Shared report schema | 3 |
| **Total** | **41** |

The suite uses temporary SQLite databases, so tests do not alter existing run history. The tests do not require a live target website. GitHub Actions is configured to run the suite on pushes and pull requests to `main`, and to validate the Compose configuration. A separate Docker smoke job builds the image, starts the services, runs all four controlled scenarios, checks exported datasets and JSON reports against the API, verifies aggregate statistics and checks dashboard HTTP readiness. The workflow badge reports the current CI status.

## Project layout

```text
scrapewatch/
├── .github/workflows/ci.yml
├── docs/screenshots/
├── scrapewatch/
│   ├── spiders/
│   │   ├── books.py
│   │   └── demo_books.py
│   ├── analytics.py
│   ├── database.py
│   ├── extensions.py
│   ├── health.py
│   ├── pipelines.py
│   ├── report_schema.py
│   ├── settings.py
│   └── validation.py
├── tests/
├── dashboard.py
├── demo_site.py
├── inspect_db.py
├── monitor_api.py
├── Dockerfile
├── compose.yml
├── requirements.txt
├── requirements-dev.txt
└── scrapy.cfg
```

## Scope and limitations

This project is a local, self-hosted portfolio implementation of scraping observability. It uses a single SQLite database and fixed spider-specific expectations. The dashboard refreshes on demand; the crawler is invoked manually. There is no distributed job scheduler, external alert delivery, authentication or automated remediation. The API and dashboard are intended for local use, not exposure to the public internet. The CI smoke job exercises the demo crawl-to-API flow and dashboard HTTP readiness; it does not automate browser interaction or visually verify the dashboard.

Potential extensions include adaptive baselines, scheduled monitoring, alert integrations, and centralized storage for distributed crawlers.

## License

ScrapeWatch is released under the [MIT License](LICENSE).
