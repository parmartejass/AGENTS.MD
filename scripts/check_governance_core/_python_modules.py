from __future__ import annotations

import ast
from dataclasses import dataclass


@dataclass(frozen=True)
class PythonModule:
    tree: ast.Module
    imports: tuple[ast.Import | ast.ImportFrom, ...]


def parse_python(text: str, filename: str) -> tuple[PythonModule | None, SyntaxError | None]:
    """Parse one decoded Python source and index its import statements in ``ast.walk`` order."""

    try:
        tree = ast.parse(text, filename=filename)
    except SyntaxError as exc:
        return None, exc
    return PythonModule(tree, tuple(node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom)))), None
