
import os

import pandas as pd
import requests
import streamlit as st

from scrapewatch.analytics import (
    calculate_summary,
    extract_incidents
)


API_URL = os.getenv(
    "SCRAPEWATCH_API_URL",
    "http://127.0.0.1:8001"
).rstrip("/")


st.set_page_config(
    page_title="ScrapeWatch",
    page_icon="📡",
    layout="wide"
)


def fetch_data(endpoint, params=None):

    response = requests.get(
        f"{API_URL}/{endpoint}",
        params=params,
        timeout=10
    )

    response.raise_for_status()

    return response.json()


def format_percent(value):

    return (
        f"{value:.2f}%"
        if value is not None
        else "N/A"
    )


# Dashboard heading

st.title("📡 ScrapeWatch")

st.caption(
    "Web Scraping Monitoring, "
    "Performance Analytics & Data Quality"
)


# Sidebar filters

st.sidebar.header("Monitoring filters")

spider_name = st.sidebar.text_input(
    "Spider name",
    placeholder="All spiders"
)

scenario = st.sidebar.selectbox(
    "Scenario",
    ["All", "live", "normal", "partial", "dirty", "broken"]
)

status = st.sidebar.selectbox(
    "Health status",
    ["All", "HEALTHY", "WARNING", "CRITICAL"]
)

limit = st.sidebar.slider(
    "Maximum historical runs",
    min_value=10,
    max_value=1000,
    value=100,
    step=10
)

st.sidebar.button("Refresh dashboard")

params = {"limit": limit}

if spider_name.strip():

    params["spider_name"] = spider_name.strip()

if scenario != "All":

    params["scenario"] = scenario

if status != "All":

    params["status"] = status


# Retrieve monitoring data

try:

    payload = fetch_data(
        "runs",
        params=params
    )

    runs = payload["runs"]

except (requests.RequestException, ValueError, KeyError):

    st.error(
        "Unable to connect to the monitoring API. "
        "Make sure monitor_api is running on port 8001."
    )

    st.stop()


st.sidebar.success("Monitoring API connected")

st.sidebar.caption(f"API: {API_URL}")


# Empty-state handling

if not runs:

    st.info(
        "No scraping runs match the selected filters."
    )

    st.stop()


# Calculate analytics from the same retrieved runs

summary = calculate_summary(runs)

incidents = extract_incidents(runs)


# Overview metrics

st.subheader("Monitoring overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total runs",
    summary["total_runs"]
)

col2.metric(
    "Monitored spiders",
    summary["monitored_spiders"]
)

col3.metric(
    "Records extracted",
    summary["total_items"]
)


col4, col5, col6 = st.columns(3)

col4.metric(
    "Healthy run rate",
    format_percent(summary["healthy_run_rate"])
)

col5.metric(
    "Overall data quality",
    format_percent(summary["overall_quality_score"])
)

col6.metric(
    "Detected incidents",
    summary["total_incidents"]
)


st.divider()


# Run health distribution

st.subheader("Run health distribution")

healthy, warning, critical = st.columns(3)

with healthy:

    st.success(
        f"HEALTHY: {summary['healthy_runs']}"
    )

with warning:

    st.warning(
        f"WARNING: {summary['warning_runs']}"
    )

with critical:

    st.error(
        f"CRITICAL: {summary['critical_runs']}"
    )


# Convert stored runs into tabular data

rows = []

for run in runs:

    health = run["health"]

    quality = run.get("data_quality", {})

    rows.append({

        "Run ID": run["run_id"],

        "Spider": run["spider_name"],

        "Scenario": run.get("scenario", "live"),

        "Timestamp": run["recorded_at"],

        "Status": health["status"],

        "Items extracted": run["items_scraped"],

        "Expected items": health["expected_items"],

        "Completeness (%)": health["completeness_percent"],

        "Quality (%)": quality.get("quality_score"),

        "Duration (s)": run["duration_seconds"],

        "Incidents": health["incident_count"]
    })


df = pd.DataFrame(rows)

df["Timestamp"] = pd.to_datetime(
    df["Timestamp"],
    utc=True
)

history = df.sort_values("Timestamp").reset_index(
    drop=True
)

history["Run number"] = history.index + 1


# Historical performance charts

st.divider()

st.subheader("Historical extraction performance")

st.line_chart(
    history,
    x="Run number",
    y=["Items extracted", "Expected items"]
)

left, right = st.columns(2)

with left:

    st.subheader("Execution duration")

    st.line_chart(
        history,
        x="Run number",
        y="Duration (s)"
    )

    st.caption(
        f"Average duration: "
        f"{summary['average_duration_seconds']} seconds"
    )

with right:

    st.subheader("Data quality history")

    if history["Quality (%)"].notna().any():

        st.line_chart(
            history,
            x="Run number",
            y="Quality (%)"
        )

    else:

        st.info("No evaluated data quality scores.")

    st.caption(
        "Runs with no checked records have "
        "an unavailable quality score."
    )


# Data quality issues

st.divider()

st.subheader("Data quality issues")

issues = {

    issue: count

    for issue, count
    in summary["issue_breakdown"].items()

    if count > 0
}

if issues:

    issues_df = pd.DataFrame({

        "Issue": list(issues.keys()),

        "Count": list(issues.values())
    })

    st.bar_chart(
        issues_df,
        x="Issue",
        y="Count"
    )

else:

    st.success(
        "No data quality issues detected."
    )


# Incident management

st.divider()

st.subheader("Detected incidents")

if incidents:

    for incident in incidents:

        title = (
            f"{incident['severity']} | "
            f"{incident['code']} | "
            f"{incident['scenario']}"
        )

        with st.expander(title):

            st.write(incident["message"])

            st.markdown("**Recommendation**")

            st.write(incident["recommendation"])

            st.caption(
                f"Spider: {incident['spider_name']} | "
                f"Time: {incident['recorded_at']}"
            )

else:

    st.success(
        "No incidents in the selected runs."
    )


# Historical run table

st.divider()

st.subheader("Scraping run history")

st.dataframe(
    df,
    hide_index=True,
    column_order=[
        "Timestamp",
        "Spider",
        "Scenario",
        "Status",
        "Items extracted",
        "Expected items",
        "Completeness (%)",
        "Quality (%)",
        "Duration (s)",
        "Incidents"
    ]
)


# Individual run inspection

st.subheader("Inspect individual run")

run_options = {

    (
        f"{run['scenario']} | "
        f"{run['health']['status']} | "
        f"{run['run_id'][:8]}"
    ): run

    for run in runs
}

selected_run = st.selectbox(
    "Select scraping run",
    list(run_options.keys())
)

with st.expander("View complete JSON report"):

    st.json(run_options[selected_run])


# Export run history

st.download_button(
    label="Download run history (CSV)",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="scrapewatch_history.csv",
    mime="text/csv"
)


st.divider()

st.caption(
    "ScrapeWatch v1.0 | "
    "Scraping observability and data quality monitoring"
)
