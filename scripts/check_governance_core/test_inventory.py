from __future__ import annotations

import logging
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.check_governance_core import _inventory
from scripts.check_governance_core._test_support import write as _write
from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._repository_checks import check_repository


logger = logging.getLogger(__name__)


class PythonInventoryClassificationTests(unittest.TestCase):
    def test_excluded_descendant_root_is_scanned_instead_of_reusing_empty_slice(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hidden = root / ".tmp_hidden"
            source = hidden / "unsafe.py"
            _write(source, "print('unsafe')\n")
            inventory = RepositoryInventory(root)
            inventory.tree_entries(root)
            files, error = inventory.python_files(hidden)

        self.assertIsNone(error)
        self.assertEqual((source,), files)

    def test_directory_exclusions_do_not_hide_python_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / ".tmp_unsafe.py"
            _write(source, "print('unsafe')\n")
            files, error = RepositoryInventory(root).python_files(root)

        self.assertIsNone(error)
        self.assertEqual((source,), files)

    def test_complete_inventory_includes_formerly_excluded_content_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            python_sources = tuple(
                root / directory / "unsafe.py"
                for directory in ("build", "dist", "node_modules", ".tmp_hidden")
            )
            for source in python_sources:
                _write(source, "print('unsafe')\n")
            markdown = root / "docs/build/hidden.md"
            _write(markdown, "# Hidden\n")
            inventory = RepositoryInventory(root)

            files, python_error = inventory.python_files(root)
            markdown_files, markdown_error = inventory.markdown_files(root / "docs")

        self.assertIsNone(python_error)
        self.assertIsNone(markdown_error)
        self.assertEqual(set(python_sources), set(files))
        self.assertEqual((markdown,), markdown_files)

    def test_scan_root_outside_declared_repository_is_rejected_before_enumeration(self) -> None:
        with tempfile.TemporaryDirectory() as repository_temp, tempfile.TemporaryDirectory() as outside_temp:
            root = Path(repository_temp)
            outside = Path(outside_temp)
            inventory = RepositoryInventory(root)
            with patch.object(_inventory.os, "scandir") as scandir:
                files, error = inventory.python_files(outside)

        self.assertEqual((), files)
        self.assertIn("outside the declared repository", error or "")
        scandir.assert_not_called()

class RepositoryHygieneTests(unittest.TestCase):
    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_repository_rejects_tracked_x_data_without_overmatching_adjacent_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, timeout=10)
            prohibited = root / "X-Bookmarks Import/data/bookmarks.json"
            adjacent = root / "X-Bookmarks Import/database/fixture.json"
            _write(root / ".gitignore", "X-Bookmarks Import/data/\n")
            _write(prohibited, "{}\n")
            _write(adjacent, "{}\n")
            subprocess.run(
                ["git", "add", ".gitignore", adjacent.relative_to(root)],
                cwd=root,
                check=True,
                capture_output=True,
                timeout=10,
            )
            subprocess.run(
                ["git", "add", "-f", prohibited.relative_to(root)],
                cwd=root,
                check=True,
                capture_output=True,
                timeout=10,
            )

            errors = check_repository(
                root,
                DocumentStore(),
                RepositoryInventory(root),
                enforce_tracked_ignored=True,
            )

        self.assertTrue(any("Tracked local-only/ignored file" in error for error in errors), errors)
        self.assertFalse(any("database/fixture.json" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
