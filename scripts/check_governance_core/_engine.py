from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from scripts.check_governance_core._docs_checks import check_docs, check_project_docs
from scripts.check_governance_core._documents import AGENTS_DOCS_ROOT, DOCS_ROOT, DocumentStore, routed_markdown_corpus
from scripts.check_governance_core._folder_architecture import check_folder_architecture
from scripts.check_governance_core._governance_checks import (
    FoundationContract, GovernanceContract, check_governance, resolve_foundations, resolve_governance_contract,
)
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
    contract: GovernanceContract | None
    foundations: FoundationContract | None
    strict_safety: bool


Check = Callable[[CheckContext], tuple[list[str], list[str]]]


def _governance(c: CheckContext) -> tuple[list[str], list[str]]:
    assert c.contract is not None and c.foundations is not None
    return check_governance(c.governance_root, c.contract, c.store, c.inventory, c.foundations), []


def _manifest(c: CheckContext) -> tuple[list[str], list[str]]:
    assert c.foundations is not None
    if c.foundations.errors:
        return list(c.foundations.errors), []
    return validate_manifest(c.governance_root, c.store, c.inventory, c.foundations.authorities)[1], []


def _folder_architecture(c: CheckContext) -> tuple[list[str], list[str]]:
    assert c.foundations is not None
    if c.foundations.errors:
        return list(c.foundations.errors), []
    policy = c.governance_root / c.foundations.path_for("coding_principles")
    return check_folder_architecture(c.repo_root, c.governance_root, c.store, c.inventory, coding_policy_path=policy)


CHECK_REGISTRY: tuple[tuple[str, Check], ...] = (
    ("governance", _governance),
    ("manifest", _manifest),
    ("docs", lambda c: check_docs(c.repo_root, c.governance_root, c.store, c.inventory)),
    ("project_docs", lambda c: (check_project_docs(c.repo_root, c.governance_root, c.store, c.inventory), [])),
    ("repository", lambda c: (check_repository(
        c.repo_root, c.store, c.inventory, enforce_tracked_ignored=c.repo_root == c.governance_root), [])),
    ("folder_architecture", _folder_architecture),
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
    mode = str(request.get("mode", "full"))
    if mode not in MODE_CHECKS:
        raise ValueError(f"mode must be one of {', '.join(MODE_CHECKS)}")
    if request.get("fail_on_safety_warnings") and mode != "full":
        raise ValueError("fail_on_safety_warnings is valid only in full mode")
    repo_root, governance_root, inventory = _resolve_roots(request)
    store = DocumentStore()
    selected = MODE_CHECKS[mode]
    inventory.tree_entries(repo_root if "docs" in selected else repo_root / DOCS_ROOT)  # one shared snapshot
    contract = resolve_governance_contract(governance_root, store, inventory) if "governance" in selected else None
    context = CheckContext(
        repo_root, governance_root, store, inventory, contract,
        resolve_foundations(governance_root, store, inventory, contract) if contract else None,
        bool(request.get("fail_on_safety_warnings", False)),
    )
    records: list[dict[str, object]] = []
    for check_id, check in CHECK_REGISTRY:
        if check_id not in selected:
            continue
        try:
            errors, warnings = check(context)
        except Exception as exc:  # one failing handler reports explicitly; the rest still run
            errors, warnings = [f"{check_id} check failed unexpectedly: {type(exc).__name__}: {exc}"], []
        records.append({"id": check_id, "status": "FAILED" if errors else "PASSED", "errors": errors, "warnings": warnings})
    errors = [error for record in records for error in record["errors"]]  # type: ignore[union-attr]
    warnings = [warning for record in records for warning in record["warnings"]]  # type: ignore[union-attr]
    return check_result("FAILED" if errors else "PASSED", errors, records, warnings,
                        repo_root=str(repo_root), governance_root=str(governance_root))


def resolve_documents_request(request: dict[str, object]) -> dict[str, object]:
    """Resolve the complete canonical governance-document router topology."""

    _repo_root, governance_root, inventory = _resolve_roots(request)
    store = DocumentStore()
    contract = resolve_governance_contract(governance_root, store, inventory)
    if contract.errors:
        return document_result("FAILED", [], list(contract.errors))
    markdown, error = inventory.markdown_files(governance_root / AGENTS_DOCS_ROOT)
    if error:
        return document_result("FAILED", [], [error])
    reserved = tuple(governance_root / value for value in contract.root_authorities)
    leaves, errors = routed_markdown_corpus(governance_root, store, markdown, reserved_paths=reserved)
    if errors:
        return document_result("FAILED", [], errors)
    return document_result("PASSED", [*contract.root_authorities, *leaves], [])
