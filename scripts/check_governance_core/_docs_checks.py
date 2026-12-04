import re
from pathlib import Path

from scripts.check_governance_core._documents import (AGENTS_DOCS_ROOT, CONSTITUTION_PATH, DOCS_ROOT, PROJECT_DOCS_ROOT,
    SKILL_FILENAME, DocumentStore, MarkdownDocument, declared_doc_types, frontmatter, primary_leaf_filename,
    router_filename, router_targets)
from scripts.check_governance_core._inventory import RepositoryInventory, canonical_relative


# README guidance must name this package's runnable module launcher; deriving the name
# from the import identity keeps a second hardcoded package name out of the rule.
_LAUNCHER_REFERENCE = re.compile(rf"(?<![\w-])-m[ \t]+{re.escape(__package__)}(?!\w|\.\w)")
# Narrow docs modes resolve the docs-policy owner without the foundation declaration (architecture record).
DOCS_POLICY_PATH = AGENTS_DOCS_ROOT / "governance/documentation/documentation.md"


def _physical_lines(text: str) -> int:
    return text.count("\n") + int(bool(text) and not text.endswith("\n"))


def _router(store: DocumentStore, path: Path) -> tuple[list[str], list[str]]:
    document, read_error = store.markdown(path)
    if document is None:
        return [], [read_error or ""]
    targets, errors = router_targets(document)
    return targets, [f"{path}: {error}" for error in errors]


def _tree_router_errors(store: DocumentStore, entries: tuple, root: Path) -> list[str]:
    errors: list[str] = []
    by_parent: dict[Path, list] = {}
    for entry in entries:
        by_parent.setdefault(entry.path.parent, []).append(entry)
    for directory in [root, *(entry.path for entry in entries if entry.is_directory and root in entry.path.parents)]:
        router_name = router_filename(directory.name)
        router_path = directory / router_name
        targets, route_errors = _router(store, router_path)
        errors.extend(route_errors)
        if route_errors and not router_path.is_file():
            continue
        children = [entry for entry in by_parent.get(directory, ())
                    if entry.path.name != router_name and not entry.path.name.startswith(".")]
        contracts = {entry.path.name: {entry.path.name, f"{entry.path.name}/{router_filename(entry.path.name)}"}
                     if entry.is_directory else {entry.path.name} for entry in children}
        leaves = {entry.path.name for entry in children if not entry.is_directory
                  and entry.path.suffix.lower() == ".md" and entry.path.name != SKILL_FILENAME}
        expected = primary_leaf_filename(directory.name)
        if leaves and expected not in leaves:
            errors.append(f"{directory}: missing canonical public leaf {expected!r}")
        errors += [f"{router_path}: missing route for direct child {name!r}"
                   for name, accepted in contracts.items() if not accepted & set(targets)]
        allowed = set().union(*contracts.values())
        errors += [f"{router_path}: route target is not a direct child contract: {target}"
                   for target in targets if target not in allowed]
    return errors


def check_docs(
    repo_root: Path,
    governance_root: Path,
    store: DocumentStore,
    inventory: RepositoryInventory,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    docs_root = repo_root / DOCS_ROOT
    if not docs_root.is_dir():
        return [f"Missing required docs directory: {docs_root}"], []
    markdown_files, markdown_error = inventory.files(repo_root, ".md")
    if markdown_error:
        return [markdown_error], []
    policy, policy_error = inventory.read_markdown(store, governance_root / DOCS_POLICY_PATH)
    if policy is None:
        errors.append(policy_error or "")
    allowed_doc_types = declared_doc_types(policy.text if policy else "")
    if not allowed_doc_types:
        errors.append("Docs policy does not declare one consistent doc_type domain")
    limit, limit_errors = policy.positive_integer_declaration("documentation_line_limit", "Docs policy") if policy else (None, [])
    errors.extend(limit_errors)
    for path in markdown_files:
        text, read_error = store.read_text(path)
        if read_error:
            errors.append(read_error)
        elif text is not None and limit is not None and _physical_lines(text) > limit:
            errors.append(f"{path}: documentation exceeds owner-declared {limit}-line limit ({_physical_lines(text)} physical lines)")

    entries, inventory_error = inventory.tree_entries(docs_root)
    if inventory_error:
        return [inventory_error, *errors], []
    errors += _tree_router_errors(store, entries, docs_root)

    for path in (entry.path for entry in entries if not entry.is_directory and entry.path.suffix.lower() == ".md"):
        if path.name in {router_filename(path.parent.name), SKILL_FILENAME}:
            continue
        text, read_error = store.read_text(path)
        if read_error:
            errors.append(read_error)
            continue
        header = frontmatter(text or "")
        for field in ("doc_type", "ssot_owner", "update_trigger"):
            if not header.get(field):
                errors.append(f"{path}: missing non-empty frontmatter field {field}")
        if header.get("doc_type") and header["doc_type"] not in allowed_doc_types:
            errors.append(f"{path}: unsupported doc_type {header['doc_type']!r}")
    return errors, []


def _required_project_paths(policy: MarkdownDocument) -> tuple[tuple[str, ...], list[str]]:
    section = policy.section("Required project-doc branches", level=2)
    if section is None:
        return (), ["Docs policy must declare exactly one Required project-doc branches section"]
    branches: dict[str, str] = {}
    errors: list[str] = []
    for _number, line in section.operative_lines:
        if not line.strip():
            continue
        match = re.fullmatch(r"- `([^`]+/)`: .+", line)
        value = match.group(1)[:-1] if match else ""
        declared = canonical_relative(value)
        if declared is None or len(declared.parts) != 1:
            errors.append(f"Docs policy has invalid required project branch: {line!r}")
        elif value.casefold() in branches:
            errors.append(f"Docs policy has duplicate required project branch: {value}")
        else:
            branches[value.casefold()] = value
    if not branches:
        errors.append("Docs policy must declare at least one required project branch")
    project = PROJECT_DOCS_ROOT
    paths = [(project / router_filename(project.name)).as_posix()]
    for branch in branches.values():
        paths.extend((project / branch / name).as_posix() for name in (router_filename(branch), primary_leaf_filename(branch)))
    return (() if errors else tuple(paths)), errors


def check_project_docs(
    repo_root: Path,
    governance_root: Path,
    store: DocumentStore,
    inventory: RepositoryInventory,
) -> list[str]:
    errors: list[str] = []
    docs_root = repo_root / DOCS_ROOT
    _markdown_files, markdown_error = inventory.files(docs_root, ".md")
    if markdown_error:
        return [markdown_error]
    policy, policy_error = inventory.read_markdown(store, governance_root / DOCS_POLICY_PATH)
    if policy is None:
        return [policy_error or ""]
    required, declaration_errors = _required_project_paths(policy)
    errors.extend(declaration_errors)
    for relative in required:
        _path, error = inventory.validate_file(repo_root / relative)
        if error:
            errors.append(f"Missing or invalid required project doc: {relative}: {error}")

    readme, readme_error = inventory.read_text(store, repo_root / "README.md")
    if readme is None:
        errors.append(readme_error or "")
    else:
        for reference in (CONSTITUTION_PATH, (PROJECT_DOCS_ROOT / router_filename(PROJECT_DOCS_ROOT.name)).as_posix()):
            if reference.casefold() not in readme.casefold():
                errors.append(f"README.md must reference {reference}")
        if _LAUNCHER_REFERENCE.search(readme) is None:
            errors.append(f"README.md must reference the governance-core launcher: -m {__package__}")
        if "## Checks" not in readme:
            errors.append("README.md must contain a Checks section")

    if (repo_root / PROJECT_DOCS_ROOT).is_dir():  # the docs snapshot is cached and valid once the Markdown inventory passed
        errors += _tree_router_errors(store, inventory.tree_entries(docs_root)[0], repo_root / PROJECT_DOCS_ROOT)
    return errors
