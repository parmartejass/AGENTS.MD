import re

from scripts.check_governance_core._declared_paths import canonical_relative
from scripts.check_governance_core._documents import (
    AGENTS_DOCS_ROOT, CONSTITUTION_PATH, DOCS_ROOT, PROJECT_DOCS_ROOT, SKILL_FILENAME, declared_doc_types, frontmatter,
    primary_leaf_filename, router_filename, router_targets)


_LAUNCHER_REFERENCE = re.compile(rf"(?<![\w-])-m[ \t]+{re.escape(__package__)}(?!\w|\.\w)")
DOCS_POLICY_PATH = AGENTS_DOCS_ROOT / "governance/documentation/documentation.md"


def _policy_document(governance_root, store, inventory):
    document, error = inventory.read(governance_root / DOCS_POLICY_PATH, store.markdown)
    return document, [error] if error else []


def _documentation_line_limit(document):
    return document.positive_integer_declaration("documentation_line_limit", "Docs policy")


def _physical_lines(text):
    return text.count("\n") + int(bool(text) and not text.endswith("\n"))


def _router(store, path):
    document, read_error = store.markdown(path)
    if read_error:
        return [], [read_error]
    targets, errors = router_targets(document)
    return targets, [f"{path}: {error}" for error in errors]


def check_docs(repo_root, governance_root, store, inventory):
    docs_root = repo_root / DOCS_ROOT
    if not docs_root.is_dir():
        return [f"Missing required docs directory: {docs_root}"], []
    markdown_files, markdown_error = inventory.markdown_files(repo_root)
    if markdown_error:
        return [markdown_error], []
    policy, errors = _policy_document(governance_root, store, inventory)
    allowed_doc_types = declared_doc_types(policy.text if policy else "")
    if not allowed_doc_types:
        errors.append("Docs policy does not declare one consistent doc_type domain")
    limit, limit_errors = _documentation_line_limit(policy) if policy else (None, [])
    errors.extend(limit_errors)
    for path in markdown_files:
        text, read_error = store.read_text(path)
        if read_error:
            errors.append(read_error)
        elif limit is not None and _physical_lines(text) > limit:
            errors.append(f"{path}: documentation exceeds owner-declared {limit}-line limit ({_physical_lines(text)} physical lines)")
    entries, inventory_error = inventory.tree_entries(docs_root)
    if inventory_error:
        return [inventory_error, *errors], []
    children = {}
    for entry in entries:
        children.setdefault(entry.path.parent, []).append(entry)
    for directory in [docs_root, *(entry.path for entry in entries if entry.is_directory)]:
        router_name = router_filename(directory.name)
        router_path = directory / router_name
        targets, route_errors = _router(store, router_path)
        errors.extend(route_errors)
        if route_errors and not router_path.is_file():
            continue
        direct = [entry for entry in children.get(directory, ()) if entry.path.name != router_name and not entry.path.name.startswith(".")]
        leaves = {entry.path.name for entry in direct
                  if not entry.is_directory and entry.path.suffix.lower() == ".md" and entry.path.name != SKILL_FILENAME}
        if leaves and primary_leaf_filename(directory.name) not in leaves:
            errors.append(f"{directory}: missing canonical public leaf {primary_leaf_filename(directory.name)!r}")
        allowed = set()
        for child in direct:
            name = child.path.name
            accepted = {name, f"{name}/{router_filename(name)}"} if child.is_directory else {name}
            if not accepted.intersection(targets):
                errors.append(f"{router_path}: missing route for direct child {name!r}")
            allowed |= accepted
        errors.extend(f"{router_path}: route target is not a direct child contract: {target}" for target in targets if target not in allowed)
    for path in (entry.path for entry in entries if not entry.is_directory and entry.path.suffix.lower() == ".md"):
        if path.name in {router_filename(path.parent.name), SKILL_FILENAME}:
            continue
        text, read_error = store.read_text(path)
        if read_error:
            errors.append(read_error)
            continue
        header = frontmatter(text)
        errors.extend(f"{path}: missing non-empty frontmatter field {field}"
                      for field in ("doc_type", "ssot_owner", "update_trigger") if not header.get(field))
        if header.get("doc_type") and header["doc_type"] not in allowed_doc_types:
            errors.append(f"{path}: unsupported doc_type {header['doc_type']!r}")
    return errors, []


def _required_project_paths(policy):
    section = policy.section("Required project-doc branches", level=2)
    if section is None:
        return (), ["Docs policy must declare exactly one Required project-doc branches section"]
    branches, errors = [], []
    for _number, line in section.operative_lines:
        if not line.strip():
            continue
        match = re.fullmatch(r"- `([^`]+/)`: .+", line)
        value = match.group(1)[:-1] if match else ""
        declared = canonical_relative(value)
        if declared is None or len(declared.parts) != 1:
            errors.append(f"Docs policy has invalid required project branch: {line!r}")
        elif value.casefold() in {branch.casefold() for branch in branches}:
            errors.append(f"Docs policy has duplicate required project branch: {value}")
        else:
            branches.append(value)
    if not branches:
        errors.append("Docs policy must declare at least one required project branch")
    paths = [(PROJECT_DOCS_ROOT / router_filename(PROJECT_DOCS_ROOT.name)).as_posix()]
    for branch in branches:
        paths += [(PROJECT_DOCS_ROOT / branch / name).as_posix() for name in (router_filename(branch), primary_leaf_filename(branch))]
    return (() if errors else tuple(paths)), errors


def check_project_docs(repo_root, governance_root, store, inventory):
    docs_root = repo_root / DOCS_ROOT
    markdown_error = inventory.markdown_files(docs_root)[1]
    if markdown_error:
        return [markdown_error]
    policy, errors = _policy_document(governance_root, store, inventory)
    if errors:
        return errors
    required, errors = _required_project_paths(policy)
    for relative in required:
        if error := inventory.validate_file(repo_root / relative)[1]:
            errors.append(f"Missing or invalid required project doc: {relative}: {error}")
    readme, error = inventory.read(repo_root / "README.md", store.read_text)
    if error:
        errors.append(error)
    else:
        for reference in (CONSTITUTION_PATH, (PROJECT_DOCS_ROOT / router_filename(PROJECT_DOCS_ROOT.name)).as_posix()):
            if reference.casefold() not in readme.casefold():
                errors.append(f"README.md must reference {reference}")
        if _LAUNCHER_REFERENCE.search(readme) is None:
            errors.append(f"README.md must reference the governance-core launcher: -m {__package__}")
        if "## Checks" not in readme:
            errors.append("README.md must contain a Checks section")
    project_root = repo_root / PROJECT_DOCS_ROOT
    project_router = project_root / router_filename(project_root.name)
    project_targets, route_errors = _router(store, project_router)
    errors.extend(route_errors)
    if not project_root.is_dir():
        return errors
    tree, inventory_error = inventory.tree_entries(docs_root)
    if inventory_error:
        return [*errors, inventory_error]
    entries = [entry for entry in tree if project_root in entry.path.parents]
    for branch in (entry.path for entry in entries if entry.is_directory and entry.path.parent == project_root):
        branch_router_name = router_filename(branch.name)
        if f"{branch.name}/{branch_router_name}" not in project_targets:
            errors.append(f"{project_router}: missing branch route {branch.name}/{branch_router_name}")
        branch_router = branch / branch_router_name
        targets, branch_errors = _router(store, branch_router)
        errors.extend(branch_errors)
        if branch_errors:
            continue
        for entry in entries:
            if (not entry.is_directory and entry.path.parent == branch and entry.path.suffix.lower() == ".md"
                    and entry.path.name != branch_router_name and entry.path.name not in targets):
                errors.append(f"{branch_router}: orphan project doc {entry.path.name}")
        errors.extend(f"{branch_router}: route target does not exist: {target}"
                      for target in targets if target.lower().endswith(".md") and not (branch / target).is_file())
    return errors
