import os
import stat
import time
from collections import namedtuple
from pathlib import Path

from scripts.check_governance_core._git_capture import bounded_capture


NON_CONTENT_DIRS = {".git"}
MAX_PYTHON_FILES = 10_000
MAX_MARKDOWN_FILES = 10_000
MAX_VISITED_ENTRIES = 50_000
MAX_PYTHON_BYTES = 64 * 1024 * 1024
MAX_MARKDOWN_BYTES = 64 * 1024 * 1024
MAX_INVENTORY_SECONDS = 5.0
InventoryEntry = namedtuple("InventoryEntry", "path is_directory is_symlink size")


class RepositoryInventory:
    def __init__(self, repository_root):
        self._requested_root = _absolute_lexical(repository_root)
        self.repository_root, self.root_error = _validate_original_directory(self._requested_root)
        self._git, self._trees, self._families, self._file_states = {}, {}, {}, {}

    def tracked_paths(self, root):
        return self._git_cached(root, ["ls-files", "-z"], "tracked files", True)

    def tracked_ignored_paths(self, root):
        return self._git_cached(root, ["ls-files", "-c", "-i", "--exclude-per-directory=.gitignore", "-z"],
                                "tracked ignored files", False)

    def _git_cached(self, root, arguments, label, require_worktree):
        root, root_error = self.resolve_scan_root(root)
        if root_error:
            return (), root_error
        if (root, label) not in self._git:
            self._git[root, label] = (((), f"Repository checks require a Git worktree: {root}") if require_worktree and not (root / ".git").exists()
                                      else self._git_paths(root, arguments, label))
        return self._git[root, label]

    def validate_file(self, path):
        resolved, _metadata, error = self._inspect_file(path)
        return resolved, error

    def read(self, path, reader):
        path, error = self.validate_file(path)
        return (None, error) if error else reader(path)

    def _inspect_file(self, path):
        if self.root_error:
            return None, None, self.root_error
        requested = _absolute_lexical(path)
        try:
            relative = _relative_parts(requested, self._requested_root)
        except ValueError:
            return None, None, f"Repository file is outside the declared repository: {requested}"
        parent_error = self._inspect_directory_ancestors(requested.parent, relative[:-1])
        if parent_error:
            return None, None, parent_error
        try:
            metadata = requested.stat(follow_symlinks=False)
            if stat.S_ISLNK(metadata.st_mode) or _has_reparse_attribute(metadata) or metadata.st_nlink > 1:
                return None, None, f"Repository file must not be an alias: {requested}"
            if not stat.S_ISREG(metadata.st_mode):
                return None, None, f"Repository path is not a regular file: {requested}"
            resolved = requested.resolve(strict=True)
            if resolved.as_posix() != requested.as_posix():
                return None, None, f"Repository file is noncanonical or traverses an alias: {requested}"
            _relative_parts(resolved, self.repository_root)
            state = (metadata.st_dev, metadata.st_ino, metadata.st_mode, metadata.st_size, metadata.st_mtime_ns, metadata.st_ctime_ns)
            if self._file_states.setdefault(requested, state) != state:
                return None, None, f"Repository file changed during cached inventory: {requested}"
            return resolved, metadata, None
        except (OSError, ValueError) as exc:
            return None, None, f"Unable to validate repository file {requested}: {exc}"

    def python_files(self, root):
        return self._file_family(root, ".py", "Python", MAX_PYTHON_FILES, MAX_PYTHON_BYTES)

    def markdown_files(self, root):
        return self._file_family(root, ".md", "Markdown", MAX_MARKDOWN_FILES, MAX_MARKDOWN_BYTES)

    def _file_family(self, root, suffix, label, max_files, max_bytes):
        root, root_error = self.resolve_scan_root(root)
        if root_error:
            return (), root_error
        key = (root, suffix)
        cached = self._families.get(key)
        if cached is not None and cached[1] is not None:
            return cached
        if cached is None:
            entries, error = self._tree_entries(root)
            members = [entry for entry in entries if not entry.is_directory and entry.path.suffix.lower() == suffix]
            alias = next((entry for entry in members if entry.is_symlink), None)
            if error or alias:
                self._families[key] = ((), error or f"{label} inventory does not permit file symlinks or aliases: {alias.path}")
                return self._families[key]
            cached = ([entry.path for entry in members], None)
        files, total_bytes, result = [], 0, None
        for candidate in cached[0]:
            path, metadata, error = self._inspect_file(candidate)
            if error:
                result = ((), error)
                break
            files.append(path)
            total_bytes += metadata.st_size
            if len(files) > max_files or total_bytes > max_bytes:
                result = ((), f"{label} inventory exceeded its limit ({max_files} files or {max_bytes} bytes)")
                break
        self._families[key] = result or (tuple(files), None)
        return self._families[key]

    def tree_entries(self, root):
        root, root_error = self.resolve_scan_root(root)
        return ((), root_error) if root_error else self._tree_entries(root)

    def resolve_scan_root(self, root):
        if self.root_error:
            return None, self.root_error
        requested = _absolute_lexical(root)
        try:
            relative = _relative_parts(requested, self._requested_root)
        except ValueError:
            return None, f"Repository inventory root is outside the declared repository: {requested}"
        error = self._inspect_directory_ancestors(requested, relative)
        if error:
            return None, error
        try:
            resolved = requested.resolve(strict=True)
            _relative_parts(resolved, self.repository_root)
        except (OSError, ValueError) as exc:
            return None, f"Repository inventory root escapes the declared repository: {requested} ({exc})"
        return resolved, None

    def _inspect_directory_ancestors(self, requested, relative):
        current, metadata = self._requested_root, None
        try:
            for part in relative:
                current /= part
                metadata = current.stat(follow_symlinks=False)
                if _is_directory_alias(current, metadata=metadata):
                    return f"Repository inventory root must not traverse a directory alias: {current}"
            if not stat.S_ISDIR((requested.stat() if metadata is None else metadata).st_mode):
                return f"Repository inventory root is not a directory: {requested}"
            return None
        except OSError as exc:
            return f"Unable to validate repository inventory root {current}: {exc}"

    def _tree_entries(self, root):
        if root not in self._trees:
            ancestor = next((candidate for candidate, (_entries, error) in self._trees.items()
                             if error is None and candidate in root.parents), None)
            if ancestor is not None and any(entry.path == root and entry.is_directory for entry in self._trees[ancestor][0]):
                self._trees[root] = (tuple(entry for entry in self._trees[ancestor][0] if root in entry.path.parents), None)
            else:
                self._trees[root] = _scan_tree(root)
        return self._trees[root]

    @staticmethod
    def _git_paths(root, arguments, label):
        stdout, stderr, returncode, failure = bounded_capture(["git", "-C", str(root), *arguments], label=label)
        if failure is None and returncode:
            failure = f"Unable to enumerate {label} with git ls-files: {stderr[:1000].decode('utf-8', errors='replace')}"
        if failure is not None:
            return (), failure
        return tuple(sorted((raw.decode("utf-8", errors="surrogateescape") for raw in stdout.split(b"\0") if raw),
                            key=lambda value: (value.casefold(), value))), None


def _scan_tree(root):
    started, visited, collected, pending = time.monotonic(), 0, [], [root]
    try:
        while pending:
            if time.monotonic() - started > MAX_INVENTORY_SECONDS:
                return (), f"Repository tree inventory exceeded {MAX_INVENTORY_SECONDS:.1f} seconds"
            current, scanned, directories = pending.pop(), [], []
            with os.scandir(current) as iterator:
                for item in iterator:
                    visited += 1
                    if visited > MAX_VISITED_ENTRIES:
                        return (), f"Repository tree inventory exceeded {MAX_VISITED_ENTRIES} entries"
                    if time.monotonic() - started > MAX_INVENTORY_SECONDS:
                        return (), f"Repository tree inventory exceeded {MAX_INVENTORY_SECONDS:.1f} seconds"
                    scanned.append(item)
                scanned.sort(key=lambda item: (item.name.casefold(), item.name))
                for item in scanned:
                    candidate = current / item.name
                    is_symlink = item.is_symlink()
                    follows_to_directory = is_symlink and item.is_dir(follow_symlinks=True)
                    is_directory = item.is_dir(follow_symlinks=False)
                    if follows_to_directory or is_directory and _is_directory_alias(candidate):
                        return (), f"Repository tree does not permit directory symlinks or aliases: {candidate}"
                    if not is_directory:
                        metadata = item.stat(follow_symlinks=False)
                        alias = is_symlink or _has_reparse_attribute(metadata) or metadata.st_nlink > 1
                        collected.append(InventoryEntry(candidate, False, alias, metadata.st_size))
                    elif item.name not in NON_CONTENT_DIRS:
                        try:
                            candidate.resolve().relative_to(root)
                        except ValueError:
                            return (), f"Repository tree directory escapes root: {candidate}"
                        collected.append(InventoryEntry(candidate, True, False, 0))
                        directories.append(candidate)
                pending.extend(reversed(directories))
        return tuple(collected), None
    except OSError as exc:
        return (), f"Unable to enumerate repository tree: {exc}"


def _absolute_lexical(path):
    return Path(os.path.abspath(os.fspath(path.expanduser())))


def _relative_parts(path, root):
    parts = path.parts[len(root.parts):]
    if root.joinpath(*parts) != path:
        raise ValueError(f"{path} is not in the subpath of {root}")
    return parts


def _validate_original_directory(path):
    current = Path(path.anchor)
    try:
        for part in path.parts[1:]:
            current /= part
            if _is_directory_alias(current):
                return None, f"repository root must not traverse a directory alias: {current}"
        if not path.is_dir():
            return None, f"repository root is not a directory: {path}"
        return path.resolve(strict=True), None
    except OSError as exc:
        return None, f"Unable to validate repository root {path}: {exc}"


def _is_directory_alias(path, *, metadata=None):
    metadata = path.stat(follow_symlinks=False) if metadata is None else metadata
    return _has_reparse_attribute(metadata) or stat.S_ISLNK(metadata.st_mode)


def _has_reparse_attribute(metadata):
    return bool(getattr(metadata, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
