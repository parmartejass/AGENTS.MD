
API_VERSION = 1


def check_result(status, errors, checks=None, warnings=None, **roots):
    records = checks or []
    ids = lambda *statuses: [str(record["id"]) for record in records if not statuses or record["status"] in statuses]
    planned = ids()
    return {"api_version": API_VERSION, "status": status, **roots, "checks": records, "planned": planned, "eligible": planned,
            "executed": ids("PASSED"), "skipped": [], "failed": ids("FAILED"),
            "errors": errors, "warnings": warnings or []}


def document_result(status, documents, errors):
    return {"api_version": API_VERSION, "status": status, "documents": documents, "errors": errors}
