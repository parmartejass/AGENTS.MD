import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core._test_support import write
from scripts.check_governance_core._inventory import RepositoryInventory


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
                             (set(inventory.files(root, ".py")[0]), inventory.files(root, ".py")[1]))
            self.assertEqual(((root / "docs/build/hidden.md",), None), inventory.files(root / "docs", ".md"))
            # A descendant root is served from the cached ancestor walk, never an empty slice.
            self.assertEqual(((sources[3],), None), inventory.files(root / ".tmp_hidden", ".py"))

