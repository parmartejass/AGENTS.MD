from __future__ import annotations

import os
import stat
import subprocess
from dataclasses import dataclass
from pathlib import Path


NON_CONTENT_DIRS = {".git"}
MAX_FILES = 10_000
MAX_FAMILY_BYTES = 64 * 1024 * 1024
MAX_VISITED_ENTRIES = 50_000
GIT_TIMEOUT_SECONDS = 30.0


@dataclass(frozen=True)
class InventoryEntry:
    path: Path
    is_directory: bool
    is_symlink: bool
    size: int


def _is_alias(metadata: os.stat_result) -> bool:
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(metadata.st_mode) or bool(getattr(metadata, "st_file_attributes", 0) & reparse)


class RepositoryInventory:
    """Own deterministic, cached, bounded repository file enumeration for one run."""

    def __init__(self, repository_root: Path) -> None:
        self._requested_root = Path(os.path.abspath(Path(repository_root).expanduser()))
        self.repository_root: Path | None = None
        self.root_error: str | None = None
        if not self._requested_root.is_dir():
            self.root_error = f"repository root is not a directory: {self._requested_root}"
        else:
            self.repository_root = self._requested_root.resolve()
        self._trees: dict[Path, tuple[tuple[InventoryEntry, ...], str | None]] = {}
        self._git: dict[tuple[Path, tuple[str, ...]], tuple[tuple[str, ...], str | None]] = {}

    def _contained(self, path: Path) -> tuple[Path | None, str | None]:
        if self.root_error:
            return None, self.root_error
        assert self.repository_root is not None
        requested = Path(os.path.abspath(path.expanduser()))
        try:
            relative = requested.relative_to(self._requested_root)
            resolved = requested.resolve(strict=True)
        except ValueError:
            return None, f"Repository path is outside the declared repository: {requested}"
        except OSError as exc:
            return None, f"Unable to validate repository path {requested}: {exc}"
        if resolved != self.repository_root.joinpath(*relative.parts):
            return None, f"Repository path is noncanonical, an alias, or traverses an alias: {requested}"
        return resolved, None

    def resolve_scan_root(self, root: Path) -> tuple[Path | None, str | None]:
        resolved, error = self._contained(root)
        if error:
            return None, error
        assert resolved is not None
        return (resolved, None) if resolved.is_dir() else (None, f"Repository inventory root is not a directory: {root}")

    def validate_file(self, path: Path) -> tuple[Path | None, str | None]:
        """Validate one exactly spelled, contained, non-aliased regular repository file."""

        resolved, error = self._contained(path)
        if error:
            return None, error
        assert resolved is not None
        metadata = resolved.stat(follow_symlinks=False)
        if _is_alias(metadata) or metadata.st_nlink > 1:
            return None, f"Repository file must not be an alias: {path}"
        if not stat.S_ISREG(metadata.st_mode):
            return None, f"Repository path is not a regular file: {path}"
        return resolved, None

    def tree_entries(self, root: Path) -> tuple[tuple[InventoryEntry, ...], str | None]:
        """Return one bounded deterministic tree snapshot, or an explicit all-or-nothing error."""

        resolved, error = self.resolve_scan_root(root)
        if error:
            return (), error
        assert resolved is not None
        if resolved in self._trees:
            return self._trees[resolved]
        for ancestor, (entries, tree_error) in self._trees.items():
            if tree_error is None and ancestor in resolved.parents:
                result = (tuple(entry for entry in entries if resolved in entry.path.parents), None)
                self._trees[resolved] = result
                return result
        self._trees[resolved] = self._walk(resolved)
        return self._trees[resolved]

    @staticmethod
    def _walk(root: Path) -> tuple[tuple[InventoryEntry, ...], str | None]:
        collected: list[InventoryEntry] = []
        pending = [root]
        try:
            while pending:
                current = pending.pop()
                with os.scandir(current) as iterator:
                    items = sorted(iterator, key=lambda item: (item.name.casefold(), item.name))
                children: list[Path] = []
                for item in items:
                    if len(collected) >= MAX_VISITED_ENTRIES:
                        return (), f"Repository tree inventory exceeded {MAX_VISITED_ENTRIES} entries"
                    path = current / item.name
                    metadata = item.stat(follow_symlinks=False)
                    if item.is_dir(follow_symlinks=True) and (_is_alias(metadata) or item.is_symlink()):
                        return (), f"Repository tree does not permit directory symlinks or aliases: {path}"
                    if item.is_dir(follow_symlinks=False):
                        if item.name not in NON_CONTENT_DIRS:
                            collected.append(InventoryEntry(path, True, False, 0))
                            children.append(path)
                        continue
                    alias = _is_alias(metadata) or metadata.st_nlink > 1
                    collected.append(InventoryEntry(path, False, alias, metadata.st_size))
                pending.extend(reversed(children))
        except OSError as exc:
            return (), f"Unable to enumerate repository tree: {exc}"
        return tuple(collected), None

    def _family(self, root: Path, suffix: str, label: str) -> tuple[tuple[Path, ...], str | None]:
        entries, error = self.tree_entries(root)
        if error:
            return (), error
        members = [entry for entry in entries if not entry.is_directory and entry.path.suffix.lower() == suffix]
        alias = next((entry.path for entry in members if entry.is_symlink), None)
        if alias is not None:
            return (), f"{label} inventory does not permit file symlinks or aliases: {alias}"
        if len(members) > MAX_FILES or sum(entry.size for entry in members) > MAX_FAMILY_BYTES:
            return (), f"{label} inventory exceeded its limit ({MAX_FILES} files or {MAX_FAMILY_BYTES} bytes)"
        return tuple(entry.path for entry in members), None

    def python_files(self, root: Path) -> tuple[tuple[Path, ...], str | None]:
        return self._family(root, ".py", "Python")

    def markdown_files(self, root: Path) -> tuple[tuple[Path, ...], str | None]:
        return self._family(root, ".md", "Markdown")

    def tracked_paths(self, root: Path) -> tuple[tuple[str, ...], str | None]:
        return self._git_paths(root, ("ls-files", "-z"), "tracked files")

    def tracked_ignored_paths(self, root: Path) -> tuple[tuple[str, ...], str | None]:
        return self._git_paths(root, ("ls-files", "-c", "-i", "--exclude-per-directory=.gitignore", "-z"),
                               "tracked ignored files")

    def _git_paths(self, root: Path, arguments: tuple[str, ...], label: str) -> tuple[tuple[str, ...], str | None]:
        resolved, error = self.resolve_scan_root(root)
        if error:
            return (), error
        assert resolved is not None
        key = (resolved, arguments)
        if key not in self._git:
            self._git[key] = _run_git(resolved, arguments, label)
        return self._git[key]


def _run_git(root: Path, arguments: tuple[str, ...], label: str) -> tuple[tuple[str, ...], str | None]:
    if not (root / ".git").exists():
        return (), f"Repository checks require a Git worktree: {root}"
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), *arguments], capture_output=True, timeout=GIT_TIMEOUT_SECONDS, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return (), f"Unable to enumerate {label} with git ls-files: {exc}"
    if completed.returncode:
        detail = completed.stderr[:1000].decode("utf-8", errors="replace")
        return (), f"Unable to enumerate {label} with git ls-files: {detail}"
    values = (raw.decode("utf-8", errors="surrogateescape") for raw in completed.stdout.split(b"\0") if raw)
    return tuple(sorted(values, key=lambda value: (value.casefold(), value))), None
