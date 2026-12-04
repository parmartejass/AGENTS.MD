from scripts.check_governance_core._declared_paths import canonical_relative, resolve_declared
from scripts.check_governance_core._documents import PROJECT_DOCS_ROOT
from scripts.check_governance_core._package_interface import PACKAGE_ENTRY, interface_errors


_ROOT_OWNER = PROJECT_DOCS_ROOT / "architecture/architecture.md"


def _marker_values(document, owner, token, label):
    raw_values, errors = document.markers(token)
    errors, values = [f"Invalid {label} marker in {owner}: {error}" for error in errors], []
    for value in raw_values:
        if canonical_relative(value) is None:
            errors.append(f"Invalid {label} in {owner}: {value!r}")
        elif value.casefold() in {seen.casefold() for seen in values}:
            errors.append(f"Duplicate {label} in {owner}: {value}")
        else:
            values.append(value)
    return values, errors


def _record_roots(record_root, store, require_root):
    owner = record_root / _ROOT_OWNER
    document, read_error = store.markdown(owner)
    if read_error:
        return {}, [], [], [read_error]
    values, errors = _marker_values(document, owner, "governance-core-python-root:", "governance-core Python root")
    exceptions, exception_errors = _marker_values(document, owner, "governance-core-python-package-exception:",
                                                  "governance-core packaged-folder exception")
    launcher_values, launcher_errors = _marker_values(document, owner, "governance-core-root-launcher:", "governance-core root launcher")
    errors += exception_errors + launcher_errors
    launchers, roots = [], {}
    for value in launcher_values:
        candidate, error = (None, None) if "/" in value or not value.endswith(".py") else resolve_declared(record_root, value)
        if candidate is None and error is None:
            errors.append(f"Declared governance-core root launcher in {owner} must be a .py file directly in its root: {value}")
        elif error:
            errors.append(f"Declared governance-core root launcher {value!r} in {owner}: {error}")
        else:
            launchers.append(candidate)
    for value in values:
        candidate, error = resolve_declared(record_root, value, True)
        if error:
            errors.append(f"Declared governance-core Python root {value!r} in {owner}: {error}")
        else:
            roots[value] = candidate
    if require_root and not roots:
        errors.append(f"{owner} must declare at least one governance-core-python-root marker")
    errors.extend(f"Declared governance-core packaged-folder exception in {owner} is not a declared Python root: {value}"
                  for value in exceptions if value not in values)
    return roots, [value for value in exceptions if value in roots], launchers, errors


def _owner_declared_python_roots(repo_root, governance_root, store):
    pack_roots, pack_exceptions, launchers, errors = _record_roots(governance_root, store, True)
    roots, exception_roots = list(pack_roots.values()), {pack_roots[value] for value in pack_exceptions}
    if repo_root != governance_root:
        host_roots, host_exceptions, host_launchers, host_errors = _record_roots(repo_root, store, False)
        errors += host_errors
        launchers += host_launchers
        for value, candidate in host_roots.items():
            if candidate == governance_root or governance_root in candidate.parents:
                errors.append(f"Declared governance-core Python root {value!r} in {repo_root / _ROOT_OWNER} lies inside the "
                              f"governance root; its owner is {governance_root / _ROOT_OWNER}")
            else:
                roots.append(candidate)
        exception_roots.update(host_roots[value] for value in host_exceptions if host_roots[value] in roots)
    errors.extend("Declared governance-core Python roots must not nest: "
                  f"{inner.relative_to(repo_root).as_posix()!r} is inside {outer.relative_to(repo_root).as_posix()!r}"
                  for inner in sorted(roots) for outer in sorted(roots) if outer in inner.parents)
    return tuple(roots), frozenset(exception_roots), frozenset(launchers), errors


def check_folder_architecture(repo_root, governance_root, store, inventory, *, coding_policy_path):
    policy, error = inventory.read(coding_policy_path, store.markdown)
    if error:
        return [error], []
    review_lines, errors = policy.positive_integer_declaration("code_decomposition_review_lines", "Coding principles")
    if errors:
        return errors, []
    files, inventory_error = inventory.python_files(repo_root)
    if inventory_error:
        return [inventory_error], []
    roots, exception_roots, launchers, errors = _owner_declared_python_roots(repo_root, governance_root, store)
    review = "is a declared packaged-folder exception; re-evaluate it through its owner record: "
    warnings = [f"Python source root {review}{root.relative_to(repo_root).as_posix()}" for root in sorted(exception_roots)]
    warnings += [f"Python root launcher {review}{launcher.relative_to(repo_root).as_posix()}" for launcher in sorted(launchers)]
    import_bases = tuple(sorted({root.parent for root in roots}))
    entry_dirs = frozenset(path.parent for path in files if path.name == PACKAGE_ENTRY)
    python_dirs, package_dirs = set(), set()
    for path in files:
        relative = path.relative_to(repo_root).as_posix()
        root = next((candidate for candidate in roots if candidate in path.parents), None)
        if roots and root is None and path not in launchers:
            record = governance_root if governance_root in path.parents else repo_root
            errors.append(f"Python file is outside the Python source roots declared in {record / _ROOT_OWNER}: {relative}")
        elif root is not None and root not in exception_roots and not any(
                part.startswith(".") or part == "__pycache__" for part in path.relative_to(root).parts):
            if path.parent == root and path.name == PACKAGE_ENTRY:
                errors.append(f"Declared Python source root must contain packages, not be one: {relative}")
            elif path.parent == root:
                errors.append(f"Python module must live inside a package below its declared source root: {relative}")
            else:
                if path.name == PACKAGE_ENTRY:
                    package_dirs.add(path.parent)
                current = path.parent
                while current != root and current not in python_dirs:
                    python_dirs.add(current)
                    current = current.parent
            errors.extend(interface_errors(path, root, import_bases, relative, store, entry_dirs))
        text, read_error = store.read_text(path)
        if read_error:
            errors.append(read_error)
        elif len(text.splitlines()) > review_lines:
            warnings.append(f"Python file exceeds the {review_lines}-line decomposition review trigger: "
                            f"{relative} ({len(text.splitlines())} lines)")
    errors.extend("Python package folder is missing its native public entrypoint: "
                  f"{(directory / PACKAGE_ENTRY).relative_to(repo_root).as_posix()}" for directory in sorted(python_dirs - package_dirs))
    return list(dict.fromkeys(errors)), warnings
