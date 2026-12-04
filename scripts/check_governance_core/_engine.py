from pathlib import Path
from types import SimpleNamespace

from scripts.check_governance_core import _git_capture
from scripts.check_governance_core._docs_checks import check_docs, check_project_docs
from scripts.check_governance_core._documents import AGENTS_DOCS_ROOT, DOCS_ROOT, DocumentStore, routed_markdown_corpus
from scripts.check_governance_core._folder_architecture import check_folder_architecture
from scripts.check_governance_core._governance_checks import check_governance, resolve_foundations, resolve_governance_contract
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._manifest import validate_manifest
from scripts.check_governance_core._python_safety import check_python_safety
from scripts.check_governance_core._repository_checks import check_repository


DEFAULT_GOVERNANCE_ROOT = Path(__file__).resolve().parents[2]
API_VERSION = 1


def _check_failure(status, errors):
    lists = {key: [] for key in ("checks", "planned", "eligible", "executed", "skipped", "failed")}
    return {"api_version": API_VERSION, "status": status, **lists, "errors": errors, "warnings": []}


def _document_result(status, documents, errors):
    return {"api_version": API_VERSION, "status": status, "documents": documents, "errors": errors}


def _manifest(c):
    if c.foundations.errors:
        return list(c.foundations.errors), []
    return validate_manifest(c.governance_root, c.store, c.inventory, c.foundations.authorities)[1], []


def _folder_architecture(c):
    if c.foundations.errors:
        return list(c.foundations.errors), []
    return check_folder_architecture(c.repo_root, c.governance_root, c.store, c.inventory,
                                     coding_policy_path=c.governance_root / c.foundations.path_for("coding_principles"))


CHECK_REGISTRY = (
    ("governance", lambda c: (check_governance(c.governance_root, c.contract, c.store, c.inventory, c.foundations), [])),
    ("manifest", _manifest),
    ("docs", lambda c: check_docs(c.repo_root, c.governance_root, c.store, c.inventory)),
    ("project_docs", lambda c: (check_project_docs(c.repo_root, c.governance_root, c.store, c.inventory), [])),
    ("repository", lambda c: (check_repository(c.repo_root, c.store, c.inventory,
                                               enforce_tracked_ignored=c.repo_root == c.governance_root), [])),
    ("folder_architecture", _folder_architecture),
    ("python_safety", lambda c: check_python_safety(c.repo_root, c.inventory, c.store, fail_on_warnings=c.strict_safety,
                                                     reviewed_popen_paths=frozenset({Path(_git_capture.__file__).resolve()}))),
)
MODE_CHECKS = {"full": tuple(check_id for check_id, _check in CHECK_REGISTRY), "docs": ("docs",), "project_docs": ("project_docs",)}


def _resolve_roots(request):
    governance_value, repo_value = request.get("governance_root"), request.get("repo_root")
    governance_request = Path(str(governance_value)).expanduser() if governance_value else DEFAULT_GOVERNANCE_ROOT
    repo_request = Path(str(repo_value)).expanduser() if repo_value else governance_request
    if repo_value is None and governance_request.name == ".governance":
        raise ValueError("repo_root is required for a vendored .governance checkout")
    inventory = RepositoryInventory(repo_request)
    if inventory.root_error:
        raise ValueError(inventory.root_error)
    governance_root, governance_error = inventory.resolve_scan_root(governance_request)
    if governance_error:
        raise ValueError(f"governance_root validation failed: {governance_error}")
    return inventory.repository_root, governance_root, inventory


def execute(request):
    mode = request.get("mode", "full")
    if mode not in MODE_CHECKS:
        raise ValueError(f"mode must be one of {', '.join(MODE_CHECKS)}")
    if request.get("fail_on_safety_warnings") and mode != "full":
        raise ValueError("fail_on_safety_warnings is valid only in full mode")
    repo_root, governance_root, inventory = _resolve_roots(request)
    store, selected = DocumentStore(), MODE_CHECKS[mode]
    inventory.tree_entries(repo_root if "docs" in selected else repo_root / DOCS_ROOT)
    contract = resolve_governance_contract(governance_root, store, inventory) if "governance" in selected else None
    context = SimpleNamespace(repo_root=repo_root, governance_root=governance_root, store=store, inventory=inventory,
                              contract=contract, foundations=contract and resolve_foundations(governance_root, store, inventory, contract),
                              strict_safety=bool(request.get("fail_on_safety_warnings", False)))
    records, errors, warnings = [], [], []
    for check_id, check in CHECK_REGISTRY:
        if check_id in selected:
            try:
                check_errors, check_warnings = check(context)
            except Exception as exc:
                check_errors, check_warnings = [f"{check_id} check failed unexpectedly: {type(exc).__name__}: {exc}"], []
            records.append({"id": check_id, "status": "FAILED" if check_errors else "PASSED", "errors": check_errors,
                            "warnings": check_warnings})
            errors.extend(check_errors)
            warnings.extend(check_warnings)
    planned = [record["id"] for record in records]
    return {"api_version": API_VERSION, "status": "FAILED" if errors else "PASSED", "repo_root": str(repo_root),
            "governance_root": str(governance_root), "checks": records, "planned": planned, "eligible": planned,
            "executed": [record["id"] for record in records if record["status"] == "PASSED"], "skipped": [],
            "failed": [record["id"] for record in records if record["status"] == "FAILED"], "errors": errors, "warnings": warnings}


def resolve_documents_request(request):
    _repo_root, governance_root, inventory = _resolve_roots(request)
    store = DocumentStore()
    contract = resolve_governance_contract(governance_root, store, inventory)
    if contract.errors:
        return _document_result("FAILED", [], list(contract.errors))
    markdown, markdown_error = inventory.markdown_files(governance_root / AGENTS_DOCS_ROOT)
    if markdown_error:
        return _document_result("FAILED", [], [markdown_error])
    leaves, errors = routed_markdown_corpus(governance_root, store, markdown,
                                            reserved_paths=tuple(governance_root / value for value in contract.root_authorities))
    return _document_result("FAILED", [], errors) if errors else _document_result("PASSED", [*contract.root_authorities, *leaves], [])
