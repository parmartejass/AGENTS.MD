from __future__ import annotations

import ast
import tokenize
from pathlib import Path

from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory


_TIMED_CALLS = {"run", "call", "check_call", "check_output"}
# One issue: (path, line, column, severity, rule, message).
Issue = tuple[Path, int, int, str, str, str]


def _literalish(value: ast.expr | None) -> bool:
    return (value is None or isinstance(value, ast.Constant)
            or isinstance(value, ast.Tuple) and all(_literalish(item) for item in value.elts)
            or isinstance(value, (ast.List, ast.Set)) and not value.elts
            or isinstance(value, ast.Dict) and not value.keys
            or isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "set"
            and not value.args and not value.keywords)


def _file_open(node: ast.Call) -> bool:
    if isinstance(node.func, ast.Name):
        return node.func.id == "open"
    return isinstance(node.func, ast.Attribute) and node.func.attr == "open" and (
        any(keyword.arg in {"encoding", "newline", "errors", "buffering"} for keyword in node.keywords)
        or bool(node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)))


class _Visitor(ast.NodeVisitor):
    def __init__(self, path: Path, imports: tuple[ast.Import | ast.ImportFrom, ...]) -> None:
        self.path = path
        self.modules = {"subprocess"} | {alias.asname or alias.name for node in imports if isinstance(node, ast.Import)
                                         for alias in node.names if alias.name == "subprocess"}
        self.functions = {alias.asname or alias.name: alias.name for node in imports
                          if isinstance(node, ast.ImportFrom) and node.module == "subprocess"
                          for alias in node.names if alias.name in _TIMED_CALLS | {"Popen"}}
        self.issues: list[Issue] = []
        self.context_calls: set[int] = set()

    def _add(self, node: ast.AST, severity: str, rule: str, message: str) -> None:
        self.issues.append((self.path, int(getattr(node, "lineno", 1)), int(getattr(node, "col_offset", 0)) + 1,
                            severity, rule, message))

    def visit_With(self, node: ast.With | ast.AsyncWith) -> None:  # noqa: N802
        for item in node.items:
            self.context_calls.update(id(value) for value in ast.walk(item.context_expr) if isinstance(value, ast.Call))
        self.generic_visit(node)

    visit_AsyncWith = visit_With  # noqa: N815

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:  # noqa: N802
        if node.type is None:
            return self._add(node, "ERROR", "BARE_EXCEPT", "Bare except hides failures.")
        if isinstance(node.type, ast.Name) and node.type.id in {"Exception", "BaseException"}:
            body = [value for value in node.body if not (isinstance(value, ast.Expr) and isinstance(value.value, ast.Constant)
                                                         and isinstance(value.value.value, str))]
            if not body or len(body) == 1 and (isinstance(body[0], (ast.Pass, ast.Continue, ast.Break)) or (
                    isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and body[0].value.value is Ellipsis)):
                return self._add(node, "ERROR", "SILENT_EXCEPT", f"except {node.type.id} must not be silent.")
            if len(body) == 1 and isinstance(body[0], ast.Return) and _literalish(body[0].value):
                return self._add(node, "WARN", "EXCEPT_RETURN_LITERAL", "Broad exception returns only a literal sentinel.")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:  # noqa: N802
        if isinstance(node.func, ast.Name) and node.func.id == "print":
            self._add(node, "ERROR", "PRINT_CALL", "Use module-level logging; print() is prohibited.")
        if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id in self.modules:
            call: str | None = node.func.attr
        else:
            call = self.functions.get(node.func.id) if isinstance(node.func, ast.Name) else None
        if call in _TIMED_CALLS and not any(keyword.arg == "timeout" for keyword in node.keywords):
            self._add(node, "ERROR", "SUBPROCESS_TIMEOUT", f"subprocess.{call}() requires timeout=.")
        elif call == "Popen":
            self._add(node, "WARN", "SUBPROCESS_POPEN", "Popen requires direct lifecycle review.")
        if id(node) not in self.context_calls:
            if _file_open(node):
                self._add(node, "WARN", "FILE_OPEN_WITHOUT_WITH", "File open is not managed by a context manager.")
            if isinstance(node.func, ast.Attribute) and node.func.attr in {"write_text", "write_bytes"}:
                self._add(node, "WARN", "NON_ATOMIC_WRITE", "Path write is not atomic.")
        self.generic_visit(node)


def _scan(path: Path, store: DocumentStore) -> list[Issue]:
    # tokenize.open keeps the PEP 263 encoding contract; the store shares the parsed tree with the folder check.
    try:
        with tokenize.open(path) as handle:
            module, syntax_error = store.python_module(path, handle.read())
    except (OSError, UnicodeDecodeError) as exc:
        return [(path, 1, 1, "ERROR", "READ_FAILED", str(exc))]
    except SyntaxError as exc:  # an invalid encoding cookie fails while opening
        module, syntax_error = None, exc
    if module is None:
        error = syntax_error or SyntaxError("unparseable")
        return [(path, error.lineno or 1, error.offset or 1, "ERROR", "SYNTAX_ERROR", error.msg)]
    visitor = _Visitor(path, module.imports)
    visitor.visit(module.tree)
    return visitor.issues


def _format(issue: Issue, root: Path) -> str:
    path, line, column, _severity, rule, message = issue
    try:
        shown = path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        shown = str(path)
    return f"{shown}:{line}:{column} {rule} {message}"


def check_python_safety(root: Path, inventory: RepositoryInventory, store: DocumentStore, *,
                        fail_on_warnings: bool) -> tuple[list[str], list[str]]:
    files, inventory_error = inventory.python_files(root)
    if inventory_error:
        return [inventory_error], []
    issues = sorted((issue for path in files for issue in _scan(path, store)),
                    key=lambda issue: (issue[0].as_posix().casefold(), issue[1], issue[2], issue[4]))
    errors = [_format(issue, root) for issue in issues if issue[3] == "ERROR"]
    warnings = [_format(issue, root) for issue in issues if issue[3] == "WARN"]
    return errors + ([f"strict warning: {warning}" for warning in warnings] if fail_on_warnings else []), warnings
