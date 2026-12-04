from collections.abc import Mapping
from pathlib import Path

from scripts.check_governance_core._engine import MODE_CHECKS, execute, resolve_documents_request
from scripts.check_governance_core._results import check_result, document_result


_CHECK_REQUEST_KEYS = frozenset({"repo_root", "governance_root", "mode", "fail_on_safety_warnings"})
_DOCUMENT_REQUEST_KEYS = frozenset({"repo_root", "governance_root"})


def _request_error(request: object, allowed: frozenset[str]) -> str | None:
    if not isinstance(request, Mapping):
        return "request must be a mapping"
    unknown = sorted(str(key) for key in request if key not in allowed)
    if unknown:
        return f"unsupported request key(s): {', '.join(unknown)}"
    for field in ("repo_root", "governance_root"):
        value = request.get(field)
        if value is not None and not isinstance(value, (str, Path)):
            return f"{field} must be a path string, Path, or null"
        if field in request and isinstance(value, (str, Path)) and not str(value).strip():
            return f"{field} must not be empty when provided"
    if "mode" not in allowed:
        return None
    mode = request.get("mode", "full")
    if not isinstance(mode, str):
        return "mode must be a string"
    if not isinstance(request.get("fail_on_safety_warnings", False), bool):
        return "fail_on_safety_warnings must be a boolean"
    if mode not in MODE_CHECKS:
        return f"mode must be one of {', '.join(MODE_CHECKS)}"
    if request.get("fail_on_safety_warnings") and mode != "full":
        return "fail_on_safety_warnings is valid only in full mode"
    return None


def _guarded(request: object, allowed: frozenset[str], run, failure, label: str) -> dict[str, object]:
    error = _request_error(request, allowed)
    if error:
        return failure("FAILED_VALIDATION", [error])
    try:
        return run(dict(request))
    except ValueError as exc:
        return failure("FAILED_VALIDATION", [str(exc)])
    except Exception as exc:  # public boundary converts crashes into explicit failure
        return failure("FAILED", [f"internal {label} failure: {type(exc).__name__}: {exc}"])


def run_checks(request: Mapping[str, object]) -> dict[str, object]:
    """Unsupported keys are rejected so extension remains an explicit public-contract change."""

    return _guarded(request, _CHECK_REQUEST_KEYS, lambda value: execute(value), check_result, "governance-check")


def resolve_documents(request: Mapping[str, object]) -> dict[str, object]:
    return _guarded(request, _DOCUMENT_REQUEST_KEYS, lambda value: resolve_documents_request(value),
                    lambda status, errors: document_result(status, [], errors), "governance-document resolution")
