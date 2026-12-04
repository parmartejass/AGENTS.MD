import unittest

from scripts.check_governance_core._test_support import FOUNDATIONS, assert_failed, install_foundations, records, replace, temp_root, write


ARCHITECTURE = "docs/project/architecture/architecture.md"
ROOT = "<!-- governance-core-python-root: scripts -->\n"
MARKER = "<!-- governance-core-{}: {} -->\n"


def folder(root, markers=ROOT, files=(), governance=None):
    pack = governance or root
    install_foundations(pack)
    write(pack / ARCHITECTURE, ROOT if governance else markers)
    if governance and markers is not None:
        write(root / ARCHITECTURE, markers)
    for relative, body in {"scripts/pkg/__init__.py": "__all__ = [\"main\"]\n\nfrom scripts.pkg._impl import main\n",
                           "scripts/pkg/__main__.py": "from scripts.pkg import main\n\nif __name__ == \"__main__\":\n    raise SystemExit(main([]))\n",
                           "scripts/pkg/_impl.py": "def main(argv):\n    return 0\n", **dict(files)}.items():
        write((pack if relative.startswith("scripts/") else root) / relative, body)
    return records(pack, root)["folder_architecture"]


class FolderArchitectureTests(unittest.TestCase):
    def test_valid_packages_pass_and_defects_fail_once(self):
        with temp_root() as root:
            self.assertEqual(("PASSED", [], []), tuple(folder(root)[key] for key in ("status", "errors", "warnings")))
        cases = {"scripts/tool.py": "source root: scripts/tool.py", "scripts/__init__.py": "not be one: scripts/__init__.py",
                 "scripts/group/sub/__init__.py": "entrypoint: scripts/group/__init__.py", "scripts/pkg/helper.py": "module: scripts/pkg/helper.py",
                 "scripts/pkg/_broken.py": "witnesses: scripts/pkg/_broken.py:1",
                 "scripts/other/_deep.py": "scripts.pkg._impl from outside its package: scripts/other/_deep.py:1",
                 "scripts/pkg/__main__.py": "must only import and delegate"}
        for relative, expected in cases.items():
            with self.subTest(relative=relative), temp_root() as root:
                body = "def (\n" if "_broken" in relative else "from scripts.pkg._impl import main\nmain([])\n"
                record = folder(root, files=[(relative, body), ("scripts/other/__init__.py", "__all__ = []\n")])
                assert_failed(self, record, expected)
                self.assertEqual(1, sum(expected in error for error in record["errors"]), record)
        for body, expected in (("__all__ = [\"ghost\"]\n", "unbound member 'ghost'"), ("__all__ = []\nimport sys\n", "public name 'sys'")):
            with self.subTest(body=body), temp_root() as root:
                assert_failed(self, folder(root, files=[("scripts/pkg/__init__.py", body)]), expected)

    def test_owner_declared_roots_exceptions_launchers_and_size(self):
        cases = {"rogue/bypass.py": "> " + MARKER.format("python-root", "rogue"), "Python root: elsewhere":
                 MARKER.format("python-package-exception", "elsewhere"),
                 "directly in its root": MARKER.format("root-launcher", "run.bat")}
        for expected, marker in cases.items():
            with self.subTest(expected=expected), temp_root() as root:
                assert_failed(self, folder(root, ROOT + marker, [("rogue/bypass.py", "")]), expected)
        with temp_root() as root:
            markers = ROOT + MARKER.format("python-root", "rogue") + MARKER.format("python-package-exception", "rogue")
            record = folder(root, markers + MARKER.format("root-launcher", "main.py"), [("rogue/bypass.py", ""), ("main.py", "")])
            self.assertEqual(["Python source root", "Python root launcher"], [warning.split(" is ")[0] for warning in record["warnings"]])
            for old, new in ((400, 2), (2, 1), (1, 0)):
                replace(root / FOUNDATIONS["coding_principles"], f"review_lines: {old}", f"review_lines: {new}")
                record = records(root)["folder_architecture"]
                self.assertEqual(new == 1, "trigger: scripts/pkg/_impl.py (2 lines)" in "".join(record["warnings"]))
            assert_failed(self, record, "code_decomposition_review_lines")

    def test_vendored_host_roots_resolve_against_each_record(self):
        cases = {"<!-- governance-core-python-root: app -->\n": None, "": "outside the Python source roots",
                 "<!-- governance-core-python-root: .governance/scripts -->\n": "lies inside the governance root"}
        for markers, expected in cases.items():
            with self.subTest(markers=markers), temp_root() as repo:
                record = folder(repo, markers, [("app/feature/__init__.py", "__all__ = []\n")], repo / ".governance")
                assert_failed(self, record, expected) if expected else self.assertEqual(("PASSED", []), (record["status"], record["warnings"]))
