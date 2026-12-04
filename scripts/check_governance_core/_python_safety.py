import ast
import tokenize
from collections import namedtuple


SafetyIssue = namedtuple("SafetyIssue", "path line column severity rule message")


class _Visitor(ast.NodeVisitor):
    def __init__(self, path, imports, reviewed_popen_paths):
        self.path, self.reviewed_popen_paths, self.issues, self.context_calls = path, reviewed_popen_paths, [], set()
        self.modules, self.functions = {"subprocess"}, {}
        for node in imports:
            if isinstance(node, ast.Import):
                self.modules.update(alias.asname or alias.name for alias in node.names if alias.name == "subprocess")
            elif node.module == "subprocess":
                self.functions.update((alias.asname or alias.name, alias.name) for alias in node.names
                                      if alias.name in {"run", "call", "check_call", "check_output", "Popen"})

    def _add(self, node, severity, rule, message):
        line, column = int(getattr(node, "lineno", 1)), int(getattr(node, "col_offset", 0)) + 1
        self.issues.append(SafetyIssue(self.path, line, column, severity, rule, message))

    def visit_With(self, node):
        for item in node.items:
            self.context_calls.update(id(value) for value in ast.walk(item.context_expr) if isinstance(value, ast.Call))
        self.generic_visit(node)

    visit_AsyncWith = visit_With

    def visit_ExceptHandler(self, node):
        if node.type is None:
            return self._add(node, "ERROR", "BARE_EXCEPT", "Bare except hides failures.")
        if isinstance(node.type, ast.Name) and node.type.id in {"Exception", "BaseException"}:
            meaningful = [value for value in node.body if not (
                isinstance(value, ast.Expr) and isinstance(value.value, ast.Constant) and isinstance(value.value.value, str))]
            only = meaningful[0] if len(meaningful) == 1 else None
            if not meaningful or isinstance(only, (ast.Pass, ast.Continue, ast.Break)) or (
                    isinstance(only, ast.Expr) and isinstance(only.value, ast.Constant) and only.value.value is Ellipsis):
                return self._add(node, "ERROR", "SILENT_EXCEPT", f"except {node.type.id} must not be silent.")
            if isinstance(only, ast.Return) and _literalish(only.value):
                return self._add(node, "WARN", "EXCEPT_RETURN_LITERAL", "Broad exception returns only a literal sentinel.")
        self.generic_visit(node)

    def visit_Call(self, node):
        function = node.func
        if isinstance(function, ast.Name) and function.id == "print":
            self._add(node, "ERROR", "PRINT_CALL", "Use module-level logging; print() is prohibited.")
        if isinstance(function, ast.Attribute) and isinstance(function.value, ast.Name) and function.value.id in self.modules:
            call = function.attr
        else:
            call = self.functions.get(function.id) if isinstance(function, ast.Name) else None
        if call in {"run", "call", "check_call", "check_output"} and not any(keyword.arg == "timeout" for keyword in node.keywords):
            self._add(node, "ERROR", "SUBPROCESS_TIMEOUT", f"subprocess.{call}() requires timeout=.")
        elif call == "Popen" and self.path.resolve() not in self.reviewed_popen_paths:
            self._add(node, "WARN", "SUBPROCESS_POPEN", "Popen requires direct lifecycle review.")
        if id(node) not in self.context_calls:
            if _file_open(function, node):
                self._add(node, "WARN", "FILE_OPEN_WITHOUT_WITH", "File open is not managed by a context manager.")
            if isinstance(function, ast.Attribute) and function.attr in {"write_text", "write_bytes"}:
                self._add(node, "WARN", "NON_ATOMIC_WRITE", "Path write is not atomic.")
        self.generic_visit(node)


def _literalish(value):
    return (value is None or isinstance(value, ast.Constant) or isinstance(value, ast.Tuple) and all(map(_literalish, value.elts))
            or isinstance(value, (ast.List, ast.Set)) and not value.elts or isinstance(value, ast.Dict) and not value.keys
            or isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "set"
            and not value.args and not value.keywords)


def _file_open(function, node):
    if not isinstance(function, ast.Attribute):
        return isinstance(function, ast.Name) and function.id == "open"
    return function.attr == "open" and (any(keyword.arg in {"encoding", "newline", "errors", "buffering"} for keyword in node.keywords)
                                        or bool(node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)))


def _scan(path, reviewed_popen_paths, store):
    try:
        with tokenize.open(path) as handle:
            text = handle.read()
        module, syntax_error = store.python_module(path, text)
    except (OSError, UnicodeDecodeError) as exc:
        return [SafetyIssue(path, 1, 1, "ERROR", "READ_FAILED", str(exc))]
    except SyntaxError as exc:
        syntax_error = exc
    if syntax_error is not None:
        return [SafetyIssue(path, syntax_error.lineno or 1, syntax_error.offset or 1, "ERROR", "SYNTAX_ERROR", syntax_error.msg)]
    visitor = _Visitor(path, module.imports, reviewed_popen_paths)
    visitor.visit(module.tree)
    return visitor.issues


def _format(issue, root):
    try:
        path = issue.path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        path = str(issue.path)
    return f"{path}:{issue.line}:{issue.column} {issue.rule} {issue.message}"


def check_python_safety(root, inventory, store, *, fail_on_warnings, reviewed_popen_paths=frozenset()):
    files, inventory_error = inventory.python_files(root)
    if inventory_error:
        return [inventory_error], []
    issues = sorted((issue for path in files for issue in _scan(path, reviewed_popen_paths, store)),
                    key=lambda issue: (issue.path.as_posix().casefold(), issue.line, issue.column, issue.rule))
    errors = [_format(issue, root) for issue in issues if issue.severity == "ERROR"]
    warnings = [_format(issue, root) for issue in issues if issue.severity == "WARN"]
    return errors + ([f"strict warning: {warning}" for warning in warnings] if fail_on_warnings else []), warnings
