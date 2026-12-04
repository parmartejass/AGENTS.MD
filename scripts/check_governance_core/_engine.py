from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from scripts.check_governance_core._docs_checks import check_docs, check_project_docs
from scripts.check_governance_core._documents import AGENTS_DOCS_ROOT, DOCS_ROOT, DocumentStore, routed_markdown_corpus
from scripts.check_governance_core._folder_architecture import check_folder_architecture
from scripts.check_governance_core._governance_checks import (
    ROOT_AUTHORITIES, FoundationContract, check_governance, governance_contract_errors, resolve_foundations)
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._manifest import validate_manifest
from scripts.check_governance_core._python_safety import check_python_safety
from scripts.check_governance_core._repository_checks import check_repository
from scripts.check_governance_core._results import check_result, document_result


# The package lives at <governance root>/<declared source root>/<package>; the import root is the governance root.
DEFAULT_GOVERNANCE_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class CheckContext:
    repo_root: Path
    governance_root: Path
    store: DocumentStore
    inventory: RepositoryInventory
    contract_errors: tuple[str, ...]
    foundations: FoundationContract
    strict_safety: bool


Check = Callable[[CheckContext], tuple[list[str], list[str]]]


def _after_foundations(check: Check) -> Check:
    """Checks that consume foundation owners report the foundation failure instead of guessing an owner."""

    return lambda c: (list(c.foundations.errors), []) if c.foundations.errors else check(c)


CHECK_REGISTRY: tuple[tuple[str, Check], ...] = (
    ("governance", lambda c: (check_governance(
        c.governance_root, c.store, c.inventory, c.contract_errors, c.foundations), [])),
    ("manifest", _after_foundations(lambda c: (validate_manifest(
        c.governance_root, c.store, c.inventory, tuple(c.foundations.roles.values())), []))),
    ("docs", lambda c: check_docs(c.repo_root, c.governance_root, c.store, c.inventory)),
    ("project_docs", lambda c: (check_project_docs(c.repo_root, c.governance_root, c.store, c.inventory), [])),
    ("repository", lambda c: (check_repository(
        c.repo_root, c.inventory, enforce_tracked_ignored=c.repo_root == c.governance_root), [])),
    ("folder_architecture", _after_foundations(lambda c: check_folder_architecture(
        c.repo_root, c.governance_root, c.store, c.inventory,
        coding_policy_path=c.governance_root / c.foundations.roles["coding_principles"]))),
    ("python_safety", lambda c: check_python_safety(c.repo_root, c.inventory, c.store, fail_on_warnings=c.strict_safety)),
)
MODE_CHECKS = {"full": tuple(check_id for check_id, _check in CHECK_REGISTRY), "docs": ("docs",),
               "project_docs": ("project_docs",)}


def _resolve_roots(request: dict[str, object]) -> tuple[Path, Path, RepositoryInventory]:
    governance_value, repo_value = request.get("governance_root"), request.get("repo_root")
    governance_request = Path(str(governance_value)).expanduser() if governance_value else DEFAULT_GOVERNANCE_ROOT
    if repo_value is None and governance_request.name == ".governance":
        raise ValueError("repo_root is required for a vendored .governance checkout")
    inventory = RepositoryInventory(Path(str(repo_value)).expanduser() if repo_value else governance_request)
    if inventory.root_error:
        raise ValueError(inventory.root_error)
    governance_root, error = inventory.resolve_scan_root(governance_request)
    if error:
        raise ValueError(f"governance_root validation failed: {error}")
    assert inventory.repository_root is not None and governance_root is not None
    return inventory.repository_root, governance_root, inventory


def execute(request: dict[str, object]) -> dict[str, object]:
    repo_root, governance_root, inventory = _resolve_roots(request)
    store = DocumentStore()
    selected = MODE_CHECKS[str(request.get("mode", "full"))]
    inventory.tree_entries(repo_root if "docs" in selected else repo_root / DOCS_ROOT)  # one shared snapshot
    full = "governance" in selected
    contract_errors = governance_contract_errors(governance_root, store, inventory) if full else ()
    foundations = resolve_foundations(governance_root, store, inventory, contract_errors) if full else FoundationContract({}, ())
    context = CheckContext(repo_root, governance_root, store, inventory, contract_errors, foundations,
                           bool(request.get("fail_on_safety_warnings", False)))
    records: list[dict[str, object]] = []
    for check_id, check in CHECK_REGISTRY:
        if check_id not in selected:
            continue
        try:
            errors, warnings = check(context)
        except Exception as exc:  # one failing handler reports explicitly; the rest still run
            errors, warnings = [f"{check_id} check failed unexpectedly: {type(exc).__name__}: {exc}"], []
        records.append({"id": check_id, "status": "FAILED" if errors else "PASSED", "errors": errors, "warnings": warnings})
    errors = [error for record in records for error in record["errors"]]
    warnings = [warning for record in records for warning in record["warnings"]]
    return check_result("FAILED" if errors else "PASSED", errors, records, warnings,
                        repo_root=str(repo_root), governance_root=str(governance_root))


def resolve_documents_request(request: dict[str, object]) -> dict[str, object]:
    _repo_root, governance_root, inventory = _resolve_roots(request)
    store = DocumentStore()
    contract_errors = governance_contract_errors(governance_root, store, inventory)
    if contract_errors:
        return document_result("FAILED", [], list(contract_errors))
    markdown, error = inventory.files(governance_root / AGENTS_DOCS_ROOT, ".md")
    if error:
        return document_result("FAILED", [], [error])
    reserved = tuple(governance_root / value for value in ROOT_AUTHORITIES)
    leaves, errors = routed_markdown_corpus(governance_root, store, markdown, reserved_paths=reserved)
    if errors:
        return document_result("FAILED", [], errors)
    return document_result("PASSED", [*ROOT_AUTHORITIES, *leaves], [])
