import importlib.util
import os
import subprocess
import tempfile
import unittest
from contextlib import ExitStack, contextmanager
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().with_name("governance_research.py")
OWNED, ALIAS = "docs/agents/owned.md", "docs/agents/alias/leaf.md"


def write(path, text):
    with path.open("w", encoding="utf-8") as handle:
        handle.write(text)


class AutoresearchConsumerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("governance_research_contract_test", SCRIPT)
        cls.consumer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.consumer)

    @contextmanager
    def corpus(self, **patches):
        self.consumer.governance_file_set.cache_clear()
        with tempfile.TemporaryDirectory() as temp, ExitStack() as stack:
            root = Path(temp) / "repo"
            (root / OWNED).parent.mkdir(parents=True)
            for name, value in {"REPO_ROOT": {"new": root}, "governance_files": {"return_value": (OWNED, ALIAS)}, **patches}.items():
                stack.enter_context(patch.object(self.consumer, name, **value))
            yield root

    def test_only_canonical_unaliased_corpus_members_are_researched_once_each(self):
        resolver = {"wraps": self.consumer.resolve_governance_path}
        with self.corpus(search_x={"return_value": []}, resolve_governance_path=resolver) as root:
            write(root / OWNED, "# Owned Governance Topic\n")
            write(root.parent / "leaf.md", "# Outside Secret Topic\n")
            if os.name == "nt":
                subprocess.run(["cmd", "/c", "mklink", "/J", str(root / "docs/agents/alias"), str(root.parent)], check=True, capture_output=True, timeout=10)
            else:
                (root / "docs/agents/alias").symlink_to(root.parent, target_is_directory=True)
            for value in (str(root.parent / "outside.md"), "../owned.md", "docs/agents/orphan.md", ALIAS):
                with self.subTest(value=value), self.assertRaises(self.consumer.UsageError):
                    self.consumer.extract_topics(value)
            results = [self.consumer.research_file(OWNED) for _item in range(2)]
            self.assertEqual((6, 1), (self.consumer.resolve_governance_path.call_count, self.consumer.governance_files.call_count))
        self.assertEqual([(OWNED, ["Owned Governance Topic"])] * 2, [(result["file"], result["topics_searched"]) for result in results])

    def test_list_reports_full_loop_search_bound_from_corpus_and_topic_owner(self):
        argv = [str(SCRIPT), "--list"]
        with self.corpus(governance_files={"return_value": ("AGENTS.md", OWNED)}, extract_topics={"return_value": []},
                         write_stdout_line={}), patch.object(self.consumer.sys, "argv", argv):
            self.consumer.main()
            self.assertEqual(f"Summary: documents=2, max_topics_per_file={self.consumer.MAX_TOPICS_PER_FILE}, maximum_full_loop_searches="
                             f"{2 * self.consumer.MAX_TOPICS_PER_FILE}", self.consumer.write_stdout_line.call_args.args[0])
