import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from scripts.check_governance_core import run_checks
from scripts.check_governance_core._documents import parse_markdown
from scripts.check_governance_core._engine import DEFAULT_GOVERNANCE_ROOT


REPOSITORY_ROOT = DEFAULT_GOVERNANCE_ROOT
README = "# Fixture\n\nAGENTS.md docs/project/project_index.md\n\n## Checks\npython3 -B -m scripts.check_governance_core\n"
POLICY = "docs/agents/governance/documentation/documentation.md"
MANIFEST = ('version: 3\nssot_owner: agents-manifest.yaml\nupdate_trigger: "routes change"\ndescription: fixture\nrouting_mode: union\n'
            'fallback_authorities:\n  - "{0}"\nsemantic_queries:\n  sample:\n    - find the owner\nprofiles:\n  sample:\n    detect:\n'
            '      keywords:\n        - sample\n    authorities:\n      - "{0}"\n')


@contextmanager
def temp_root():
    with tempfile.TemporaryDirectory() as temp:
        yield Path(temp)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        handle.write(value if isinstance(value, bytes) else value.encode("utf-8"))


def replace(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, old
    write(path, text.replace(old, new, 1))


def section(title):
    agents = parse_markdown((REPOSITORY_ROOT / "AGENTS.md").read_text(encoding="utf-8"))
    return f"## {title}\n{agents.section(title, level=2).text}\n"


FOUNDATIONS = dict(value.split("=", 1) for value in parse_markdown(section("Mandatory Foundations")).markers("foundation-authority:")[0])


def install_foundations(root):
    write(root / "AGENTS.md", "# Agent\n\n<!-- orchestration-authority: Orchestration.md -->\n\n"
          + section("Fundamental Principles (Highest Repository Authority)") + section("Mandatory Foundations"))
    for relative in list(FOUNDATIONS.values())[1:]:
        write(root / relative, (REPOSITORY_ROOT / relative).read_bytes())


def governance_fixture(root, authority="docs/agents/other.md"):
    install_foundations(root)
    write(root / "docs/agents/agents_index.md", "# Agents\n")
    write(root / "docs/agents/other.md", "# Other owner\n")
    write(root / "agents-manifest.yaml", MANIFEST.format(authority))


def docs_fixture(root, readme=README):
    shutil.copytree(REPOSITORY_ROOT / "docs", root / "docs")
    install_foundations(root)
    write(root / "README.md", readme)
    return root / POLICY


def records(governance_root, repo_root=None, mode="full"):
    result = run_checks({"repo_root": str(repo_root or governance_root), "governance_root": str(governance_root), "mode": mode})
    return {record["id"]: record for record in result["checks"]} or result


def assert_failed(case, record, expected):
    case.assertEqual("FAILED", record["status"], record)
    case.assertIn(expected, "\n".join(record["errors"]), record)
    case.assertNotIn("unexpectedly", "\n".join(record["errors"]), record)
