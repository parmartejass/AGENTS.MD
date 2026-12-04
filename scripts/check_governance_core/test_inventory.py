from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.check_governance_core import _inventory
from scripts.check_governance_core._test_support import write
from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._repository_checks import check_repository


class InventoryTests(unittest.TestCase):
    def test_hidden_and_build_content_is_inventoried(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sources = tuple(root / directory / "unsafe.py" for directory in ("build", "dist", "node_modules", ".tmp_hidden"))
            for source in (*sources, root / ".tmp_unsafe.py"):
                write(source, "print('unsafe')\n")
            write(root / "docs/build/hidden.md", "# Hidden\n")
            inventory = RepositoryInventory(root)
            self.assertEqual((set(sources) | {root / ".tmp_unsafe.py"}, None),
                             (set(inventory.python_files(root)[0]), inventory.python_files(root)[1]))
            self.assertEqual(((root / "docs/build/hidden.md",), None), inventory.markdown_files(root / "docs"))
            # A descendant root is served from the cached ancestor walk, never an empty slice.
            self.assertEqual(((sources[3],), None), inventory.python_files(root / ".tmp_hidden"))

    def test_scan_root_outside_declared_repository_is_rejected_before_enumeration(self) -> None:
        with tempfile.TemporaryDirectory() as repository_temp, tempfile.TemporaryDirectory() as outside_temp:
            with patch.object(_inventory.os, "scandir") as scandir:
                files, error = RepositoryInventory(Path(repository_temp)).python_files(Path(outside_temp))
        self.assertEqual((), files)
        self.assertIn("outside the declared repository", error or "")
        scandir.assert_not_called()

    @unittest.skipIf(shutil.which("git") is None, "git is unavailable")
    def test_repository_rejects_tracked_x_data_without_overmatching_adjacent_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            git = ("git", "-C", str(root))
            subprocess.run([*git, "init"], check=True, capture_output=True, timeout=10)
            write(root / ".gitignore", "X-Bookmarks Import/data/\n")
            write(root / "X-Bookmarks Import/data/bookmarks.json", "{}\n")
            write(root / "X-Bookmarks Import/database/fixture.json", "{}\n")
            subprocess.run([*git, "add", ".gitignore", "X-Bookmarks Import/database/fixture.json"], check=True, capture_output=True, timeout=10)
            subprocess.run([*git, "add", "-f", "X-Bookmarks Import/data/bookmarks.json"], check=True, capture_output=True, timeout=10)
            errors = check_repository(root, DocumentStore(), RepositoryInventory(root), enforce_tracked_ignored=True)
        self.assertTrue(any("Tracked local-only/ignored file" in error for error in errors), errors)
        self.assertFalse(any("database/fixture.json" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
