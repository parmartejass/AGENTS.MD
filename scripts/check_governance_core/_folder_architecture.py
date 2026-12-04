from __future__ import annotations

from pathlib import Path

from scripts.check_governance_core._declared_paths import (
    canonical_relative, resolve_declared_directory, resolve_declared_file,
)
from scripts.check_governance_core._documents import PROJECT_DOCS_ROOT, DocumentStore, MarkdownDocument
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._package_interface import PACKAGE_ENTRY, interface_errors


_ROOT_TOKEN = "governance-core-python-root:"
_EXCEPTION_TOKEN = "governance-core-python-package-exception:"
_LAUNCHER_TOKEN = "governance-core-root-launcher:"
# Project-owned path: each project's own architecture record declares its own Python roots.
_ROOT_OWNER = PROJECT_DOCS_ROOT / "architecture/architecture.md"


def _marker_values(document: MarkdownDocument, owner: Path, token: str, label: str) -> tuple[list[str], list[str]]:
    raw_values, raw_errors = document.markers(token)
    errors = [f"Invalid {label} marker in {owner}: {error}" for error in raw_errors]
    values: list[str] = []
    for value in raw_values:
        if canonical_relative(value) is None:
            errors.append(f"Invalid {label} in {owner}: {value!r}")
        elif value.casefold() in {seen.casefold() for seen in values}:
            errors.append(f"Duplicate {label} in {owner}: {value}")
        else:
            values.append(value)
    return values, errors


def _record_roots(record_root: Path, store: DocumentStore, *, require_root: bool
                  ) -> tuple[dict[str, Path], list[str], list[Path], list[str]]:
    """Resolve one architecture record's root, exception, and root-launcher markers against its own root."""

    owner = record_root / _ROOT_OWNER
    document, read_error = store.markdown(owner)
    if document is None:
        return {}, [], [], [read_error or ""]
    values, errors = _marker_values(document, owner, _ROOT_TOKEN, "governance-core Python root")
    exceptions, exception_errors = _marker_values(document, owner, _EXCEPTION_TOKEN, "governance-core packaged-folder exception")
    declared_launchers, launcher_errors = _marker_values(document, owner, _LAUNCHER_TOKEN, "governance-core root launcher")
    errors += exception_errors + launcher_errors
    launchers: list[Path] = []
    for value in declared_launchers:
        if "/" in value or not value.endswith(".py"):
            errors.append(f"Declared governance-core root launcher in {owner} must be a .py file directly in its root: {value}")
            continue
        candidate, error = resolve_declared_file(record_root, value)
        if candidate is None:
            errors.append(f"Declared governance-core root launcher {value!r} in {owner}: {error}")
        else:
            launchers.append(candidate)
    roots: dict[str, Path] = {}
    for value in values:
        candidate, error = resolve_declared_directory(record_root, value)
        if candidate is None:
            errors.append(f"Declared governance-core Python root {value!r} in {owner}: {error}")
        else:
            roots[value] = candidate
    if require_root and not roots:
        errors.append(f"{owner} must declare at least one governance-core-python-root marker")
    errors += [f"Declared governance-core packaged-folder exception in {owner} is not a declared Python root: {value}"
               for value in exceptions if value not in values]
    return roots, [value for value in exceptions if value in roots], launchers, errors


def _owner_declared_python_roots(repo_root: Path, governance_root: Path, store: DocumentStore
                                 ) -> tuple[tuple[Path, ...], frozenset[Path], frozenset[Path], list[str]]:
    """Merge the pack record (at least one root) with a differing host record (only the host's own roots)."""

    pack_roots, pack_exceptions, launchers, errors = _record_roots(governance_root, store, require_root=True)
    roots = list(pack_roots.values())
    exception_roots = {pack_roots[value] for value in pack_exceptions}
    if repo_root != governance_root:
        host_roots, host_exceptions, host_launchers, host_errors = _record_roots(repo_root, store, require_root=False)
        errors += host_errors
        launchers += host_launchers
        for value, candidate in host_roots.items():
            if candidate == governance_root or governance_root in candidate.parents:
                errors.append(f"Declared governance-core Python root {value!r} in {repo_root / _ROOT_OWNER} lies inside the "
                              f"governance root; its owner is {governance_root / _ROOT_OWNER}")
            else:
                roots.append(candidate)
        exception_roots.update(host_roots[value] for value in host_exceptions if host_roots[value] in roots)
    errors += ["Declared governance-core Python roots must not nest: "
               f"{inner.relative_to(repo_root).as_posix()!r} is inside {outer.relative_to(repo_root).as_posix()!r}"
               for inner in sorted(roots) for outer in sorted(roots) if outer in inner.parents]
    return tuple(roots), frozenset(exception_roots), frozenset(launchers), errors


def check_folder_architecture(repo_root: Path, governance_root: Path, store: DocumentStore,
                              inventory: RepositoryInventory, *, coding_policy_path: Path) -> tuple[list[str], list[str]]:
    """Validate native-package structure and interfaces below the Python roots declared by both records."""

    path, error = inventory.validate_file(coding_policy_path)
    policy, error = store.markdown(path) if path else (None, error)
    if policy is None:
        return [error or ""], []
    review_lines, policy_errors = policy.positive_integer_declaration("code_decomposition_review_lines", "Coding principles")
    if review_lines is None:
        return policy_errors, []
    files, inventory_error = inventory.python_files(repo_root)
    if inventory_error:
        return [inventory_error], []
    roots, exception_roots, launchers, errors = _owner_declared_python_roots(repo_root, governance_root, store)
    warnings = [f"Python source root is a declared packaged-folder exception; re-evaluate it through its owner record: "
                f"{root.relative_to(repo_root).as_posix()}" for root in sorted(exception_roots)]
    warnings += [f"Python root launcher is a declared packaged-folder exception; re-evaluate it through its owner record: "
                 f"{launcher.relative_to(repo_root).as_posix()}" for launcher in sorted(launchers)]
    import_bases = tuple(sorted({root.parent for root in roots}))
    entry_dirs = frozenset(path.parent for path in files if path.name == PACKAGE_ENTRY)
    python_dirs: set[Path] = set()
    for path in files:
        relative = path.relative_to(repo_root).as_posix()
        root = next((candidate for candidate in roots if candidate in path.parents), None)
        if roots and root is None and path not in launchers:
            record = governance_root if governance_root in path.parents else repo_root
            errors.append(f"Python file is outside the Python source roots declared in {record / _ROOT_OWNER}: {relative}")
        elif root is not None and root not in exception_roots and not any(
                part.startswith(".") or part == "__pycache__" for part in path.relative_to(root).parts):
            if path.parent == root:
                errors.append(f"Declared Python source root must contain packages, not be one: {relative}"
                              if path.name == PACKAGE_ENTRY else
                              f"Python module must live inside a package below its declared source root: {relative}")
            else:
                python_dirs.update(parent for parent in path.parents if root in parent.parents)
            errors += interface_errors(path, root, import_bases, relative, store, entry_dirs)
        text, read_error = store.read_text(path)
        if text is None:
            errors.append(read_error or "")
        elif len(text.splitlines()) > review_lines:
            warnings.append(f"Python file exceeds the {review_lines}-line decomposition review trigger: "
                            f"{relative} ({len(text.splitlines())} lines)")
    errors += ["Python package folder is missing its native public entrypoint: "
               f"{(directory / PACKAGE_ENTRY).relative_to(repo_root).as_posix()}"
               for directory in sorted(python_dirs - entry_dirs)]
    return list(dict.fromkeys(errors)), warnings
