
from pathlib import Path

from sqlalchemy import (
    create_engine,
    String,
    Integer,
    Float,
    JSON,
    select
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    sessionmaker
)

from sqlalchemy.dialects.sqlite import insert


DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "scrapewatch.db"
)

engine = create_engine(
    f"sqlite:///{DB_PATH}"
)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class ScrapeRun(Base):

    __tablename__ = "scrape_runs"

    run_id: Mapped[str] = mapped_column(
        String(32),
        primary_key=True
    )

    spider_name: Mapped[str] = mapped_column(
        String(100),
        index=True
    )

    scenario: Mapped[str] = mapped_column(
        String(50)
    )

    recorded_at: Mapped[str] = mapped_column(
        String(40),
        index=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        index=True
    )

    items_scraped: Mapped[int] = mapped_column(
        Integer
    )

    duration_seconds: Mapped[float] = mapped_column(
        Float
    )

    quality_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    completeness_percent: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    incident_count: Mapped[int] = mapped_column(
        Integer
    )

    report: Mapped[dict] = mapped_column(
        JSON
    )


def init_db():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    Base.metadata.create_all(engine)


def save_run(report):

    init_db()

    health = report["health"]

    quality = report.get(
        "data_quality", {}
    )

    statement = insert(ScrapeRun).values(

        run_id=report["run_id"],

        spider_name=report["spider_name"],

        scenario=report.get("scenario", "live"),

        recorded_at=report["recorded_at"],

        status=health["status"],

        items_scraped=report["items_scraped"],

        duration_seconds=report["duration_seconds"],

        quality_score=quality.get("quality_score"),

        completeness_percent=health.get(
            "completeness_percent"
        ),

        incident_count=health["incident_count"],

        report=report

    ).on_conflict_do_nothing(
        index_elements=["run_id"]
    )

    with SessionLocal.begin() as session:

        session.execute(statement)



def get_runs(
    limit=100,
    spider_name=None,
    status=None,
    scenario=None
):

    init_db()

    with SessionLocal() as session:

        statement = select(ScrapeRun)

        if spider_name:
            statement = statement.where(
                ScrapeRun.spider_name == spider_name
            )

        if status:
            statement = statement.where(
                ScrapeRun.status == status
            )

        if scenario:
            statement = statement.where(
                ScrapeRun.scenario == scenario
            )

        statement = (
            statement
            .order_by(ScrapeRun.recorded_at.desc())
            .limit(limit)
        )

        runs = session.scalars(statement).all()

        return [run.report for run in runs]


def get_run(run_id):

    init_db()

    with SessionLocal() as session:

        run = session.get(ScrapeRun, run_id)

        return run.report if run else None

