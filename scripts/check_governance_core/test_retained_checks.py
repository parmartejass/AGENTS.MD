from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core._test_support import REPOSITORY_ROOT, write as _write
from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._python_safety import check_python_safety
from scripts.check_governance_core._repository_checks import check_repository
from scripts.check_governance_core import run_checks


class RetainedCheckTests(unittest.TestCase):
    def test_python_safety_retains_error_and_warning_policy(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write(
                root / "unsafe.py",
                "import subprocess\nprint('x')\nsubprocess.run(['x'])\n",
            )
            errors, warnings = check_python_safety(root, RepositoryInventory(root), DocumentStore(), fail_on_warnings=False)
            self.assertEqual([], warnings)
            self.assertTrue(any("PRINT_CALL" in error for error in errors), errors)
            self.assertTrue(any("SUBPROCESS_TIMEOUT" in error for error in errors), errors)

    def test_python_safety_strict_mode_promotes_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write(root / "warning.py", "from pathlib import Path\nPath('x').write_text('unsafe')\n")
            errors, warnings = check_python_safety(root, RepositoryInventory(root), DocumentStore(), fail_on_warnings=True)
            self.assertTrue(any("NON_ATOMIC_WRITE" in warning for warning in warnings), warnings)
            self.assertTrue(any(error.startswith("strict warning:") for error in errors), errors)

    def test_unreviewed_popen_remains_a_strict_warning(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write(root / "warning.py", "import subprocess\nsubprocess.Popen(['x'])\n")
            errors, warnings = check_python_safety(root, RepositoryInventory(root), DocumentStore(), fail_on_warnings=True)
            self.assertTrue(any("SUBPROCESS_POPEN" in warning for warning in warnings), warnings)
            self.assertTrue(any(error.startswith("strict warning:") for error in errors), errors)

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_python_safety_scans_untracked_files_in_git_worktree(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, timeout=10)
            _write(root / "untracked.py", "print('unsafe')\n")
            errors, _warnings = check_python_safety(root, RepositoryInventory(root), DocumentStore(), fail_on_warnings=False)
            self.assertTrue(any("PRINT_CALL" in error for error in errors), errors)

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_public_api_rejects_governance_root_outside_repository(self) -> None:
        governance_root = REPOSITORY_ROOT
        with tempfile.TemporaryDirectory() as temp:
            repo_root = Path(temp)
            subprocess.run(["git", "init"], cwd=repo_root, check=True, capture_output=True, timeout=10)
            _write(repo_root / "unsafe.py", "print('unsafe target')\n")
            _write(repo_root / "README.md", "# Test\n")
            result = run_checks({"repo_root": str(repo_root), "governance_root": str(governance_root)})
            self.assertEqual("FAILED_VALIDATION", result["status"], result)
            self.assertEqual([], result["checks"])
            self.assertTrue(any("outside the declared repository" in error for error in result["errors"]), result)

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_unicode_tracked_secret_path_is_not_hidden_by_git_quoting(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, timeout=10)
            secret = root / "é/.env"
            _write(secret, "TOKEN=example\n")
            subprocess.run(["git", "add", secret.relative_to(root).as_posix()], cwd=root, check=True, capture_output=True, timeout=10)
            errors = check_repository(root, DocumentStore(), RepositoryInventory(root))
            self.assertTrue(any("Tracked secret-like file" in error for error in errors), errors)

if __name__ == "__main__":
    unittest.main()
