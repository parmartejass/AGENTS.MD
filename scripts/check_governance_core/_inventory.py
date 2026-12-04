import os
import stat
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


NON_CONTENT_DIRS = {".git"}
MAX_FILES = 10_000
MAX_FAMILY_BYTES = 64 * 1024 * 1024
MAX_VISITED_ENTRIES = 50_000
MAX_INVENTORY_SECONDS = 5.0
GIT_TIMEOUT_SECONDS = 30.0
MAX_GIT_STDOUT_BYTES = 16 * 1024 * 1024
_UNSAFE_PATH_CHARS = frozenset('<>"|?*')


@dataclass(frozen=True)
class InventoryEntry:
    path: Path
    is_directory: bool
    size: int


def canonical_relative(value: str) -> PurePosixPath | None:
    declared = PurePosixPath(value)
    if (not declared.parts or "\\" in value or ":" in value or declared.is_absolute() or declared.as_posix() != value
        or any(part != part.strip() or part != part.rstrip(" .")  # "." and ".." reduce to "" here
        or any(char in _UNSAFE_PATH_CHARS or ord(char) < 32 for char in part) for part in declared.parts)):
        return None
    return declared


def _is_alias(metadata: os.stat_result) -> bool:
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(metadata.st_mode) or bool(getattr(metadata, "st_file_attributes", 0) & reparse)


class RepositoryInventory:
    def __init__(self, repository_root: Path) -> None:
        self._requested_root = Path(os.path.abspath(Path(repository_root).expanduser()))
        is_dir = self._requested_root.is_dir()
        self.repository_root: Path | None = self._requested_root.resolve() if is_dir else None
        self.root_error = None if is_dir else f"repository root is not a directory: {self._requested_root}"
        self._trees: dict[Path, tuple[tuple[InventoryEntry, ...], str | None]] = {}
        self._git: dict[tuple[Path, tuple[str, ...]], tuple[tuple[str, ...], str | None]] = {}
        self._states: dict[Path, tuple[int, ...]] = {}

    def _contained(self, path: Path) -> tuple[Path | None, str | None]:
        if self.root_error:
            return None, self.root_error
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
        if error or resolved.is_dir():
            return resolved, error
        return None, f"Repository inventory root is not a directory: {root}"

    def validate_file(self, path: Path) -> tuple[Path | None, str | None]:
        resolved, error = self._contained(path)
        if error:
            return None, error
        try:
            metadata = resolved.stat(follow_symlinks=False)
        except OSError as exc:
            return None, f"Unable to validate repository path {path}: {exc}"
        state = (metadata.st_dev, metadata.st_ino, metadata.st_size, metadata.st_mtime_ns)
        if not stat.S_ISREG(metadata.st_mode):
            return None, f"Repository path is not a regular file: {path}"
        if _is_alias(metadata) or metadata.st_nlink > 1:
            return None, f"Repository file must not be an alias: {path}"
        if self._states.setdefault(resolved, state) != state:  # cached reads stay valid only while the file is unchanged
            return None, f"Repository file changed during cached inventory: {path}"
        return resolved, None

    def read_markdown(self, store, path: Path):
        resolved, error = self.validate_file(path)
        return store.markdown(resolved) if resolved else (None, error)

    def read_text(self, store, path: Path) -> tuple[str | None, str | None]:
        resolved, error = self.validate_file(path)
        return store.read_text(resolved) if resolved else (None, error)

    def declared(self, root: Path, value: str, *, directory: bool = False) -> tuple[Path | None, str | None]:
        if canonical_relative(value) is None:
            return None, f"invalid non-canonical relative path: {value!r}"
        if not os.path.lexists(root / value):
            return None, f"declared path is missing: {value}"
        return self.resolve_scan_root(root / value) if directory else self.validate_file(root / value)

    def tree_entries(self, root: Path) -> tuple[tuple[InventoryEntry, ...], str | None]:
        resolved, error = self.resolve_scan_root(root)
        if error:
            return (), error
        if resolved not in self._trees:
            ancestor = next((entries for path, (entries, tree_error) in self._trees.items()
                             if tree_error is None and path in resolved.parents), None)
            self._trees[resolved] = (self._walk(resolved) if ancestor is None else
                                     (tuple(entry for entry in ancestor if resolved in entry.path.parents), None))
        return self._trees[resolved]

    @staticmethod
    def _walk(root: Path) -> tuple[tuple[InventoryEntry, ...], str | None]:
        collected = []
        pending = [root]
        deadline = time.monotonic() + MAX_INVENTORY_SECONDS
        try:
            while pending:
                if time.monotonic() > deadline:
                    return (), f"Repository tree inventory exceeded {MAX_INVENTORY_SECONDS:.1f} seconds"
                current = pending.pop()
                with os.scandir(current) as iterator:
                    items = sorted(iterator, key=lambda item: (item.name.casefold(), item.name))
                children = []
                for item in items:
                    if len(collected) >= MAX_VISITED_ENTRIES:
                        return (), f"Repository tree inventory exceeded {MAX_VISITED_ENTRIES} entries"
                    path = current / item.name
                    metadata = item.stat(follow_symlinks=False)
                    if item.is_dir(follow_symlinks=True) and (_is_alias(metadata) or item.is_symlink()):
                        return (), f"Repository tree does not permit directory symlinks or aliases: {path}"
                    if not item.is_dir(follow_symlinks=False):
                        collected.append(InventoryEntry(path, False, metadata.st_size))
                    elif item.name not in NON_CONTENT_DIRS:
                        collected.append(InventoryEntry(path, True, 0))
                        children.append(path)
                pending.extend(reversed(children))
        except OSError as exc:
            return (), f"Unable to enumerate repository tree: {exc}"
        return tuple(collected), None

    def files(self, root: Path, suffix: str) -> tuple[tuple[Path, ...], str | None]:
        entries, error = self.tree_entries(root)
        members = [entry for entry in entries if not entry.is_directory and entry.path.suffix.lower() == suffix]
        error = error or next(filter(None, (self.validate_file(entry.path)[1] for entry in members)), None)  # every reuse revalidates
        if error:
            return (), error
        if len(members) > MAX_FILES or sum(entry.size for entry in members) > MAX_FAMILY_BYTES:
            return (), f"{suffix} inventory exceeded its limit ({MAX_FILES} files or {MAX_FAMILY_BYTES} bytes)"
        return tuple(entry.path for entry in members), None

    def git_paths(self, root: Path, *arguments: str) -> tuple[tuple[str, ...], str | None]:
        resolved, error = self.resolve_scan_root(root)
        if error:
            return (), error
        if (resolved, arguments) not in self._git:
            self._git[(resolved, arguments)] = _run_git(resolved, arguments)
        return self._git[(resolved, arguments)]


def _run_git(root: Path, arguments: tuple[str, ...]) -> tuple[tuple[str, ...], str | None]:
    """Bounded per the os-processes owner: overflow or timeout kills the child; the context exit reaps it."""

    if not (root / ".git").exists():
        return (), f"Repository checks require a Git worktree: {root}"
    failure, started = f"Unable to run git {' '.join(arguments)}: ", time.monotonic()
    try:
        with tempfile.TemporaryFile() as stderr, subprocess.Popen(
                ["git", "-C", str(root), *arguments], stdout=subprocess.PIPE, stderr=stderr) as process:
            timer = threading.Timer(GIT_TIMEOUT_SECONDS, process.kill)
            timer.daemon = True
            timer.start()
            stdout = process.stdout.read(MAX_GIT_STDOUT_BYTES + 1)
            if len(stdout) > MAX_GIT_STDOUT_BYTES:
                process.kill()
            returncode = process.wait()
            timer.cancel()
            stderr.seek(0)
            detail = stderr.read(1000).decode("utf-8", errors="replace")
    except OSError as exc:
        return (), failure + str(exc)
    problem = (f"output exceeded {MAX_GIT_STDOUT_BYTES} bytes" if len(stdout) > MAX_GIT_STDOUT_BYTES else
               f"timed out after {GIT_TIMEOUT_SECONDS:g} seconds" if time.monotonic() - started >= GIT_TIMEOUT_SECONDS else
               detail if returncode else None)
    if problem is not None:
        return (), failure + problem
    values = (raw.decode("utf-8", errors="surrogateescape") for raw in stdout.split(b"\0") if raw)
    return tuple(sorted(values, key=lambda value: (value.casefold(), value))), None
