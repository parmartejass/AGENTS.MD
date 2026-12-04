from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from scripts.check_governance_core._engine import execute, resolve_documents_request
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
    if "mode" in allowed and not isinstance(request.get("mode", "full"), str):
        return "mode must be a string"
    if "mode" in allowed and not isinstance(request.get("fail_on_safety_warnings", False), bool):
        return "fail_on_safety_warnings must be a boolean"
    return None


def run_checks(request: Mapping[str, object]) -> dict[str, object]:
    """Run deterministic checks through the only supported programmatic boundary.

    Inputs and outputs are plain data; the caller's mapping is not mutated. Unsupported
    keys are rejected so extension remains an explicit public-contract change.
    """

    error = _request_error(request, _CHECK_REQUEST_KEYS)
    if error:
        return check_result("FAILED_VALIDATION", [error])
    try:
        return execute(dict(request))
    except ValueError as exc:
        return check_result("FAILED_VALIDATION", [str(exc)])
    except Exception as exc:  # public boundary converts crashes into explicit failure
        return check_result("FAILED", [f"internal governance-check failure: {type(exc).__name__}: {exc}"])


def resolve_documents(request: Mapping[str, object]) -> dict[str, object]:
    """Return the canonical router-owned governance research corpus.

    Accepts ``repo_root`` and ``governance_root``; returns ``api_version``, terminal
    ``status``, ``AGENTS.md`` and ``Orchestration.md`` followed by the ordered terminal
    Markdown leaves reachable from ``docs/agents/agents_index.md``, and ``errors``.
    Invalid, aliased, escaped, missing, cyclic, or duplicate topology returns an empty
    document list and explicit failure.
    """

    error = _request_error(request, _DOCUMENT_REQUEST_KEYS)
    if error:
        return document_result("FAILED_VALIDATION", [], [error])
    try:
        return resolve_documents_request(dict(request))
    except ValueError as exc:
        return document_result("FAILED_VALIDATION", [], [str(exc)])
    except Exception as exc:  # public boundary converts crashes into explicit failure
        return document_result("FAILED", [], [f"internal governance-document resolution failure: {type(exc).__name__}: {exc}"])
