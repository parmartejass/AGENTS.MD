from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core._test_support import REPOSITORY_ROOT, install_foundations, live_foundations, write
from scripts.check_governance_core import run_checks


def _manifest(authority: str = "docs/agents/other.md") -> str:
    source = Path(__file__).parent / "fixtures/manifest_valid.yaml"
    return source.read_text(encoding="utf-8").replace("__AUTHORITY__", authority)


def _fixture(root: Path) -> dict[str, str]:
    declared = install_foundations(root)
    write(root / "docs/agents/agents_index.md", "# Agents\n")
    write(root / "docs/agents/other.md", "# Other owner\n")
    write(root / "agents-manifest.yaml", _manifest())
    return declared


def _records(root: Path, *, repo: Path | None = None) -> dict[str, dict]:
    result = run_checks({"repo_root": str(repo or root), "governance_root": str(root)})
    return {record["id"]: record for record in result["checks"]}


class FoundationContractTests(unittest.TestCase):
    def assert_foundation_failure(self, root: Path) -> None:
        records = _records(root)
        for name in ("governance", "manifest"):
            self.assertEqual("FAILED", records[name]["status"], records[name])
            self.assertFalse(any("unexpectedly" in error for error in records[name]["errors"]), records[name])

    def test_live_standalone_and_contained_vendored_foundations(self) -> None:
        live = REPOSITORY_ROOT
        for name in ("governance", "manifest"):
            self.assertEqual("PASSED", _records(live)[name]["status"])
        for relative in ("", ".governance"):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp:
                repo = Path(temp)
                root = repo / relative
                _fixture(root)
                records = _records(root, repo=repo)
                for name in ("governance", "manifest"):
                    self.assertEqual("PASSED", records[name]["status"], records[name])

    def test_missing_malformed_duplicate_and_unsupported_declarations(self) -> None:
        section, declared = live_foundations()
        version = "foundation_contract_version: 1"
        markers = {role: f"<!-- foundation-authority: {role}={path} -->" for role, path in declared.items()}
        first = next(iter(markers.values()))
        cases = {
            "missing_section": "",
            "duplicate_section": section + "\n" + section,
            "missing_version": section.replace(version, ""),
            "duplicate_version": section.replace(version, version + "\n" + version),
            "unsupported_version": section.replace(version, "foundation_contract_version: 2"),
            "malformed_version": section.replace(version, "foundation_contract_version = 1"),
            "malformed_marker": section.replace(first, first.replace("=", ": ", 1)),
            "duplicate_role": section.replace(first, first + "\n" + first),
            "unknown_role": section.replace(first, first.replace("constitution=", "unknown=")),
            "duplicate_path": section.replace("docs_policy=" + declared["docs_policy"], "docs_policy=" + declared["coding_principles"]),
            "outside_section": section + "\n## Other\n" + first,
            "wrong_constitution": section.replace("constitution=" + declared["constitution"], "constitution=docs/agents/other.md"),
            "wrong_lifecycle": section.replace("orchestration=" + declared["orchestration"], "orchestration=docs/agents/other.md"),
        }
        cases.update({"missing_" + role: section.replace(marker, "") for role, marker in markers.items()})
        for name, mutated in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                _fixture(root)
                owner = root / declared["constitution"]
                write(owner, owner.read_text(encoding="utf-8").replace(section, mutated))
                self.assert_foundation_failure(root)

    def test_fenced_quoted_and_indented_examples_do_not_supply_membership(self) -> None:
        section, declared = live_foundations()
        examples = (
            "```md\n" + section + "```\n",
            "\n".join("> " + line for line in section.splitlines()) + "\n",
            "\n".join("    " + line for line in section.splitlines()) + "\n",
        )
        for example in examples:
            for retain in (False, True):
                with self.subTest(example=example[:20], retain=retain), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    _fixture(root)
                    owner = root / declared["constitution"]
                    value = owner.read_text(encoding="utf-8")
                    write(owner, (value if retain else value.replace(section, "")) + "\n" + example)
                    if retain:
                        self.assertEqual("PASSED", _records(root)["governance"]["status"])
                    else:
                        self.assert_foundation_failure(root)

    def test_unsafe_noncanonical_missing_nonregular_and_invalid_utf8_targets(self) -> None:
        for case in ("absolute", "traversal", "wrong_case", "stream", "backslash", "trailing_space",
                     "non_markdown", "missing", "nonregular", "invalid_utf8", "hardlink"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                declared = _fixture(root)
                value = declared["coding_principles"]
                target = root / value
                alternatives = {
                    "absolute": target.as_posix(), "traversal": "../outside.md",
                    "wrong_case": value.upper(), "stream": value + ":stream.md",
                    "backslash": value.replace("/", "\\"), "trailing_space": value + " ",
                    "non_markdown": "source.txt",
                }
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
        for role in live:
            for location in ("fallback", "profile"):
                with self.subTest(role=role, location=location), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    declared = _fixture(root)
                    original = _manifest()
                    old = "'docs/agents/other.md'"
                    if location == "fallback":
                        value = original.replace(old, repr(declared[role]), 1)
                    else:
                        index = original.rindex(old)
                        value = original[:index] + original[index:].replace(old, repr(declared[role]), 1)
                    write(root / "agents-manifest.yaml", value)
                    record = _records(root)["manifest"]
                    self.assertEqual("FAILED", record["status"], record)
                    self.assertTrue(any("mandatory foundation" in error for error in record["errors"]), record)

if __name__ == "__main__":
    unittest.main()
