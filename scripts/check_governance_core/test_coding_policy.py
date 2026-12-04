from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core._test_support import install_foundations, write
from scripts.check_governance_core import run_checks


def _policy(path: Path, declaration: str) -> None:
    write(path, "---\ndoc_type: policy\nssot_owner: fixture\nupdate_trigger: fixture changes\n"
          "---\n\n# Coding fixture\n\n" + declaration + "\n")


def _fixture(root: Path) -> tuple[dict[str, str], Path]:
    declared = install_foundations(root)
    write(root / "docs/project/architecture/architecture.md",
          "<!-- governance-core-python-root: scripts -->\n")
    write(root / "scripts/example/__init__.py", "__all__ = []\n")
    write(root / "scripts/example/_sized.py", "VALUE = 1\n" * 7)
    return declared, root / declared["coding_principles"]


def _folder_result(root: Path, *, strict: bool = False) -> dict:
    result = run_checks({"repo_root": root, "governance_root": root,
                         "fail_on_safety_warnings": strict})
    return next(record for record in result["checks"] if record["id"] == "folder_architecture")


class CodingPolicyTests(unittest.TestCase):
    def test_owner_change_controls_warning_without_a_checker_default(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _declared, policy = _fixture(root)
            _policy(policy, "code_decomposition_review_lines: 7")
            at_limit = _folder_result(root)
            self.assertEqual("PASSED", at_limit["status"], at_limit)
            self.assertEqual([], at_limit["warnings"])
            write(policy, policy.read_text(encoding="utf-8").replace(
                "code_decomposition_review_lines: 7", "code_decomposition_review_lines: 6"))
            above_limit = _folder_result(root, strict=True)
            self.assertEqual("PASSED", above_limit["status"], above_limit)
            self.assertEqual(
                ["Python file exceeds the 6-line decomposition review trigger: "
                 "scripts/example/_sized.py (7 lines)"],
                above_limit["warnings"],
            )


    def test_invalid_declarations_fail_explicitly_and_preserve_input(self) -> None:
        cases = (
            "", "code_decomposition_review_lines: nope", "code_decomposition_review_lines: 0",
            "code_decomposition_review_lines: -1", "code_decomposition_review_lines: +1",
            "code_decomposition_review_lines: 01", "code_decomposition_review_lines:1",
            "code_decomposition_review_lines: 1 ", " code_decomposition_review_lines: 1",
            "code_decomposition_review_lines = 1",
            "code_decomposition_review_lines: 1\ncode_decomposition_review_lines: 2",
        )
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _declared, policy = _fixture(root)
            for declaration in cases:
                with self.subTest(declaration=declaration):
                    _policy(policy, declaration)
                    original = policy.read_bytes()
                    result = _folder_result(root)
                    self.assertEqual("FAILED", result["status"], result)
                    self.assertEqual(["Coding principles must declare exactly one positive "
                                      "code_decomposition_review_lines"], result["errors"])
                    self.assertEqual([], result["warnings"])
                    self.assertEqual(original, policy.read_bytes())

if __name__ == "__main__":
    unittest.main()
