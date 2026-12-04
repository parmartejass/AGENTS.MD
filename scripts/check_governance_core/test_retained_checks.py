import os
import shutil
import subprocess
import unittest
from unittest.mock import patch

from scripts.check_governance_core import _git_capture, _inventory
from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._python_safety import check_python_safety
from scripts.check_governance_core._repository_checks import check_repository
from scripts.check_governance_core._test_support import temp_root, write


def safety(source):
    with temp_root() as root:
        write(root / "module.py", source)
        errors, warnings = check_python_safety(root, RepositoryInventory(root), DocumentStore(), fail_on_warnings=True)
        return [issue.split()[1] for issue in errors[:len(errors) - len(warnings)] + warnings], errors[len(errors) - len(warnings):] == [
            f"strict warning: {warning}" for warning in warnings]


class RetainedCheckTests(unittest.TestCase):
    def test_python_safety_rules_and_strict_warnings(self):
        handlers = "".join(f"def case_{index}():\n    try:\n        pass\n    except{kind}:\n        {body}\n" for index, (kind, body) in enumerate(
            ((" Exception", "pass"), (" BaseException", "..."), ("", "pass"), (" Exception", "return set()"), (" BaseException", "return {}"),
             (" Exception", "raise"))))
        source = ("import subprocess as sp\nfrom subprocess import run as go\nfrom pathlib import Path\nprint('x')\nsp.run(['x'])\ngo(['x'])\n"
                  "Path('x').write_text('y')\nsp.Popen(['x'])\nopen('x')\nwith open('x'):\n    pass\n" + handlers)
        self.assertEqual((["PRINT_CALL", "SUBPROCESS_TIMEOUT", "SUBPROCESS_TIMEOUT", "SILENT_EXCEPT", "SILENT_EXCEPT", "BARE_EXCEPT",
                           "NON_ATOMIC_WRITE", "SUBPROCESS_POPEN", "FILE_OPEN_WITHOUT_WITH", "EXCEPT_RETURN_LITERAL", "EXCEPT_RETURN_LITERAL"], True),
                         safety(source))
        self.assertEqual((["SYNTAX_ERROR"], True), safety("def (\n"))

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_tracked_state_rules_match_exact_paths(self):
        with temp_root() as root:
            self.assertEqual([f"Repository checks require a Git worktree: {root.resolve()}"],
                             check_repository(root, DocumentStore(), RepositoryInventory(root)))
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, timeout=10)
            for relative, body in ((".gitignore", "data/\n"), ("é/.env", ""), ("data/bookmarks.json", ""),
                                   ("x/__pycache__/a.pyc", ""), ("api_token.yaml", ""), ("docs/a.md", "ok\n\ue200cite\n")):
                write(root / relative, body)
            subprocess.run(["git", "add", "-f", "."], cwd=root, check=True, capture_output=True, timeout=10)
            errors = check_repository(root, DocumentStore(), RepositoryInventory(root), enforce_tracked_ignored=True)
        self.assertEqual(["Tracked secret-like file: api_token.yaml", "Tracked local-only/ignored file: data/bookmarks.json",
                          "Tracked generated/noise file: x/__pycache__/a.pyc", "Tracked secret-like file: é/.env",
                          "Unresolved citation token in docs/a.md:2"], errors)

    def test_hidden_build_files_are_inventoried_and_revalidated(self):
        for kind, expected in (("replaced", "changed during cached inventory"), ("hardlink", "must not be an alias"), ("fifo", "not a regular file")):
            with self.subTest(kind=kind), temp_root() as root:
                source, inventory = root / ".tmp/build/cached.py", RepositoryInventory(root)
                write(source, "original\n")
                self.assertEqual(((source,), None), inventory.python_files(root))
                source.replace(root / "previous.txt")
                {"replaced": lambda: write(source, "replacement\n"), "hardlink": lambda: os.link(root / "previous.txt", source),
                 "fifo": lambda: os.mkfifo(source)}[kind]()
                self.assertIn(expected, inventory.python_files(root)[1] or "")

    def test_tree_rejects_aliases_and_stops_at_its_bounds(self):
        with temp_root() as root:
            (root / "link").symlink_to(write(root / "real/a.md", "") or root / "real", target_is_directory=True)
            self.assertIn("does not permit directory symlinks or aliases", RepositoryInventory(root).tree_entries(root)[1])
            (root / "link").unlink()
            for name, value, expected in (("MAX_VISITED_ENTRIES", 0, "exceeded 0 entries"), ("MAX_INVENTORY_SECONDS", -1, "exceeded -1.0 seconds")):
                with patch.object(_inventory, name, value):
                    self.assertEqual(((), f"Repository tree inventory {expected}"), RepositoryInventory(root).tree_entries(root))

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_git_inventory_stops_at_its_bounds(self):
        with temp_root() as root:
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, timeout=10)
            for name, expected in (("MAX_STDOUT_BYTES", "Git inventory stdout exceeded 0 bytes"), ("TIMEOUT_SECONDS", "timed out after 0 seconds")):
                with self.subTest(name=name), patch.object(_git_capture, name, 0):
                    self.assertIn(expected, RepositoryInventory._git_paths(root, ["rev-parse", "--git-dir"], "probe")[1] or "")
