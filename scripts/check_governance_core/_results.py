
API_VERSION = 1


def check_result(status: str, errors: list[str], checks: list[dict[str, object]] | None = None,
    warnings: list[str] | None = None, **roots: str) -> dict[str, object]:
    """Build the run_checks envelope; the reconciled work universe derives from the check records."""

    records = checks or []
    planned = [str(record["id"]) for record in records]
    return {"api_version": API_VERSION, "status": status, **roots, "checks": records, "planned": planned, "eligible": planned,
            "executed": [str(record["id"]) for record in records if record["status"] == "PASSED"], "skipped": [],
            "failed": [str(record["id"]) for record in records if record["status"] == "FAILED"],
            "errors": errors, "warnings": warnings or []}


def document_result(status: str, documents: list[str], errors: list[str]) -> dict[str, object]:
    return {"api_version": API_VERSION, "status": status, "documents": documents, "errors": errors}
