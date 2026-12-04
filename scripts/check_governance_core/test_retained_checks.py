import shutil
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.check_governance_core import _inventory
from scripts.check_governance_core._test_support import REPOSITORY_ROOT, temp_root, write
from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._python_safety import check_python_safety
from scripts.check_governance_core._repository_checks import check_repository
from scripts.check_governance_core import run_checks


def git_init(root: Path) -> None:
    subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, timeout=10)


def safety(source: str, *, strict: bool, git: bool = False) -> tuple[list[str], list[str]]:
    with temp_root() as root:
        if git:
            git_init(root)
        write(root / "module.py", source)
        return check_python_safety(root, RepositoryInventory(root), DocumentStore(), fail_on_warnings=strict)


class RetainedCheckTests(unittest.TestCase):
    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_python_safety_retains_error_policy_for_untracked_files(self):
        errors, warnings = safety("import subprocess\nprint('x')\nsubprocess.run(['x'])\n", strict=False, git=True)
        self.assertEqual([], warnings)
        for rule in ("PRINT_CALL", "SUBPROCESS_TIMEOUT"):
            self.assertIn(rule, "\n".join(errors), errors)

    def test_python_safety_strict_mode_promotes_warnings(self):
        for source, rule in (("from pathlib import Path\nPath('x').write_text('unsafe')\n", "NON_ATOMIC_WRITE"),
                             ("import subprocess\nsubprocess.Popen(['x'])\n", "SUBPROCESS_POPEN")):
            with self.subTest(rule=rule):
                errors, warnings = safety(source, strict=True)
                self.assertIn(rule, "\n".join(warnings), warnings)
                self.assertTrue(any(error.startswith("strict warning:") for error in errors), errors)

    def test_broad_handler_policy(self):
        handler = "def {name}():\n    for _item in (1,):\n        try:\n            raise RuntimeError()\n        except {kind}:\n            {body}\n"
        cases = (("Exception", "continue", "SILENT_EXCEPT"), ("BaseException", "...", "SILENT_EXCEPT"),
                 ("Exception", "return set()", "EXCEPT_RETURN_LITERAL"), ("BaseException", "return {}", "EXCEPT_RETURN_LITERAL"))
        errors, warnings = safety("".join(handler.format(name=f"case_{index}", kind=kind, body=body)
                                          for index, (kind, body, _rule) in enumerate(cases)), strict=False)
        self.assertEqual([rule for *_kind, rule in cases], [issue.split()[1] for issue in errors + warnings], (errors, warnings))
        explicit = ("import logging\nlogger = logging.getLogger(__name__)\n"
                    + handler.format(name="explicit", kind="Exception", body="logger.exception('failed')\n            raise"))
        self.assertEqual(([], []), safety(explicit, strict=False))

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_public_api_rejects_governance_root_outside_repository(self):
        with temp_root() as repo_root:
            git_init(repo_root)
            write(repo_root / "README.md", "# Test\n")
            with patch.object(_inventory.os, "scandir") as scandir:
                result = run_checks({"repo_root": str(repo_root), "governance_root": str(REPOSITORY_ROOT)})
            scandir.assert_not_called()
            self.assertEqual(("FAILED_VALIDATION", []), (result["status"], result["checks"]), result)
            self.assertIn("outside the declared repository", "\n".join(result["errors"]), result)

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_git_and_tree_inventory_stop_at_their_bounds(self):
        with temp_root() as root:
            git_init(root)
            for name, expected in (("MAX_GIT_STDOUT_BYTES", "output exceeded 0 bytes"), ("GIT_TIMEOUT_SECONDS", "timed out after 0 seconds")):
                with self.subTest(name=name), patch.object(_inventory, name, 0):
                    self.assertIn(expected, RepositoryInventory(root).git_paths(root, "rev-parse", "--git-dir")[1] or "")
            with patch.object(_inventory, "MAX_INVENTORY_SECONDS", -1):
                self.assertIn("exceeded -1.0 seconds", RepositoryInventory(root).files(root, ".py")[1] or "")

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_tracked_state_rules_match_exact_paths(self):
        with temp_root() as root:
            git_init(root)
            write(root / ".gitignore", "X-Bookmarks Import/data/\n")
            for relative in ("é/.env", "X-Bookmarks Import/data/bookmarks.json", "X-Bookmarks Import/database/fixture.json"):
                write(root / relative, "{}\n")
            write(root / "docs/a.md", "ok\n\ue200cite\n")
            subprocess.run(["git", "add", "-f", "."], cwd=root, check=True, capture_output=True, timeout=10)
            errors = check_repository(root, DocumentStore(), RepositoryInventory(root), enforce_tracked_ignored=True)
        self.assertEqual(["Unresolved citation token in docs/a.md:2", "Tracked secret-like file: é/.env",
                          "Tracked local-only/ignored file: X-Bookmarks Import/data/bookmarks.json"],
                         sorted(errors, reverse=True), errors)

