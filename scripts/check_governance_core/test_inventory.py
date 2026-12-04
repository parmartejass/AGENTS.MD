import os
import unittest

from scripts.check_governance_core._test_support import temp_root, write
from scripts.check_governance_core._inventory import RepositoryInventory


class InventoryTests(unittest.TestCase):
    def test_hidden_and_build_content_is_inventoried(self):
        with temp_root() as root:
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


    def test_reused_family_revalidates_identity_type_and_aliases(self):
        for kind, expected in (("replaced", "changed during cached inventory"), ("hardlink", "must not be an alias"),
                               ("directory", "not a regular file"), ("symlink", "an alias, or traverses an alias")):
            with self.subTest(kind=kind), temp_root() as root:
                source, inventory = root / "cached.md", RepositoryInventory(root)
                write(source, "original\n")
                self.assertEqual(((source,), None), inventory.files(root, ".md"))
                source.replace(root / "previous.txt")
                {"replaced": lambda: write(source, "replacement\n"), "hardlink": lambda: os.link(root / "previous.txt", source),
                 "directory": source.mkdir, "symlink": lambda: source.symlink_to(root / "previous.txt")}[kind]()
                self.assertIn(expected, inventory.files(root, ".md")[1] or "")
