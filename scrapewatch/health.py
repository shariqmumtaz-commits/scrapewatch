
def evaluate_health(
    report,
    expected_items=None,
    completeness_warning=80,
    completeness_critical=50,
    quality_warning=95,
    quality_critical=80
):

    incidents = []

    def add_incident(
        code,
        severity,
        message,
        recommendation
    ):

        incidents.append({
            "code": code,
            "severity": severity,
            "message": message,
            "recommendation": recommendation
        })

    items = report.get("items_scraped", 0)

    quality = report.get(
        "data_quality", {}
    ).get("quality_score")

    completeness = None

    if expected_items is not None:

        expected_items = int(expected_items)

        if expected_items <= 0:
            raise ValueError(
                "Expected items must be positive"
            )

        completeness = round(
            items / expected_items * 100, 2
        )

    # Check spider termination

    if (
        report.get("finish_reason") != "finished"
        or report.get("finish_reason_error")
    ):

        add_incident(
            "ABNORMAL_TERMINATION",
            "CRITICAL",
            "Spider did not finish normally.",
            "Inspect spider logs and exceptions."
        )

    # Check extraction completeness

    if items == 0:

        add_incident(
            "ZERO_ITEMS",
            "CRITICAL",
            "Spider extracted zero records.",
            "Inspect response content, selectors "
            "and pagination logic."
        )

    elif completeness is not None:

        if completeness < completeness_warning:

            severity = (
                "CRITICAL"
                if completeness < completeness_critical
                else "WARNING"
            )

            add_incident(
                "LOW_COMPLETENESS",
                severity,
                f"Extracted {items} of "
                f"{expected_items} expected records.",
                "Investigate pagination, selectors "
                "and missing source data."
            )

    # Check data quality

    if quality is not None:

        if quality < quality_warning:

            severity = (
                "CRITICAL"
                if quality < quality_critical
                else "WARNING"
            )

            add_incident(
                "LOW_DATA_QUALITY",
                severity,
                f"Data quality dropped to {quality}%.",
                "Inspect individual validation issues."
            )

    # Check network exceptions

    exceptions = report.get(
        "download_exceptions", 0
    )

    if exceptions > 0:

        add_incident(
            "DOWNLOAD_EXCEPTIONS",
            "WARNING",
            f"Detected {exceptions} download exceptions.",
            "Check connectivity, DNS, timeouts "
            "and proxy configuration."
        )

    # Check HTTP errors, excluding robots.txt responses

    http_statuses = report.get(
        "http_status_codes", {}
    )

    robots_statuses = report.get(
        "robots_status_codes", {}
    )

    for code, count in http_statuses.items():

        target_count = max(
            0,
            count - robots_statuses.get(code, 0)
        )

        if target_count == 0:
            continue

        status_code = int(code)

        if 400 <= status_code < 600:

            severity = (
                "CRITICAL"
                if status_code in {401, 407}
                else "WARNING"
            )

            recommendations = {
                401: "Check destination authentication.",
                403: "Investigate access restrictions.",
                407: "Verify proxy authentication.",
                429: "Respect Retry-After and reduce "
                     "request frequency.",
                404: "Verify destination URLs.",
                503: "Investigate service availability."
            }

            add_incident(
                f"HTTP_{code}",
                severity,
                f"Detected {target_count} HTTP "
                f"{code} responses.",
                recommendations.get(
                    status_code,
                    "Investigate the HTTP response."
                )
            )

    # Check logged errors

    if report.get("log_errors", 0) > 0:

        add_incident(
            "SPIDER_ERRORS",
            "WARNING",
            "Errors were recorded in spider logs.",
            "Inspect error logs and stack traces."
        )

    # Determine overall health

    if any(
        i["severity"] == "CRITICAL"
        for i in incidents
    ):

        status = "CRITICAL"

    elif incidents:

        status = "WARNING"

    else:

        status = "HEALTHY"

    return {
        "status": status,
        "expected_items": expected_items,
        "completeness_percent": completeness,
        "incident_count": len(incidents),
        "incidents": incidents
    }
