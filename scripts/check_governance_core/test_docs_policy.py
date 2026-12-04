import re
import unittest

from scripts.check_governance_core._test_support import POLICY, assert_failed, docs_fixture, records, replace, temp_root, write


class DocsPolicyTests(unittest.TestCase):
    def test_owner_declared_line_limit_bounds_every_markdown_file(self):
        with temp_root() as root:
            limit = int(re.search(r"(?m)^documentation_line_limit: ([0-9]+)$", docs_fixture(root).read_text(encoding="utf-8"))[1])
            for count, ending in ((limit, "\n"), (limit + 1, "")):
                write(root / ".hidden/guide.MD", "x\n" * (count - 1) + "x" + ending)
                self.assertEqual(count > limit, "guide.MD: documentation exceeds" in "".join(records(root, mode="docs")["docs"]["errors"]))
            for value in ("0", "1\ndocumentation_line_limit: 1"):
                replace(root / POLICY, f"documentation_line_limit: {limit}", f"documentation_line_limit: {value}")
                assert_failed(self, records(root, mode="docs")["docs"], "positive documentation_line_limit")
                replace(root / POLICY, f"documentation_line_limit: {value}", f"documentation_line_limit: {limit}")

    def test_router_frontmatter_branch_and_readme_contracts(self):
        with temp_root() as root:
            docs_fixture(root, "# Bare\n")
            replace(root / "docs/docs_index.md", "\n- ", "\n- [ghost](ghost.md) - ghost. Required when: never.\n- ")
            write(root / "docs/project/goal/stray.md", "---\ndoc_type: nonsense\nssot_owner: a\nupdate_trigger: b\n---\n")
            (root / "docs/project/goal/goal.md").unlink()
            errors = "\n".join(records(root, mode="docs")["docs"]["errors"] + records(root, mode="project_docs")["project_docs"]["errors"])
            for expected in ("child contract: ghost.md", "direct child 'stray.md'",
                             "unsupported doc_type 'nonsense'", "orphan project doc stray.md", "required project doc: docs/project/goal/goal.md",
                             "reference AGENTS.md", "launcher: -m scripts.check_governance_core", "Checks section"):
                self.assertIn(expected, errors)
        with temp_root() as root:
            replace(docs_fixture(root), "- `goal/`:", "- `../goal/`:")
            assert_failed(self, records(root, mode="project_docs")["project_docs"], "invalid required project branch")
