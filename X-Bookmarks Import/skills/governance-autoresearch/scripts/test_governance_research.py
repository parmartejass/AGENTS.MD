from __future__ import annotations

import contextlib
import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().with_name("governance_research.py")
OWNED = "docs/agents/owned.md"


def load_consumer():
    spec = importlib.util.spec_from_file_location("governance_research_contract_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(text)


class AutoresearchConsumerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.consumer = load_consumer()

    def setUp(self) -> None:
        self.consumer.governance_file_set.cache_clear()

    @contextlib.contextmanager
    def corpus(self, heading: str = "# Owned Topic\n", **patches):
        with tempfile.TemporaryDirectory() as temp, contextlib.ExitStack() as stack:
            root = Path(temp)
            write(root / OWNED, heading)
            stack.enter_context(patch.object(self.consumer, "REPO_ROOT", root))
            corpus = stack.enter_context(patch.object(self.consumer, "governance_files", return_value=(OWNED,)))
            for name, value in patches.items():
                stack.enter_context(patch.object(self.consumer, name, **value))
            yield root, corpus

    def test_single_file_input_must_be_canonical_corpus_member(self) -> None:
        with self.corpus() as (root, _corpus):
            for value in (str(root.parent / "outside-governance.md"), "../owned.md", "docs/agents/orphan.md"):
                with self.subTest(value=value), self.assertRaises(self.consumer.UsageError):
                    self.consumer.extract_topics(value)

    def test_valid_corpus_member_is_read_and_reported_canonically(self) -> None:
        with self.corpus("# Owned Governance Topic\n", search_x={"return_value": []}):
            result = self.consumer.research_file(OWNED)
        self.assertEqual(OWNED, result["file"])
        self.assertEqual(["Owned Governance Topic"], result["topics_searched"])

    def test_membership_index_is_built_once(self) -> None:
        with self.corpus() as (_root, corpus):
            self.consumer.resolve_governance_path(OWNED)
            self.consumer.resolve_governance_path(OWNED)
        self.assertEqual(1, corpus.call_count)

    def test_research_item_is_resolved_once(self) -> None:
        resolver = {"wraps": self.consumer.resolve_governance_path}
        with self.corpus(search_x={"return_value": []}, resolve_governance_path=resolver):
            self.consumer.research_file(OWNED)
            self.assertEqual(1, self.consumer.resolve_governance_path.call_count)

    def test_list_reports_full_loop_search_bound_from_corpus_and_topic_owner(self) -> None:
        consumer = self.consumer
        with (
            patch.object(consumer, "governance_files", return_value=("AGENTS.md", OWNED)),
            patch.object(consumer, "extract_topics", return_value=[]),
            patch.object(consumer.sys, "argv", [str(SCRIPT), "--list"]),
            patch.object(consumer, "write_stdout_line") as writer,
        ):
            consumer.main()
        self.assertEqual(
            f"Summary: documents=2, max_topics_per_file={consumer.MAX_TOPICS_PER_FILE}, "
            f"maximum_full_loop_searches={2 * consumer.MAX_TOPICS_PER_FILE}",
            writer.call_args_list[-1].args[0],
        )

    @unittest.skipUnless(os.name == "nt", "Windows junction regression")
    def test_cached_corpus_member_is_revalidated_before_read(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            root, outside = workspace / "repo", workspace / "outside"
            branch = root / "docs/agents/branch"
            branch.parent.mkdir(parents=True)
            write(outside / "leaf.md", "# Outside Secret Topic\n")
            subprocess.run(["cmd", "/c", "mklink", "/J", str(branch), str(outside)], check=True, capture_output=True, timeout=10)
            with (
                patch.object(self.consumer, "REPO_ROOT", root),
                patch.object(self.consumer, "governance_files", return_value=("docs/agents/branch/leaf.md",)),
                self.assertRaises(self.consumer.UsageError),
            ):
                self.consumer.extract_topics("docs/agents/branch/leaf.md")


if __name__ == "__main__":
    unittest.main()
