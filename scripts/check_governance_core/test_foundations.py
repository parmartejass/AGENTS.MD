import os
import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core._test_support import (REPOSITORY_ROOT, governance_fixture, live_foundations, manifest_text,
    records, write)


class FoundationContractTests(unittest.TestCase):
    def assert_foundation_failure(self, root: Path) -> None:
        found = records(root)
        for name in ("governance", "manifest"):
            self.assertEqual("FAILED", found[name]["status"], found[name])
            self.assertFalse(any("unexpectedly" in error for error in found[name]["errors"]), found[name])

    def test_live_standalone_and_contained_vendored_foundations(self) -> None:
        live = records(REPOSITORY_ROOT)
        self.assertEqual(["PASSED"] * 2, [live[name]["status"] for name in ("governance", "manifest")])
        for relative in ("", ".governance"):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp:
                repo = Path(temp)
                governance_fixture(repo / relative)
                found = records(repo / relative, repo)
                self.assertEqual(["PASSED"] * 2, [found[name]["status"] for name in ("governance", "manifest")], found)

    def test_missing_malformed_duplicate_and_unsupported_declarations(self) -> None:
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
        }
        cases["missing_role"] = section.replace(markers["coding_principles"], "")
        for name, mutated in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                governance_fixture(root)
                owner = root / declared["constitution"]
                write(owner, owner.read_text(encoding="utf-8").replace(section, mutated))
                self.assert_foundation_failure(root)

    def test_fenced_quoted_and_indented_examples_do_not_supply_membership(self) -> None:
        section, declared = live_foundations()
        examples = ("```md\n" + section + "```\n", "\n".join("> " + line for line in section.splitlines()) + "\n",
            "\n".join("    " + line for line in section.splitlines()) + "\n")
        for example in examples:
            for retain in (False, True):
                with self.subTest(example=example[:20], retain=retain), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    governance_fixture(root)
                    owner = root / declared["constitution"]
                    value = owner.read_text(encoding="utf-8")
                    write(owner, (value if retain else value.replace(section, "")) + "\n" + example)
                    if retain:
                        self.assertEqual("PASSED", records(root)["governance"]["status"])
                    else:
                        self.assert_foundation_failure(root)

    def test_unsafe_noncanonical_missing_nonregular_and_invalid_utf8_targets(self) -> None:
        for case in ("absolute", "traversal", "non_markdown", "missing", "nonregular", "invalid_utf8", "hardlink"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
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

    def test_every_foundation_is_nonselectable_in_fallback_and_profiles(self) -> None:
        _, live = live_foundations()
        for role, location in [*((role, "fallback") for role in live), ("docs_policy", "profile")]:
            with self.subTest(role=role, location=location), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                declared = governance_fixture(root)
                profile = {"sample": {"detect": {"keywords": ["sample"]}, "authorities": [declared[role]]}}
                write(root / "agents-manifest.yaml", manifest_text(fallback_authorities=[declared[role]])
                      if location == "fallback" else manifest_text(profiles=profile))
                record = records(root)["manifest"]
                self.assertEqual("FAILED", record["status"], record)
                self.assertTrue(any("mandatory foundation" in error for error in record["errors"]), record)

