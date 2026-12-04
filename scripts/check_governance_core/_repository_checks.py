import re
from pathlib import Path

from scripts.check_governance_core._documents import DOCS_ROOT, DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory


_GENERATED = re.compile(r"(^|/)(__pycache__|\.DS_Store|Thumbs\.db)(/|$)|\.py[co]$", re.IGNORECASE)
_SECRET = re.compile(r"(^|/)(\.env(?:\.(?:local|dev|prod|test))?|[^/]*(?:token|secret|credential)[^/]*\.(?:json|txt|env|ini|toml|ya?ml))$", re.IGNORECASE)
_CITATION = re.compile("(?:\ue200|îˆ€)(?:cite|entity|image_group)")


def check_repository(repo_root: Path, store: DocumentStore, inventory: RepositoryInventory, *,
                     enforce_tracked_ignored: bool = False) -> list[str]:
    tracked, inventory_error = inventory.git_paths(repo_root, "ls-files", "-z")
    if inventory_error:
        return [inventory_error]
    tracked_ignored = set()
    if enforce_tracked_ignored:
        ignored, ignored_error = inventory.git_paths(repo_root, "ls-files", "-c", "-i", "--exclude-per-directory=.gitignore", "-z")
        if ignored_error:
            return [ignored_error]
        tracked_ignored = {value.replace("\\", "/").casefold() for value in ignored}
    errors = []
    for value in tracked:
        normalized = value.replace("\\", "/")
        if normalized.casefold() in tracked_ignored:
            errors.append(f"Tracked local-only/ignored file: {value}")
        elif _GENERATED.search(normalized):
            errors.append(f"Tracked generated/noise file: {value}")
        elif _SECRET.search(normalized):
            errors.append(f"Tracked secret-like file: {value}")
    if (repo_root / DOCS_ROOT).is_dir():
        markdown, markdown_error = inventory.files(repo_root / DOCS_ROOT, ".md")
        for path in markdown:
            text, read_error = store.read_text(path)
            errors += [read_error] if read_error else [f"Unresolved citation token in {path.relative_to(repo_root).as_posix()}:{number}"
                                                       for number, line in enumerate(text.splitlines(), 1) if _CITATION.search(line)]
        errors += [markdown_error] if markdown_error else []
    return errors
