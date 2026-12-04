import re
from pathlib import Path

from scripts.check_governance_core._inventory import RepositoryInventory


_GENERATED = re.compile(r"(^|/)(__pycache__|\.DS_Store|Thumbs\.db)(/|$)|\.py[co]$", re.IGNORECASE)
_SECRET = re.compile(r"(^|/)(\.env(?:\.(?:local|dev|prod|test))?|[^/]*(?:token|secret|credential)[^/]*\.(?:json|txt|env|ini|toml|ya?ml))$", re.IGNORECASE)


def check_repository(repo_root: Path, inventory: RepositoryInventory, *, enforce_tracked_ignored: bool = False) -> list[str]:
    tracked, inventory_error = inventory.git_paths(repo_root, "ls-files", "-z")
    if inventory_error:
        return [inventory_error]
    tracked_ignored: set[str] = set()
    if enforce_tracked_ignored:
        ignored, ignored_error = inventory.git_paths(repo_root, "ls-files", "-c", "-i", "--exclude-per-directory=.gitignore", "-z")
        if ignored_error:
            return [ignored_error]
        tracked_ignored = {value.replace("\\", "/").casefold() for value in ignored}
    errors: list[str] = []
    for value in tracked:
        normalized = value.replace("\\", "/")
        if normalized.casefold() in tracked_ignored:
            errors.append(f"Tracked local-only/ignored file: {value}")
        elif _GENERATED.search(normalized):
            errors.append(f"Tracked generated/noise file: {value}")
        elif _SECRET.search(normalized):
            errors.append(f"Tracked secret-like file: {value}")
    return errors
