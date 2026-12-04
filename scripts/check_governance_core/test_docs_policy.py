import logging
import re
import unittest
from time import perf_counter

from scripts.check_governance_core._docs_checks import _required_project_paths, check_docs
from scripts.check_governance_core._documents import DocumentStore, parse_markdown, primary_leaf_filename, router_filename
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._test_support import (REPOSITORY_ROOT, docs_fixture, docs_result, live_principles_section,
    temp_root, write)


class DocsPolicyTests(unittest.TestCase):
    def test_live_docs_check_reports_its_fp03_timing(self):
        target_ms = int(re.search(r"within ([0-9]+) milliseconds", live_principles_section()).group(1))
        started = perf_counter()
        result = check_docs(REPOSITORY_ROOT, REPOSITORY_ROOT, DocumentStore(), RepositoryInventory(REPOSITORY_ROOT))
        elapsed_ms = (perf_counter() - started) * 1000  # cold store and inventory; reporting and runner setup are uninstrumented
        logging.getLogger(__name__).warning("FP-03 operation=docs_check target_ms=%s elapsed_ms=%.1f outcome=%s",
                                            target_ms, elapsed_ms, "UNMET" if elapsed_ms > target_ms else "MET")
        self.assertEqual(([], []), result)

    def test_every_markdown_location_obeys_the_owner_boundary(self):
        locations = ("guide.MD", ".hidden/docs/agents/template.md")
        for relative in locations:
            with self.subTest(relative=relative), temp_root() as root:
                _policy, limit = docs_fixture(root)
                path = root / relative
                for ending in ("\n", ""):
                    for count in (limit, limit + 1):
                        write(path, "x\n" * (count - 1) + "x" + ending)
                        result = docs_result(root)
                        size_errors = [error for error in result["errors"] if "documentation exceeds" in error]
                        self.assertEqual(count > limit, bool(size_errors), result)
                        if count > limit:
                            self.assertIn(str(path), "\n".join(size_errors), result)

    def test_missing_malformed_duplicate_and_nonpositive_limits_fail(self):
        key = "documentation_line_limit"
        for replacement in ("", *(f"{key}: {value}" for value in ("nope", "0", "01", f"1\n{key}: 2")), f" {key}: 1"):
            with self.subTest(replacement=replacement), temp_root() as root:
                policy, _limit = docs_fixture(root)
                write(policy, re.sub(r"(?m)^documentation_line_limit: .+$", replacement, policy.read_text(encoding="utf-8")))
                result = docs_result(root)
                self.assertEqual("FAILED", result["status"], result)
                self.assertIn("exactly one positive documentation_line_limit", "\n".join(result["errors"]), result)

    def test_required_branches_and_optional_agency_references(self):
        with temp_root() as root:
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
                self.assertIn(relative, "\n".join(result["errors"]), result)
                write(target, saved)

    def test_invalid_required_branch_declarations_fail_without_tracebacks(self):
        cases = ("- `../escape/`: unsafe", "- `nested/child/`: unsafe",
                 "- `repeat/`: first\n- `repeat/`: duplicate", "- missing/: malformed", "")
        for body in cases:
            with self.subTest(body=body), temp_root() as root:
                policy, _limit = docs_fixture(root)
                value = policy.read_text(encoding="utf-8")
                value = re.sub(r"(?ms)^## Required project-doc branches\n.*?(?=^## )", "## Required project-doc branches\n" + body + "\n\n", value)
                write(policy, value)
                result = docs_result(root, mode="project_docs")
                self.assertEqual("FAILED", result["status"], result)
                self.assertIn("Docs policy", "\n".join(result["errors"]), result)
                self.assertNotIn("unexpectedly", "\n".join(result["errors"]), result)

    def test_docs_check_rejects_dead_router_target_and_invalid_doc_type(self):
        with temp_root() as root:
            docs_fixture(root)
            write(root / "docs/docs_index.md", "# Docs\n\n- [docs](docs.md) - docs. Required when: reading docs.\n- [ghost](ghost.md) - ghost. Required when: reading ghost.\n")
            write(root / "docs/docs.md", "---\ndoc_type: nonsense\nssot_owner: owner\nupdate_trigger: changes\n---\n\n# Docs\n")
            errors, _warnings = check_docs(root, root, DocumentStore(), RepositoryInventory(root))
            self.assertIn("ghost.md", "\n".join(errors), errors)
            self.assertIn("unsupported doc_type", "\n".join(errors), errors)
        self.assertEqual(("guide_index.md", "evidence.md", "x.md"),
                         (router_filename("01-guide"), primary_leaf_filename("2026-01-02-run"), primary_leaf_filename("x")))

