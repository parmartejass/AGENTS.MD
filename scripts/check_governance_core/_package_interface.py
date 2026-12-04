import ast
from pathlib import Path

from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._python_modules import PythonModule


# Native package mechanics (coding owner table): the entry declares the public members; the launcher delegates.
PACKAGE_ENTRY = "__init__.py"
_LAUNCHER = "__main__.py"
_INTERNAL_MODULE_PREFIXES = ("_", "test")


def _is_private(name: str) -> bool:
    return name.startswith("_") and not (len(name) > 4 and name.endswith("__") and name.startswith("__"))


def module_name_errors(path: Path, relative: str) -> list[str]:
    if path.name in {PACKAGE_ENTRY, _LAUNCHER} or path.stem.startswith(_INTERNAL_MODULE_PREFIXES):
        return []
    return [f"Python module inside a package must be a private `_` module or a `test*` module: {relative}"]


def _bound_public_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            if isinstance(node, ast.AnnAssign) and node.value is None:
                continue  # an annotation alone binds nothing, so `from pkg import *` would fail on it
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                for leaf in ast.walk(target):
                    if isinstance(leaf, ast.Name):
                        names.add(leaf.id)
        elif isinstance(node, ast.Import):
            names.update(alias.asname or alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module != "__future__":
            names.update(alias.asname or alias.name for alias in node.names)
    return {name for name in names if not name.startswith("_")}


def entry_errors(tree: ast.Module, relative: str) -> list[str]:
    declarations = [node for node in tree.body if isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "__all__"]
    if len(declarations) != 1:
        return [f"Package entry must declare `__all__` exactly once at module level: {relative}"]
    value = declarations[0].value
    if not isinstance(value, (ast.List, ast.Tuple)) or any(
        not isinstance(item, ast.Constant) or not isinstance(item.value, str) or not item.value for item in value.elts):
        return [f"Package entry `__all__` must be a list or tuple of non-empty string literals: {relative}"]
    declared = [item.value for item in value.elts if isinstance(item, ast.Constant)]
    bound = _bound_public_names(tree)
    errors = [f"Package entry `__all__` must not repeat a member: {relative}"] if len(set(declared)) != len(declared) else []
    errors += [f"Package entry `__all__` names an unbound member {name!r}: {relative}" for name in sorted(set(declared) - bound)]
    return errors + [f"Package entry binds public name {name!r} outside `__all__`; prefix it with `_` or declare it: {relative}"
                     for name in sorted(bound - set(declared))]


def _delegated_name(node: ast.stmt) -> str | None:
    call = node.exc if isinstance(node, ast.Raise) else node.value if isinstance(node, ast.Expr) else None
    if isinstance(call, ast.Call) and ast.unparse(call.func) in {"SystemExit", "sys.exit"} and len(call.args) == 1:
        call = call.args[0] if isinstance(call.args[0], ast.Call) else None
    elif isinstance(node, ast.Raise):
        call = None
    return call.func.id if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) else None


def launcher_errors(tree: ast.Module, relative: str, package: str) -> list[str]:
    error = f"Package launcher must only import and delegate to its package entry under the `__main__` guard: {relative}"
    entry_members: set[str] = set()
    guards: list[ast.If] = []
    for index, node in enumerate(tree.body):
        if index == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        if isinstance(node, ast.Import):
            continue
        if isinstance(node, ast.ImportFrom):
            if node.level == 1 and node.module is None or node.level == 0 and node.module == package:
                entry_members.update(alias.asname or alias.name for alias in node.names)
            continue
        if isinstance(node, ast.If) and not node.orelse and ast.unparse(node.test) == "__name__ == '__main__'":
            guards.append(node)
            continue
        return [error]
    name = _delegated_name(guards[0].body[0]) if len(guards) == 1 and len(guards[0].body) == 1 else None
    return [] if name in entry_members else [error]


def _imports(import_nodes: tuple[ast.Import | ast.ImportFrom, ...], path: Path, bases: tuple[Path, ...]
             ) -> list[tuple[int, Path, str, tuple[str, ...]]]:
    found: list[tuple[int, Path, str, tuple[str, ...]]] = []
    for node in import_nodes:
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.extend((node.lineno, base, "", tuple(alias.name.split("."))) for base in bases)
        else:
            module = tuple(node.module.split(".")) if node.module else ()
            ancestors = (path.parent, *path.parent.parents)
            if node.level > len(ancestors):
                continue
            for base in (ancestors[node.level - 1],) if node.level else bases:
                found.append((node.lineno, base, "." * node.level, module))
                found.extend((node.lineno, base, "." * node.level, module + (alias.name,)) for alias in node.names)
    return found


def deep_import_errors(module: PythonModule, path: Path, bases: tuple[Path, ...], relative: str,
                       package_dirs: frozenset[Path]) -> list[str]:
    errors: list[str] = []
    reported: set[tuple[int, Path]] = set()
    for line, base, dots, segments in _imports(module.imports, path, bases):
        private_index = next((index for index, segment in enumerate(segments) if _is_private(segment)), None)
        if private_index is None:
            continue
        owner = base.joinpath(*segments[:private_index])
        if owner not in package_dirs or path.parent == owner or (line, owner) in reported:
            continue
        reported.add((line, owner))
        errors.append(f"Deep import of private module {dots}{'.'.join(segments)} from outside its package: {relative}:{line}")
    return errors


def interface_errors(path: Path, root: Path, import_bases: tuple[Path, ...], relative: str, store: DocumentStore,
                     package_dirs: frozenset[Path]) -> list[str]:
    """Absolute imports resolve against each declared root's parent."""

    errors = module_name_errors(path, relative)
    text, read_error = store.read_text(path)
    if text is None:
        return errors + [read_error or ""]
    module, syntax_error = store.python_module(path, text)
    if module is None:  # parse_python returns a module or its SyntaxError
        return errors + [f"Python module cannot be parsed for packaged-folder witnesses: "
                         f"{relative}:{syntax_error.lineno or 1}: {syntax_error.msg}"]
    if path.name == PACKAGE_ENTRY:
        errors.extend(entry_errors(module.tree, relative))
    elif path.name == _LAUNCHER:
        errors.extend(launcher_errors(module.tree, relative, ".".join(path.relative_to(root.parent).parent.parts)))
    errors.extend(deep_import_errors(module, path, import_bases, relative, package_dirs))
    return errors
