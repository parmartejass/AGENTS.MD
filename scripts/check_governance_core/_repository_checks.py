import re

from scripts.check_governance_core._documents import DOCS_ROOT


_NOISE = re.compile(r"(^|/)(__pycache__|\.DS_Store|Thumbs\.db)(/|$)|\.(pyc|pyo)$", re.IGNORECASE)
_SECRET = re.compile(r"(^|/)(\.env(?:\.(?:local|dev|prod|test))?|[^/]*(?:token|secret|credential)[^/]*\.(?:json|txt|env|ini|toml|ya?ml))$", re.IGNORECASE)
_CITATION = re.compile("(?:\ue200|îˆ€)(?:cite|entity|image_group)")


def check_repository(repo_root, store, inventory, *, enforce_tracked_ignored=False):
    tracked, error = inventory.tracked_paths(repo_root)
    ignored = ()
    if not error and enforce_tracked_ignored:
        ignored, error = inventory.tracked_ignored_paths(repo_root)
    if error:
        return [error]
    ignored, errors = {value.replace("\\", "/").casefold() for value in ignored}, []
    for value in tracked:
        normalized = value.replace("\\", "/")
        if normalized.casefold() in ignored:
            errors.append(f"Tracked local-only/ignored file: {value}")
        elif _NOISE.search(normalized):
            errors.append(f"Tracked generated/noise file: {value}")
        elif _SECRET.search(normalized):
            errors.append(f"Tracked secret-like file: {value}")
    if (repo_root / DOCS_ROOT).is_dir():
        markdown_files, error = inventory.markdown_files(repo_root / DOCS_ROOT)
        if error:
            return [*errors, error]
        for path in markdown_files:
            text, read_error = store.read_text(path)
            errors.extend([read_error] if read_error else (
                f"Unresolved citation token in {path.relative_to(repo_root).as_posix()}:{line_no}"
                for line_no, line in enumerate(text.splitlines(), start=1) if _CITATION.search(line)))
    return errors
