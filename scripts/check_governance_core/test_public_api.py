import logging
import subprocess
import sys
import unittest
from time import perf_counter
from contextlib import nullcontext
from unittest.mock import patch

from scripts.check_governance_core import __all__, __name__ as PACKAGE, resolve_documents, run_checks
from scripts.check_governance_core._test_support import (README, REPOSITORY_ROOT, assert_failed, docs_fixture, governance_fixture,
                                                         install_foundations, records, replace, section, temp_root, write)


ROUTER = "# Agents\n\n- [MCP](mcp/mcp_index.md) - MCP. Required when: using MCP.\n- [Flow](flow/flow_index.md) - flow. Required when: flowing.\n"


def resolve(root, router=ROUTER, mcp="- [Standards](00-mcp-standards/mcp-standards.md) - standards. Required when: using MCP.\n"):
    install_foundations(root)
    for relative, text in (("agents_index.md", router), ("mcp/mcp_index.md", "# MCP\n\n" + mcp), ("mcp/00-mcp-standards/mcp-standards.md", "# S\n"),
                           ("flow/flow_index.md", "# Flow\n\n- [Flow](flow.md) - flow. Required when: flowing.\n"), ("flow/flow.md", "# Flow\n"),
                           ("empty/.keep", "")):
        write(root / "docs/agents" / relative, text)
    write(root / "agents-manifest.yaml", "not: [valid\n")
    return resolve_documents({"repo_root": str(root), "governance_root": str(root)})


class PublicApiContractTests(unittest.TestCase):
    def test_failure_envelopes_keep_status_diagnostics_and_key_order(self):
        common = [(None, "request must be a mapping"), ({"z": 1, "a": 1}, "unsupported request key(s): a, z"),
                  ({"repo_root": 4}, "repo_root must be a path string, Path, or null"), ({"governance_root": " "}, "governance_root must not be empty when provided")]
        checks = [({"mode": 1}, "mode must be a string"), ({"mode": "x"}, "mode must be one of full, docs, project_docs"),
                  ({"fail_on_safety_warnings": 1}, "fail_on_safety_warnings must be a boolean"),
                  ({"mode": "docs", "fail_on_safety_warnings": True}, "fail_on_safety_warnings is valid only in full mode")]
        for function, provider, label, lists, cases in ((run_checks, "execute", "governance-check", 6, common + checks),
                                                        (resolve_documents, "resolve_documents_request", "governance-document resolution", 1, common)):
            for request, error in cases + [("raise", "rejected"), ("crash", f"internal {label} failure: RuntimeError: boom")]:
                fault = request in ("raise", "crash")
                with patch(f"scripts.check_governance_core._api.{provider}", side_effect=ValueError("rejected") if request == "raise"
                           else RuntimeError("boom")) if fault else nullcontext():
                    result = function({} if fault else request)
                status = "FAILED" if request == "crash" else "FAILED_VALIDATION"
                self.assertEqual([1, status, *[[]] * lists, [error], *[[]] * (lists > 1)], list(result.values()), request)

    def test_check_exception_is_isolated_and_reconciled(self):
        started = perf_counter()
        with patch("scripts.check_governance_core._engine.validate_manifest", side_effect=RuntimeError("boom")):
            result = run_checks({"repo_root": REPOSITORY_ROOT, "governance_root": REPOSITORY_ROOT})
        elapsed_ms = (perf_counter() - started) * 1000
        logging.getLogger(__name__).warning("FP-03 operation=full_check target_ms=100 elapsed_ms=%.1f outcome=%s", elapsed_ms,
                                            "UNMET" if elapsed_ms > 100 else "MET")
        self.assertIs(result["planned"], result["eligible"])
        self.assertEqual((["manifest"], 7), (result["failed"], len(result["executed"] + result["failed"])))
        self.assertIn("manifest check failed unexpectedly: RuntimeError: boom", result["errors"])

    def test_principles_and_manifest_defects_fail_their_own_check(self):
        source = section("Fundamental Principles (Highest Repository Authority)")
        cases = {"start/end block": ("\n<!-- fundamental-principles:end -->", ""), "expected ### FP-02": ("### FP-02\n", "### FP-01\n"),
                 "beginning MUST": ("\nMUST ", "\nSHOULD "),
                 "invalid double-quoted scalar: Extra data": ('"routes change"', '"routes change" x'),
                 "duplicate mapping key 'version'": ("version: 3", "version: 3\nversion: 3"),
                 "routing_mode must be union": ("union", "both"),
                 "semantic_queries.sample must be a non-empty string list": ("find the owner", "''"),
                 "duplicate authority path: docs/agents/OTHER.md": ('  - "docs/agents/other.md"', '  - "docs/agents/other.md"\n  - docs/agents/OTHER.md')}
        for expected, (old, new) in cases.items():
            with self.subTest(expected=expected), temp_root() as root:
                governance_fixture(root)
                manifest = old not in source
                replace(root / ("agents-manifest.yaml" if manifest else "AGENTS.md"), old, new)
                assert_failed(self, records(root)["manifest" if manifest else "governance"], expected)

    def test_documents_resolve_in_router_order_or_fail_with_empty_corpus(self):
        with temp_root() as root:
            self.assertEqual(["AGENTS.md", "Orchestration.md", "docs/agents/mcp/00-mcp-standards/mcp-standards.md", "docs/agents/flow/flow.md"],
                             resolve(root)["documents"])
        extra = "- [{0}]({0}) - x. Required when: x.\n"
        cases = {"canonical child router: empty": (ROUTER + extra.format("empty/"),),
                 "noncanonical: 00-mcp-standards/MCP-STANDARDS.md": (ROUTER, "- [S](00-mcp-standards/MCP-STANDARDS.md) - s. Required when: s.\n"),
                 "route is missing 'Required when:'": (ROUTER + "- [Flow](flow/flow_index.md) - flow.\n",)}
        for expected, routers in cases.items():
            with self.subTest(expected=expected), temp_root() as root:
                result = resolve(root, *routers)
                self.assertEqual(("FAILED", []), (result["status"], result["documents"]), result)
                self.assertIn(expected, "\n".join(result["errors"]), result)

    def test_public_members_and_module_launcher(self):
        self.assertEqual(["main", "resolve_documents", "run_checks"], sorted(__all__))
        for arguments, expected in ((["--only-docs-ssot", "--repo-root", ".", "--governance-root", "."], (0, "docs: PASSED\nGovernance core: PASSED\n")),
                                    (["--only-runtime-projection"], (2, "")), (["--repo-root", "README.md"], (
                                        1, f"ERROR: repository root is not a directory: {REPOSITORY_ROOT / 'README.md'}\nGovernance core: FAILED_VALIDATION\n"))):
            result = subprocess.run([sys.executable, "-B", "-m", PACKAGE, *arguments], cwd=REPOSITORY_ROOT, capture_output=True, text=True, timeout=120)
            self.assertEqual(expected, (result.returncode, result.stdout), result.stderr)
        with temp_root() as root:
            docs_fixture(root, README.replace(PACKAGE, PACKAGE + ".private_module"))
            assert_failed(self, records(root, mode="project_docs")["project_docs"], "governance-core launcher")
