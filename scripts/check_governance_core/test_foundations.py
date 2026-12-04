import os
import unittest

from scripts.check_governance_core._test_support import (REPOSITORY_ROOT, assert_failed, governance_fixture, live_foundations, manifest_text,
    records, temp_root, write)


class FoundationContractTests(unittest.TestCase):
    def assert_foundation_failure(self, root):
        found = records(root)
        for name in ("governance", "manifest"):
            self.assertEqual("FAILED", found[name]["status"], found[name])
            self.assertNotIn("unexpectedly", "\n".join(found[name]["errors"]), found[name])

    def test_live_standalone_and_contained_vendored_foundations(self):
        live = records(REPOSITORY_ROOT)
        self.assertEqual(["PASSED"] * 2, [live[name]["status"] for name in ("governance", "manifest")])
        for relative in ("", ".governance"):
            with self.subTest(relative=relative), temp_root() as repo:
                governance_fixture(repo / relative)
                found = records(repo / relative, repo)
                self.assertEqual(["PASSED"] * 2, [found[name]["status"] for name in ("governance", "manifest")], found)

    def test_missing_malformed_duplicate_and_unsupported_declarations(self):
        section, declared = live_foundations()
        version = "foundation_contract_version: 1"
        markers = {role: f"<!-- foundation-authority: {role}={path} -->" for role, path in declared.items()}
        first = next(iter(markers.values()))
        cases = {
            "missing_section": "",
            "missing_version": section.replace(version, ""),
            "unsupported_version": section.replace(version, "foundation_contract_version: 2"),
            "malformed_marker": section.replace(first, first.replace("=", ": ", 1)),
            "duplicate_role": section.replace(first, first + "\n" + first),
            "unknown_role": section.replace(first, first.replace("constitution=", "unknown=")),
            "duplicate_path": section.replace("docs_policy=" + declared["docs_policy"], "docs_policy=" + declared["coding_principles"]),
            "outside_section": section + "\n## Other\n" + first,
            "wrong_constitution": section.replace("constitution=" + declared["constitution"], "constitution=docs/agents/other.md"),
            "missing_role": section.replace(markers["coding_principles"], ""),
        }
        for name, mutated in cases.items():
            with self.subTest(name=name), temp_root() as root:
                governance_fixture(root)
                owner = root / declared["constitution"]
                write(owner, owner.read_text(encoding="utf-8").replace(section, mutated))
                self.assert_foundation_failure(root)

    def test_fenced_quoted_and_indented_examples_do_not_supply_membership(self):
        section, declared = live_foundations()
        examples = ("```md\n" + section + "```\n", "\n".join("> " + line for line in section.splitlines()) + "\n",
            "\n".join("    " + line for line in section.splitlines()) + "\n")
        for example in examples:
            for retain in (False, True):
                with self.subTest(example=example[:20], retain=retain), temp_root() as root:
                    governance_fixture(root)
                    owner = root / declared["constitution"]
                    value = owner.read_text(encoding="utf-8")
                    write(owner, (value if retain else value.replace(section, "")) + "\n" + example)
                    if retain:
                        self.assertEqual("PASSED", records(root)["governance"]["status"])
                    else:
                        self.assert_foundation_failure(root)

    def test_unsafe_noncanonical_missing_nonregular_and_invalid_utf8_targets(self):
        for case in ("absolute", "traversal", "non_markdown", "missing", "nonregular", "invalid_utf8", "hardlink"):
            with self.subTest(case=case), temp_root() as root:
                declared = governance_fixture(root)
                value = declared["coding_principles"]
                target = root / value
                alternatives = {"absolute": target.as_posix(), "traversal": "../outside.md", "non_markdown": "source.txt"}
                if case in alternatives:
                    owner = root / declared["constitution"]
                    write(owner, owner.read_text(encoding="utf-8").replace("coding_principles=" + value, "coding_principles=" + alternatives[case]))
                elif case == "invalid_utf8":
                    write(target, b"\xff")
                else:
                    original = target.read_bytes()
                    target.unlink()
                    if case == "nonregular":
                        target.mkdir()
                    elif case == "hardlink":
                        source = root / "source.md"
                        write(source, original)
                        os.link(source, target)
                self.assert_foundation_failure(root)

    def test_every_foundation_is_nonselectable_in_fallback_and_profiles(self):
        _, live = live_foundations()
        for role, location in [*((role, "fallback") for role in live), ("docs_policy", "profile")]:
            with self.subTest(role=role, location=location), temp_root() as root:
                declared = governance_fixture(root)
                profile = {"sample": {"detect": {"keywords": ["sample"]}, "authorities": [declared[role]]}}
                write(root / "agents-manifest.yaml", manifest_text(fallback_authorities=[declared[role]])
                      if location == "fallback" else manifest_text(profiles=profile))
                assert_failed(self, records(root)["manifest"], "mandatory foundation")


    def test_orchestration_contract_defects_fail_the_foundations(self):
        cases = {"```orchestration-contract": ("```json", "exactly one closed orchestration-contract fenced block"),
                 '"version": 3': ('"version": 3, "version": 3', "contract contains duplicate JSON key: version"),
                 '"max_uses": 1': ('"max_uses": 2', "critical correction max_uses must be exactly one"),
                 '"entry_state": "PLAN"': ('"entry_state": "EXECUTE"', "contains unreachable states: MAIN_USER_CONFIRMATION, PLAN, PRINCIPLE_REVIEW"),
                 '"mutable_roles": ["EXECUTION_AGENT"]': ('"mutable_roles": ["EXECUTION_AGENT", "REVIEW_AGENT"]',
                                                          "state_roles.FINAL_REVIEW must not include mutable role(s): REVIEW_AGENT")}
        for anchor, (replacement, expected) in cases.items():
            with self.subTest(anchor=anchor), temp_root() as root:
                governance_fixture(root)
                owner = root / "Orchestration.md"
                write(owner, owner.read_text(encoding="utf-8").replace(anchor, replacement, 1))
                self.assert_foundation_failure(root)
                self.assertIn(expected, "\n".join(records(root)["governance"]["errors"]))
