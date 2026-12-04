from collections.abc import Mapping
from pathlib import Path

from scripts.check_governance_core._engine import _check_failure, _document_result, execute, resolve_documents_request


def _request_error(request, allowed):
    unknown = sorted(str(key) for key in request if key not in allowed)
    if unknown:
        return f"unsupported request key(s): {', '.join(unknown)}"
    for field in ("repo_root", "governance_root"):
        value = request.get(field)
        if value is not None and not isinstance(value, (str, Path)):
            return f"{field} must be a path string, Path, or null"
        if isinstance(value, (str, Path)) and not str(value).strip():
            return f"{field} must not be empty when provided"
    if "mode" in allowed and not isinstance(request.get("mode", "full"), str):
        return "mode must be a string"
    if "mode" in allowed and not isinstance(request.get("fail_on_safety_warnings", False), bool):
        return "fail_on_safety_warnings must be a boolean"
    return None


def _guarded(request, allowed, provider, failure, label):
    error = _request_error(request, allowed) if isinstance(request, Mapping) else "request must be a mapping"
    if error:
        return failure("FAILED_VALIDATION", [error])
    try:
        return provider(dict(request))
    except ValueError as exc:
        return failure("FAILED_VALIDATION", [str(exc)])
    except Exception as exc:
        return failure("FAILED", [f"internal {label} failure: {type(exc).__name__}: {exc}"])


def run_checks(request):
    return _guarded(request, {"repo_root", "governance_root", "mode", "fail_on_safety_warnings"}, execute, _check_failure,
                    "governance-check")


def resolve_documents(request):
    return _guarded(request, {"repo_root", "governance_root"}, resolve_documents_request,
                    lambda status, errors: _document_result(status, [], errors), "governance-document resolution")
