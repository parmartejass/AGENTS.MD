from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core import resolve_documents
from scripts.check_governance_core._test_support import REPOSITORY_ROOT, install_root_authorities, write


AGENTS_ROUTER = ("# Agents\n\n- [MCP](mcp/mcp_index.md) - MCP. Required when: using MCP.\n"
                 "- [Workflow](workflow-registry/workflow-registry_index.md) - workflows. Required when: selecting workflows.\n")
MCP_ROUTER = "# MCP\n\n- [Standards](00-mcp-standards/mcp-standards.md) - standards. Required when: using MCP.\n"


def resolve(root: Path) -> dict:
    return resolve_documents({"repo_root": str(root), "governance_root": str(root)})


def corpus_fixture(root: Path, agents_router: str = AGENTS_ROUTER, mcp_router: str = MCP_ROUTER) -> None:
    install_root_authorities(root)
    write(root / "docs/agents/agents_index.md", agents_router)
    write(root / "docs/agents/mcp/mcp_index.md", mcp_router)
    write(root / "docs/agents/mcp/00-mcp-standards/mcp-standards.md", "# MCP Standards\n")
    write(root / "docs/agents/workflow-registry/workflow-registry_index.md",
          "# Workflows\n\n- [Registry](workflow-registry.md) - registry. Required when: selecting workflows.\n")
    write(root / "docs/agents/workflow-registry/workflow-registry.md", "# Workflow Registry\n")


class DocumentResolutionTests(unittest.TestCase):
    def test_live_corpus_contains_mcp_and_skill_leaves(self) -> None:
        result = resolve(REPOSITORY_ROOT)
        self.assertEqual("PASSED", result["status"], result)
        for leaf in ("docs/agents/governance/mcp/mcp.md", "docs/agents/governance/skills/x-api-data-access/SKILL.md"):
            self.assertIn(leaf, result["documents"])

    def test_corpus_is_router_ordered_and_manifest_independent(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus_fixture(root)
            write(root / "agents-manifest.yaml", "not: [valid: yaml\n")
            result = resolve(root)
            self.assertEqual("PASSED", result["status"], result)
            self.assertEqual(["AGENTS.md", "Orchestration.md", "docs/agents/mcp/00-mcp-standards/mcp-standards.md",
                              "docs/agents/workflow-registry/workflow-registry.md"], result["documents"])

    def test_invalid_topology_fails_with_empty_corpus(self) -> None:
        cases = {
            "canonical child router": (AGENTS_ROUTER + "- [Empty](empty/) - empty. Required when: empty.\n", MCP_ROUTER),
            "missing": (AGENTS_ROUTER + "- [Missing](missing/missing.md) - missing. Required when: missing.\n", MCP_ROUTER),
            "noncanonical": (AGENTS_ROUTER.replace("mcp/mcp_index.md", "MCP/"), MCP_ROUTER),
            "noncanonical spelling": (AGENTS_ROUTER, MCP_ROUTER.replace("mcp-standards.md", "MCP-STANDARDS.md")),
            "duplicate route target": (AGENTS_ROUTER + "- [MCP again](mcp/mcp_index.md) - duplicate. Required when: duplicated.\n",
                                       MCP_ROUTER),
        }
        for expected, routers in cases.items():
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                corpus_fixture(root, *routers)
                (root / "docs/agents/empty").mkdir()
                result = resolve(root)
                self.assertEqual(("FAILED", []), (result["status"], result["documents"]), result)
                self.assertTrue(any(expected in error for error in result["errors"]), result)


if __name__ == "__main__":
    unittest.main()
