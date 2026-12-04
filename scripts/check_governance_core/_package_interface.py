import ast


PACKAGE_ENTRY = "__init__.py"
_LAUNCHER = "__main__.py"


def _is_private(name):
    return name.startswith("_") and not (len(name) > 4 and name.startswith("__") and name.endswith("__"))


def _bound_public_names(tree):
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AugAssign)) or isinstance(node, ast.AnnAssign) and node.value is not None:
            for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                names.update(leaf.id for leaf in ast.walk(target) if isinstance(leaf, ast.Name))
        elif isinstance(node, ast.Import):
            names.update(alias.asname or alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module != "__future__":
            names.update(alias.asname or alias.name for alias in node.names)
    return {name for name in names if not name.startswith("_")}


def _entry_errors(tree, relative):
    declarations = [node for node in tree.body if isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "__all__"]
    if len(declarations) != 1:
        return [f"Package entry must declare `__all__` exactly once at module level: {relative}"]
    value = declarations[0].value
    if not isinstance(value, (ast.List, ast.Tuple)) or any(
            not isinstance(item, ast.Constant) or not isinstance(item.value, str) or not item.value for item in value.elts):
        return [f"Package entry `__all__` must be a list or tuple of non-empty string literals: {relative}"]
    declared, bound = [item.value for item in value.elts], _bound_public_names(tree)
    errors = [f"Package entry `__all__` must not repeat a member: {relative}"] if len(set(declared)) != len(declared) else []
    errors += [f"Package entry `__all__` names an unbound member {name!r}: {relative}" for name in sorted(set(declared) - bound)]
    return errors + [f"Package entry binds public name {name!r} outside `__all__`; prefix it with `_` or declare it: {relative}"
                     for name in sorted(bound - set(declared))]


def _delegating_call(node):
    if (isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and isinstance(node.exc.func, ast.Name)
            and node.exc.func.id == "SystemExit" and len(node.exc.args) == 1 and isinstance(node.exc.args[0], ast.Call)):
        return node.exc.args[0]
    if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
        return None
    call = node.value
    if (isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) and call.func.value.id == "sys"
            and call.func.attr == "exit" and len(call.args) == 1 and isinstance(call.args[0], ast.Call)):
        return call.args[0]
    return call


def _is_main_guard(node):
    test = getattr(node, "test", None)
    return (isinstance(node, ast.If) and not node.orelse and isinstance(test, ast.Compare) and isinstance(test.left, ast.Name)
            and test.left.id == "__name__" and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq) and len(test.comparators) == 1
            and isinstance(test.comparators[0], ast.Constant) and test.comparators[0].value == "__main__")


def _launcher_errors(tree, relative, package):
    error = [f"Package launcher must only import and delegate to its package entry under the `__main__` guard: {relative}"]
    entry_members, guards = set(), []
    for index, node in enumerate(tree.body):
        if isinstance(node, ast.ImportFrom) and (node.level == 1 and node.module is None or node.level == 0 and node.module == package):
            entry_members.update(alias.asname or alias.name for alias in node.names)
        elif _is_main_guard(node):
            guards.append(node)
        elif not (isinstance(node, (ast.Import, ast.ImportFrom)) or index == 0 and isinstance(node, ast.Expr)
                  and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)):
            return error
    call = len(guards) == 1 and len(guards[0].body) == 1 and _delegating_call(guards[0].body[0])
    return [] if call and isinstance(call.func, ast.Name) and call.func.id in entry_members else error


def _imports(import_nodes, path, bases):
    found, ancestors = [], (path.parent, *path.parent.parents)
    for node in import_nodes:
        if isinstance(node, ast.Import):
            found += [(node.lineno, base, "", tuple(alias.name.split("."))) for alias in node.names for base in bases]
        elif not node.level or node.level - 1 < len(ancestors):
            module = tuple(node.module.split(".")) if node.module else ()
            for base in (ancestors[node.level - 1],) if node.level else bases:
                found.append((node.lineno, base, "." * node.level, module))
                found += [(node.lineno, base, "." * node.level, module + (alias.name,)) for alias in node.names]
    return found


def interface_errors(path, root, import_bases, relative, store, package_dirs):
    errors = [] if path.name in {PACKAGE_ENTRY, _LAUNCHER} or path.stem.startswith(("_", "test")) else [
        f"Python module inside a package must be a private `_` module or a `test*` module: {relative}"]
    text, read_error = store.read_text(path)
    if read_error:
        return errors + [read_error]
    module, syntax_error = store.python_module(path, text)
    if syntax_error is not None:
        return errors + [f"Python module cannot be parsed for packaged-folder witnesses: "
                         f"{relative}:{syntax_error.lineno or 1}: {syntax_error.msg}"]
    if path.name == PACKAGE_ENTRY:
        errors += _entry_errors(module.tree, relative)
    elif path.name == _LAUNCHER:
        errors += _launcher_errors(module.tree, relative, ".".join(path.relative_to(root.parent).parent.parts))
    reported = set()
    for line, base, dots, segments in _imports(module.imports, path, import_bases):
        private_index = next((index for index, segment in enumerate(segments) if _is_private(segment)), None)
        owner = None if private_index is None else base.joinpath(*segments[:private_index])
        if owner in package_dirs and path.parent != owner and (line, owner) not in reported:
            reported.add((line, owner))
            errors.append(f"Deep import of private module {dots}{'.'.join(segments)} from outside its package: {relative}:{line}")
    return errors
