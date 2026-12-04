import os
import unittest

from scripts.check_governance_core._test_support import FOUNDATIONS, assert_failed, governance_fixture, records, replace, section, temp_root


class FoundationContractTests(unittest.TestCase):
    def test_vendored_foundations_pass(self):
        with temp_root() as temp:
            governance_fixture(temp / ".governance")
            found = records(temp / ".governance", temp)
            self.assertEqual(["PASSED"] * 2, [found[name]["status"] for name in ("governance", "manifest")], found)

    def test_declaration_target_and_contract_defects_fail_governance_and_manifest(self):
        source, first = section("Mandatory Foundations"), "<!-- foundation-authority: constitution=AGENTS.md -->"
        coding = "coding_principles=" + FOUNDATIONS["coding_principles"]
        agents = {"canonical owner section": (source, ""), "supported foundation_contract_version": ("version: 1", "version: 2"),
                  "duplicate foundation role: constitution": (first, first + "\n" + first), "inside the owner section": (source, source + "## Other\n" + first),
                  "existing owner": (first, first.replace("AGENTS.md", "docs/agents/other.md")),
                  "role(s): coding_principles": (f"<!-- foundation-authority: {coding} -->", ""),
                  "a Markdown file": (coding, "coding_principles=coding.txt"), "non-canonical relative path": (coding, "coding_principles=../a.md")}
        contract = {"closed orchestration-contract": ("```orchestration-contract", "```json"),
                    "duplicate JSON key: version": ('"version": 3', '"version": 3, "version": 3'),
                    "max_uses must be exactly one": ('"max_uses": 1', '"max_uses": 2'),
                    "unreachable states: MAIN_USER_CONFIRMATION, PLAN": ('"entry_state": "PLAN"', '"entry_state": "EXECUTE"'),
                    "mutable role(s): REVIEW_AGENT": ('"mutable_roles": ["EXECUTION_AGENT"]', '"mutable_roles": ["EXECUTION_AGENT", "REVIEW_AGENT"]')}
        for name, cases in (("AGENTS.md", agents), ("Orchestration.md", contract)):
            for expected, (old, new) in cases.items():
                with self.subTest(expected=expected), temp_root() as root:
                    governance_fixture(root)
                    replace(root / name, old, new)
                    found = records(root)
                    for check in ("governance", "manifest"):
                        assert_failed(self, found[check], expected)

    def test_aliased_and_selected_foundations_fail(self):
        with temp_root() as root:
            governance_fixture(root)
            (root / FOUNDATIONS["coding_principles"]).unlink()
            os.link(root / "docs/agents/other.md", root / FOUNDATIONS["coding_principles"])
            assert_failed(self, records(root)["governance"], "AGENTS.md foundation coding_principles: ")
        for role, path in FOUNDATIONS.items():
            with self.subTest(role=role), temp_root() as root:
                governance_fixture(root, path)
                record = records(root)["manifest"]
                for label in ("fallback_authorities", "profiles.sample.authorities"):
                    assert_failed(self, record, f"{label} contains mandatory foundation authority: {path}")
