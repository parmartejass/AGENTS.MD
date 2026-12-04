from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core._test_support import REPOSITORY_ROOT, write
from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._python_safety import check_python_safety
from scripts.check_governance_core._repository_checks import check_repository
from scripts.check_governance_core import run_checks


def git_init(root: Path) -> None:
    subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, timeout=10)


def safety(source: str, *, strict: bool, git: bool = False) -> tuple[list[str], list[str]]:
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        if git:
            git_init(root)
        write(root / "module.py", source)
        return check_python_safety(root, RepositoryInventory(root), DocumentStore(), fail_on_warnings=strict)


class RetainedCheckTests(unittest.TestCase):
    def test_python_safety_retains_error_and_warning_policy(self) -> None:
        errors, warnings = safety("import subprocess\nprint('x')\nsubprocess.run(['x'])\n", strict=False)
        self.assertEqual([], warnings)
        for rule in ("PRINT_CALL", "SUBPROCESS_TIMEOUT"):
            self.assertTrue(any(rule in error for error in errors), errors)

    def test_python_safety_strict_mode_promotes_warnings(self) -> None:
        for source, rule in (("from pathlib import Path\nPath('x').write_text('unsafe')\n", "NON_ATOMIC_WRITE"),
                             ("import subprocess\nsubprocess.Popen(['x'])\n", "SUBPROCESS_POPEN")):
            with self.subTest(rule=rule):
                errors, warnings = safety(source, strict=True)
                self.assertTrue(any(rule in warning for warning in warnings), warnings)
                self.assertTrue(any(error.startswith("strict warning:") for error in errors), errors)

    def test_broad_handler_policy(self) -> None:
        handler = "def {name}():\n    for _item in (1,):\n        try:\n            raise RuntimeError()\n        except {kind}:\n            {body}\n"
        silent = "".join(handler.format(name=f"case_{index}", kind=kind, body=body) for index, (kind, body) in
                         enumerate((("Exception", "continue"), ("BaseException", "break"), ("Exception", "..."))))
        sentinels = "".join(handler.format(name=f"case_{index}", kind=kind, body=body) for index, (kind, body) in
                            enumerate((("Exception", "return []"), ("BaseException", "return {}"), ("Exception", "return set()"))))
        explicit = ("import logging\nlogger = logging.getLogger(__name__)\n"
                    + handler.format(name="explicit", kind="Exception", body="logger.exception('failed')\n            raise"))
        errors, warnings = safety(silent, strict=False)
        self.assertEqual(([], 3), (warnings, sum("SILENT_EXCEPT" in error for error in errors)), errors)
        errors, warnings = safety(sentinels, strict=False)
        self.assertEqual(([], 3), (errors, sum("EXCEPT_RETURN_LITERAL" in warning for warning in warnings)), warnings)
        self.assertEqual(([], []), safety(explicit, strict=False))

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_python_safety_scans_untracked_files_in_git_worktree(self) -> None:
        errors, _warnings = safety("print('unsafe')\n", strict=False, git=True)
        self.assertTrue(any("PRINT_CALL" in error for error in errors), errors)

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_public_api_rejects_governance_root_outside_repository(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            repo_root = Path(temp)
            git_init(repo_root)
            write(repo_root / "README.md", "# Test\n")
            result = run_checks({"repo_root": str(repo_root), "governance_root": str(REPOSITORY_ROOT)})
            self.assertEqual(("FAILED_VALIDATION", []), (result["status"], result["checks"]), result)
            self.assertTrue(any("outside the declared repository" in error for error in result["errors"]), result)

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_unicode_tracked_secret_path_is_not_hidden_by_git_quoting(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            git_init(root)
            write(root / "é/.env", "TOKEN=example\n")
            subprocess.run(["git", "add", "é/.env"], cwd=root, check=True, capture_output=True, timeout=10)
            errors = check_repository(root, DocumentStore(), RepositoryInventory(root))
            self.assertTrue(any("Tracked secret-like file" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
