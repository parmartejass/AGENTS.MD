import subprocess
import sys
import unittest

import scripts.check_governance_core as GOVERNANCE_CORE
from scripts.check_governance_core._test_support import REPOSITORY_ROOT, docs_fixture, docs_result, temp_root


PACKAGE = GOVERNANCE_CORE.__name__
README_BASE = "# Fixture\n\nAGENTS.md docs/project/project_index.md\n\n## Checks\n"


def launch(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-B", "-m", PACKAGE, *arguments], cwd=REPOSITORY_ROOT, capture_output=True,
                          text=True, timeout=120)


def project_docs_result(readme: str) -> dict:
    with temp_root() as root:
        docs_fixture(root, readme)
        return docs_result(root, mode="project_docs")


class GovernanceCoreCliContractTests(unittest.TestCase):
    def test_public_members_are_exactly_the_declared_api(self):
        self.assertEqual(["main", "resolve_documents", "run_checks"], sorted(GOVERNANCE_CORE.__all__))
        self.assertTrue(all(callable(getattr(GOVERNANCE_CORE, name)) for name in GOVERNANCE_CORE.__all__))

    def test_module_launcher_runs_the_public_entrypoint_and_rejects_retired_options(self):
        result = launch("--only-docs-ssot", "--repo-root", ".", "--governance-root", ".")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Governance core: PASSED", result.stdout)
        result = launch("--only-runtime-projection")
        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("unrecognized arguments: --only-runtime-projection", result.stderr)

    def test_readme_launcher_references(self):
        result = project_docs_result(README_BASE + f"From `.governance/`: `python3 -B -m {PACKAGE} --repo-root ..`\n")
        self.assertEqual("PASSED", result["status"], result)
        for line in (f"`{PACKAGE}` is the API.\n", f"python3 -B -m {PACKAGE}.private_module\n"):
            with self.subTest(line=line):
                result = project_docs_result(README_BASE + line)
                self.assertEqual("FAILED", result["status"], result)
                self.assertIn("governance-core launcher", "\n".join(result["errors"]), result)

