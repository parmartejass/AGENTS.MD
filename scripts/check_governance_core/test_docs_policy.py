from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core._docs_checks import _required_project_paths, check_docs
from scripts.check_governance_core._documents import DocumentStore, declared_doc_types, parse_markdown, router_targets
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._test_support import docs_fixture, docs_result, write


class DocsPolicyTests(unittest.TestCase):
    def test_every_markdown_location_obeys_the_owner_boundary(self) -> None:
        locations = ("AGENTS.md", "report.md", "guide.MD", ".hidden/untracked.md",
                     "ignored/report.md", ".governance/report.md", "docs/agents/governance/documentation/template.md")
        for relative in locations:
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                _policy, limit = docs_fixture(root)
                path = root / relative
                for ending in ("\n", ""):
                    for count in (limit, limit + 1):
                        write(path, "x\n" * (count - 1) + "x" + ending)
                        result = docs_result(root)
                        size_errors = [error for error in result["errors"] if "documentation exceeds" in error]
                        self.assertEqual(count > limit, bool(size_errors), result)
                        if count > limit:
                            self.assertTrue(any(str(path) in error for error in size_errors), result)

    def test_missing_malformed_duplicate_and_nonpositive_limits_fail(self) -> None:
        for replacement in ("", "documentation_line_limit: nope", "documentation_line_limit: 0",
                            "documentation_line_limit: -1", "documentation_line_limit: 1\ndocumentation_line_limit: 2"):
            with self.subTest(replacement=replacement), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                policy, _limit = docs_fixture(root)
                write(policy, re.sub(r"(?m)^documentation_line_limit: .+$", replacement, policy.read_text(encoding="utf-8")))
                result = docs_result(root)
                self.assertEqual("FAILED", result["status"], result)
                self.assertTrue(any("exactly one positive documentation_line_limit" in error for error in result["errors"]), result)

    def test_required_branches_and_optional_agency_references(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            policy, _limit = docs_fixture(root)
            agents = root / "AGENTS.md"
            write(agents, agents.read_text(encoding="utf-8") + "\n## Documentation SSOT Policy (Hard Gate)\n- `docs/project/unrequested/unrequested.md`\n")
            self.assertEqual("PASSED", docs_result(root, mode="project_docs")["status"])
            required, errors = _required_project_paths(parse_markdown(policy.read_text(encoding="utf-8")))
            self.assertEqual([], errors)
            for relative in required[:3]:
                target = root / relative
                saved = target.read_bytes()
                target.unlink()
                result = docs_result(root, mode="project_docs")
                self.assertEqual("FAILED", result["status"], result)
                self.assertTrue(any(relative in error for error in result["errors"]), result)
                write(target, saved)

    def test_invalid_required_branch_declarations_fail_without_tracebacks(self) -> None:
        cases = ("- `../escape/`: unsafe", "- `nested/child/`: unsafe", "- `bad\\name/`: unsafe",
                 "- `repeat/`: first\n- `repeat/`: duplicate", "- missing/: malformed", "")
        for body in cases:
            with self.subTest(body=body), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                policy, _limit = docs_fixture(root)
                value = policy.read_text(encoding="utf-8")
                value = re.sub(r"(?ms)^## Required project-doc branches\n.*?(?=^## )", "## Required project-doc branches\n" + body + "\n\n", value)
                write(policy, value)
                result = docs_result(root, mode="project_docs")
                self.assertEqual("FAILED", result["status"], result)
                self.assertTrue(any("Docs policy" in error for error in result["errors"]), result)
                self.assertFalse(any("unexpectedly" in error for error in result["errors"]), result)

    def test_router_target_and_doc_type_contract_helpers_reject_invalid_values(self) -> None:
        router = parse_markdown("# Router\n\n- [ghost](ghost.md) - route. Required when: needed.\n")
        targets, errors = router_targets(router)
        self.assertEqual(["ghost.md"], targets)
        self.assertEqual([], errors)
        policy = "doc_type: policy|reference|runbook|playbook|decision|generated\n"
        self.assertNotIn("nonsense", declared_doc_types(policy))

    def test_docs_check_rejects_dead_router_target_and_invalid_doc_type(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            docs_fixture(root)
            write(root / "docs/docs_index.md", "# Docs\n\n- [docs](docs.md) - docs. Required when: reading docs.\n- [ghost](ghost.md) - ghost. Required when: reading ghost.\n")
            write(root / "docs/docs.md", "---\ndoc_type: nonsense\nssot_owner: owner\nupdate_trigger: changes\n---\n\n# Docs\n")
            errors, _warnings = check_docs(root, root, DocumentStore(), RepositoryInventory(root))
            self.assertTrue(any("ghost.md" in error for error in errors), errors)
            self.assertTrue(any("unsupported doc_type" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
