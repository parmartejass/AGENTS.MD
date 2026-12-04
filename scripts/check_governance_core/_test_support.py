import json
import shutil
from functools import lru_cache
from pathlib import Path

from scripts.check_governance_core._docs_checks import DOCS_POLICY_PATH
from scripts.check_governance_core._documents import CONSTITUTION_PATH, DOCS_ROOT, ORCHESTRATION_PATH, parse_markdown
from scripts.check_governance_core._engine import DEFAULT_GOVERNANCE_ROOT
from scripts.check_governance_core import run_checks


REPOSITORY_ROOT = DEFAULT_GOVERNANCE_ROOT


def write(path: Path, value: str | bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        handle.write(value if isinstance(value, bytes) else value.encode("utf-8"))


def manifest_text(authority: str = "docs/agents/other.md", **overrides: object) -> str:
    data: dict[str, object] = {"version": 3, "ssot_owner": "agents-manifest.yaml", "update_trigger": "routes change",
        "description": "frozen fixture", "routing_mode": "union", "fallback_authorities": [authority],
        "semantic_queries": {"sample": ["find the owner"]},
        "profiles": {"sample": {"detect": {"keywords": ["sample"]}, "authorities": [authority]}}}
    return json.dumps({**data, **overrides}, indent=2) + "\n"


def live_principles_section() -> str:
    text = (REPOSITORY_ROOT / CONSTITUTION_PATH).read_text(encoding="utf-8")
    document = parse_markdown(text)
    title = "Fundamental Principles (Highest Repository Authority)"
    section = document.section(title, level=2)
    assert section is not None, "live AGENTS.md must declare one Fundamental Principles section"
    return f"## {title}\n\n{section.text}\n"


def install_root_authorities(root: Path) -> None:
    write(root / CONSTITUTION_PATH, f"# Agent\n\n<!-- orchestration-authority: {ORCHESTRATION_PATH} -->\n\n"
        + live_principles_section())
    write(root / ORCHESTRATION_PATH, (REPOSITORY_ROOT / ORCHESTRATION_PATH).read_bytes())


def docs_fixture(root: Path, readme: str = "# Fixture\n\nAGENTS.md docs/project/project_index.md\n\n## Checks\n"
                 "python3 -B -m scripts.check_governance_core\n") -> tuple[Path, int]:
    shutil.copytree(REPOSITORY_ROOT / DOCS_ROOT, root / DOCS_ROOT)
    install_root_authorities(root)
    write(root / "README.md", readme)
    limit, _errors = parse_markdown((root / DOCS_POLICY_PATH).read_text(encoding="utf-8")).positive_integer_declaration(
        "documentation_line_limit", "Docs policy")
    return root / DOCS_POLICY_PATH, limit


def docs_result(root: Path, mode: str = "docs"):
    return run_checks({"repo_root": root, "governance_root": root, "mode": mode})


@lru_cache(maxsize=1)
def live_foundations() -> tuple[str, dict[str, str]]:
    result = run_checks({"repo_root": str(REPOSITORY_ROOT), "governance_root": str(REPOSITORY_ROOT)})
    governance = next((record for record in result.get("checks", []) if record["id"] == "governance"), None)
    if governance is None or governance["status"] != "PASSED":
        raise ValueError("Live foundation validation failed: " + "; ".join(governance["errors"] if governance else result["errors"]))
    section = parse_markdown((REPOSITORY_ROOT / CONSTITUTION_PATH).read_text(encoding="utf-8")).section("Mandatory Foundations", level=2)
    assert section is not None
    values, _errors = section.markers("foundation-authority:")
    return "## Mandatory Foundations\n" + section.text + "\n", dict(value.split("=", 1) for value in values)


def install_foundations(root: Path) -> dict[str, str]:
    section, declared = live_foundations()
    install_root_authorities(root)
    constitution = root / declared["constitution"]
    write(constitution, constitution.read_text(encoding="utf-8") + "\n" + section)
    for role, relative in declared.items():
        if role != "constitution":
            write(root / relative, (REPOSITORY_ROOT / relative).read_bytes())
    return declared


def governance_fixture(root: Path, manifest: str | None = None) -> dict[str, str]:
    declared = install_foundations(root)
    write(root / "docs/agents/agents_index.md", "# Agents\n")
    write(root / "docs/agents/other.md", "# Other owner\n")
    write(root / "agents-manifest.yaml", manifest or manifest_text())
    return declared


def records(governance_root: Path, repo_root: Path | None = None) -> dict[str, dict]:
    result = run_checks({"repo_root": str(repo_root or governance_root), "governance_root": str(governance_root)})
    return {record["id"]: record for record in result["checks"]}
