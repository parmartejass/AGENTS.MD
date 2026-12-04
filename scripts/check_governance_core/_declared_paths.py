from pathlib import PurePosixPath


def canonical_relative(value):
    declared = PurePosixPath(value)
    if (not value or not declared.parts or "\\" in value or ":" in value or declared.is_absolute() or declared.as_posix() != value
            or any(part in {"", ".", ".."} or part != part.strip() or part != part.rstrip(" .")
                   or any(char in '<>"|?*' or ord(char) < 32 for char in part) for part in declared.parts)):
        return None
    return declared


def resolve_declared(root, value, directory=False):
    declared = canonical_relative(value)
    if declared is None:
        return None, f"invalid non-canonical relative path: {value!r}"
    current = root.resolve()
    for part in declared.parts:
        try:
            exact = next((child for child in current.iterdir() if child.name == part), None)
        except OSError as exc:
            return None, f"unable to inspect declared path {value!r}: {exc}"
        if exact is None:
            return None, f"declared path is missing or has non-canonical spelling: {value}"
        if exact.is_symlink():
            return None, f"declared path must not traverse a symlink: {value}"
        current = exact
    resolved = current.resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        return None, f"declared path escapes its owner root: {value}"
    if not (resolved.is_dir() if directory else resolved.is_file()):
        return None, f"declared path is not a {'directory' if directory else 'file'}: {value}"
    return resolved, None
