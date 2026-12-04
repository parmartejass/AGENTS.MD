import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.check_governance_core import resolve_documents, run_checks
from scripts.check_governance_core._test_support import (REPOSITORY_ROOT, governance_fixture, live_principles_section, manifest_text,
    records, write)


class PublicApiContractTests(unittest.TestCase):
    def test_principles_structure_reports_failures_through_governance_only(self) -> None:
        source = live_principles_section()
        block = re.search(r"(?ms)^<!-- fundamental-principles:start -->\n.*?^<!-- fundamental-principles:end -->$", source)
        assert block is not None
        entries = re.findall(r"(?m)^### FP-[0-9]{2}$", block.group(0))
        declaration = re.search(r"`### FP-([0-9]{2})` through `### FP-([0-9]{2})`", source)
        assert declaration is not None
        owner_range = source[:source.rindex(entries[-1])] + "<!-- fundamental-principles:end -->\n"
        owner_range = re.sub(r"(?m)^MUST .+$", "MUST retain this synthetic structural witness.", owner_range.replace(
            declaration.group(0), f"`### FP-{declaration.group(1)}` through `{entries[-2]}`"))
        cases = {
            "valid": source,
            "valid_owner_declared_range_without_policy_text": owner_range,
            "missing_block": source.replace(block.group(0), ""),
            "duplicate_id": source.replace(entries[1] + "\n", entries[0] + "\n"),
            "non_must": source.replace("\nMUST ", "\nSHOULD ", 1),
            "missing_tail": source[:source.rindex(entries[-1])] + "<!-- fundamental-principles:end -->\n",
            "fenced_paragraph": source.replace("\nMUST ", "\n```md\nMUST ", 1),
            "missing_declaration": source.replace(declaration.group(0), ""),
            "reversed_declaration": source.replace(declaration.group(0),
                f"`### FP-{declaration.group(2)}` through `### FP-{declaration.group(1)}`"),
        }
        for name, value in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                governance_fixture(root)
                agents = root / "AGENTS.md"
                write(agents, agents.read_text(encoding="utf-8").replace(source, value))
                request = {"repo_root": str(root), "governance_root": str(root)}
                record = records(root)["governance"]
                valid = name.startswith("valid")
                self.assertEqual(valid, record["status"] == "PASSED", record)
                self.assertEqual(valid, not any("Fundamental Principles" in error for error in record["errors"]), record)
                self.assertEqual(["AGENTS.md", "Orchestration.md"], resolve_documents(request)["documents"])

    def test_public_failure_envelopes_preserve_status_diagnostics_and_order(self) -> None:
        root_cases = (({"repo_root": 42}, "repo_root must be a path string, Path, or null"),
            ({"governance_root": " "}, "governance_root must not be empty when provided"))
        for function, provider, internal_label in ((run_checks, "execute", "governance-check failure"),
            (resolve_documents, "resolve_documents_request", "governance-document resolution failure")):
            cases = [(None, "request must be a mapping"), ({"z": 1, "a": 1}, "unsupported request key(s): a, z"),
                *root_cases]
            if function is run_checks:
                cases.extend((
                    ({"mode": 1}, "mode must be a string"),
                    ({"fail_on_safety_warnings": "yes"}, "fail_on_safety_warnings must be a boolean"),
                    ({"mode": "unsupported"}, "mode must be one of full, docs, project_docs"),
                    ({"mode": "docs", "fail_on_safety_warnings": True}, "fail_on_safety_warnings is valid only in full mode"),
                ))
            for request, error in cases:
                with self.subTest(api=function.__name__, request=request):
                    self._assert_failure_envelope(function(request), function, "FAILED_VALIDATION", error)
            for exception, status, error in (
                (ValueError("contract rejection"), "FAILED_VALIDATION", "contract rejection"),
                (RuntimeError("forced failure"), "FAILED", f"internal {internal_label}: RuntimeError: forced failure")):
                with self.subTest(api=function.__name__, exception=type(exception).__name__), patch(
                    f"scripts.check_governance_core._api.{provider}", side_effect=exception):
                    self._assert_failure_envelope(function({}), function, status, error)

    def _assert_failure_envelope(self, result, function, status, error) -> None:
        keys = ("checks", "planned", "eligible", "executed", "skipped", "failed") if function is run_checks else ("documents",)
        expected = {"api_version": 1, "status": status, **{key: [] for key in keys}, "errors": [error]}
        if function is run_checks:
            expected["warnings"] = []
        self.assertEqual(expected, result)
        self.assertEqual(list(expected), list(result))

    def test_handler_exception_preserves_work_universe(self) -> None:
        root = REPOSITORY_ROOT
        with patch("scripts.check_governance_core._engine.validate_manifest", side_effect=RuntimeError("boom")):
            result = run_checks({"repo_root": str(root), "governance_root": str(root)})
        self.assertEqual("FAILED", result["status"])
        self.assertIs(result["planned"], result["eligible"])
        self.assertEqual(sorted(result["planned"]), sorted([*result["executed"], *result["skipped"], *result["failed"]]))
        self.assertIn("manifest", result["failed"])

    def test_manifest_syntax_and_metadata_fail_explicitly(self) -> None:
        cases = (manifest_text().replace('"routes change"', '"routes change" trailing'),
                 manifest_text().replace('"version": 3,', '"version": 3, "version": 3,'),
                 manifest_text(description={}), manifest_text(semantic_queries={"sample": [""]}))
        for manifest in cases:
            with self.subTest(manifest=manifest[:60]), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                governance_fixture(root, manifest)
                record = records(root)["manifest"]
                self.assertEqual("FAILED", record["status"], record)
                self.assertTrue(all("agents-manifest.yaml: " in error for error in record["errors"]), record)

