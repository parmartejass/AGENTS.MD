import tempfile
import unittest
from pathlib import Path

from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._folder_architecture import check_folder_architecture
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._test_support import install_foundations, records, write


ARCHITECTURE = "docs/project/architecture/architecture.md"
ROOT = "<!-- governance-core-python-root: scripts -->\n"
ENTRY = ("__all__ = [\"main\", \"run\", \"VERSION\"]\n\nfrom scripts.pkg._impl import run\n\nVERSION: str = \"1\"\n\n\n"
         "def main(argv):\n    return run(argv)\n")
LAUNCHER = "import sys\n\nfrom scripts.pkg import main\n\n\nif __name__ == \"__main__\":\n    raise SystemExit(main(sys.argv[1:]))\n"


def _fixture(root: Path, markers: str = ROOT, *, package: bool = False) -> Path:
    declared = install_foundations(root)
    write(root / ARCHITECTURE, markers)
    write(root / "scripts/example/__init__.py", "__all__ = []\n")
    if package:
        write(root / "scripts/pkg/__init__.py", ENTRY)
        write(root / "scripts/pkg/__main__.py", LAUNCHER)
        write(root / "scripts/pkg/_impl.py", "from scripts.check_governance_core import run_checks\n\n\ndef run(argv):\n    return 0\n")
        write(root / "scripts/pkg/test_impl.py", "from scripts.pkg._impl import run\n")
    return root / declared["coding_principles"]


def _direct(root: Path, markers: str) -> tuple[list[str], list[str]]:
    policy = _fixture(root, markers)
    return check_folder_architecture(root, root, DocumentStore(), RepositoryInventory(root), coding_policy_path=policy)


def _folder_result(root: Path, governance: Path | None = None) -> dict:
    return records(governance or root, root)["folder_architecture"]


class FolderArchitectureTests(unittest.TestCase):
    def assertOneError(self, result: dict, expected: str) -> None:
        self.assertEqual("FAILED", result["status"], result)
        self.assertEqual(1, sum(expected in error for error in result["errors"]), (expected, result["errors"]))
        self.assertFalse(any("unexpectedly" in error for error in result["errors"]), result)

    def test_native_package_entry_is_required_below_declared_roots(self) -> None:
        cases = {"scripts/reporting/helper.py": "missing its native public entrypoint: scripts/reporting/__init__.py",
            "scripts/group/sub/__init__.py": "missing its native public entrypoint: scripts/group/__init__.py",
            "scripts/tool.py": "inside a package below its declared source root: scripts/tool.py",
            "scripts/__init__.py": "must contain packages, not be one: scripts/__init__.py"}
        for relative, expected in cases.items():
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                _fixture(root)
                write(root / relative, "VALUE = 1\n")
                self.assertOneError(_folder_result(root), expected)

    def test_example_and_invalid_markers_never_authorize(self) -> None:
        marker = "<!-- governance-core-python-root: rogue -->\n"
        exception = "<!-- governance-core-python-package-exception: {} -->\n"
        cases = [(f"> {marker}", "rogue/bypass.py")]  # fenced and indented examples share markers() with foundations
        cases += [(value, "packaged-folder exception") for value in
                  (exception.format("elsewhere"), exception.format("scripts") * 2, exception.format(""))]
        for markers, expected in cases:
            with self.subTest(markers=markers), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                write(root / "rogue/bypass.py", "VALUE = 1\n")
                errors, _warnings = _direct(root, ROOT + markers)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_folder_architecture_uses_exact_owner_declared_python_roots(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in ("X-Bookmarks Import/fetch.py", "outside.py", "X-Bookmarks Import-copy/fetch.py"):
                write(root / relative, "from scripts.example import _nothing\n")
            errors, warnings = _direct(root, ROOT + "<!-- governance-core-python-root: X-Bookmarks Import -->\n"
                                       "<!-- governance-core-python-package-exception: X-Bookmarks Import -->\n")
        self.assertTrue(any("outside.py" in error for error in errors), errors)
        self.assertTrue(any("X-Bookmarks Import-copy/fetch.py" in error for error in errors), errors)
        self.assertFalse(any("X-Bookmarks Import/fetch.py" in error or "Deep import" in error for error in errors), errors)
        self.assertEqual(1, sum("declared packaged-folder exception" in warning
                                and warning.endswith(": X-Bookmarks Import") for warning in warnings), warnings)

    def test_vendored_host_roots_resolve_against_each_record(self) -> None:
        cases = {
            "declared": ("<!-- governance-core-python-root: app -->\n", True, None),
            "python_free_host": ("", False, None),
            "pack_root_redeclared": (
                "<!-- governance-core-python-root: .governance/scripts -->\n<!-- governance-core-python-root: app -->\n",
                True, "'.governance/scripts' in {host} lies inside the governance root; its owner is {pack}",
            ),
            "outside_host_roots": ("", True, "outside the Python source roots declared in {host}: app/feature/__init__.py"),
            "missing_host_record": (None, False, "Missing required file: {host}"),
            "nested_across_records": ("<!-- governance-core-python-root: vendor -->\n", False,
                                      "must not nest: 'vendor/.governance/scripts' is inside 'vendor'"),
        }
        for name, (markers, host_python, expected) in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                repo = Path(temp)
                governance = repo / ("vendor/.governance" if name == "nested_across_records" else ".governance")
                install_foundations(governance)
                write(governance / ARCHITECTURE, ROOT)
                write(governance / "scripts/pack/__init__.py", "__all__ = []\n")
                if markers is not None:
                    write(repo / ARCHITECTURE, markers)
                if host_python:
                    write(repo / "app/feature/__init__.py", "__all__ = []\n")
                record = _folder_result(repo, governance)
                if expected is None:
                    self.assertEqual(("PASSED", []), (record["status"], record["warnings"]), record)
                else:
                    self.assertOneError(record, expected.format(host=repo / ARCHITECTURE, pack=governance / ARCHITECTURE))

    def test_invalid_root_launcher_markers_fail_explicitly(self) -> None:
        cases = {
            "declared": ("main.py", "outside the Python source roots declared in"),
            "nested": ("scripts/run.py", "must be a .py file directly in its root"),
            "not_python": ("run.bat", "must be a .py file directly in its root"),
            "missing": ("ghost.py", "declared path is missing"),
            "duplicate": ("main.py -->\n<!-- governance-core-root-launcher: main.py", "Duplicate governance-core root launcher"),
            "malformed": ("", "malformed governance-core-root-launcher marker"),
        }
        for name, (value, expected) in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                _fixture(root, ROOT + f"<!-- governance-core-root-launcher: {value} -->\n")
                write(root / "main.py", "import sys\n")
                write(root / "run.bat", "@echo off\n")
                write(root / "other.py", "VALUE = 1\n")
                result = _folder_result(root)
                self.assertOneError(result, expected)
                if name == "declared":  # only the undeclared root file fails; the declared launcher warns
                    self.assertTrue(result["errors"][0].endswith(": other.py"), result)
                    self.assertEqual(1, sum("root launcher is a declared packaged-folder exception" in warning
                                            and warning.endswith(": main.py") for warning in result["warnings"]), result)

    def test_interface_defects_fail_with_one_explicit_error_each(self) -> None:
        init, main = "scripts/pkg/__init__.py", "scripts/pkg/__main__.py"
        run_import = "from scripts.pkg._impl import run\n"
        guarded = "if __name__ == \"__main__\":\n    raise SystemExit({}(sys.argv[1:]))\n"
        delegate = "must only import and delegate"
        cases = {
            "public_module": ("scripts/pkg/helper.py", "VALUE = 1\n", "must be a private `_` module or a `test*` module"),
            "duplicate_all": (init, "__all__ = []\n__all__ = []\n", "declare `__all__` exactly once"),
            "non_string_all": (init, "__all__ = [1]\n", "non-empty string literals"),
            "repeated_member": (init, "__all__ = [\"run\", \"run\"]\n" + run_import, "must not repeat"),
            "unbound_member": (init, "__all__ = [\"run\", \"ghost\"]\n" + run_import, "unbound member 'ghost'"),
            "annotation_only_member": (init, "__all__ = [\"run\", \"ghost\"]\nghost: int\n" + run_import, "unbound member 'ghost'"),
            "leaked_name": (init, "__all__ = [\"run\"]\nimport sys\n" + run_import, "binds public name 'sys' outside `__all__`"),
            "launcher_logic": (main, "from scripts.pkg import main\nimport sys\nVALUE = 1\n" + guarded.format("main"), delegate),
            "launcher_private": (main, "import sys\n" + run_import + guarded.format("run"), delegate),
            "launcher_unguarded": (main, "import sys\nfrom scripts.pkg import main\nmain(sys.argv[1:])\n", delegate),
            "deep_absolute": ("scripts/example/_other.py", run_import,
                              "Deep import of private module scripts.pkg._impl from outside its package: scripts/example/_other.py:1"),
            "deep_from_package": ("scripts/example/_other.py", "from scripts.pkg import _impl\n", "Deep import of private module scripts.pkg._impl"),
            "deep_relative_parent": ("scripts/pkg/child/__init__.py", "__all__ = []\nfrom .._impl import run\n", "Deep import of private module"),
            "syntax_error": ("scripts/pkg/_broken.py", "def (\n", "cannot be parsed for packaged-folder witnesses"),
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _fixture(root, package=True)
            write(root / "scripts/pkg/_more.py", "from scripts.pkg import _impl\nfrom ._impl import run\nfrom . import _impl as again\n")
            for launcher in (LAUNCHER, "from scripts.pkg import main\nimport sys\nif __name__ == \"__main__\":\n    sys.exit(main(sys.argv[1:]))\n",
                             "\"\"\"Launcher.\"\"\"\nfrom . import main\nif __name__ == \"__main__\":\n    main([])\n"):
                write(root / main, launcher)
                baseline = _folder_result(root)
                self.assertEqual(("PASSED", []), (baseline["status"], baseline["warnings"]), baseline)
            for name, (relative, body, expected) in cases.items():
                with self.subTest(name=name):
                    original = (root / relative).read_bytes() if (root / relative).exists() else None
                    write(root / relative, body)
                    result = _folder_result(root)
                    if original is None:
                        (root / relative).unlink()
                    else:
                        write(root / relative, original)
                    self.assertOneError(result, expected)
            self.assertEqual("PASSED", _folder_result(root)["status"])

    def test_owner_declared_size_value_controls_warning_without_a_checker_default(self) -> None:
        declaration = "code_decomposition_review_lines: {}"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            policy = _fixture(root)
            write(root / "scripts/example/_sized.py", "VALUE = 1\n" * 7)
            live = policy.read_text(encoding="utf-8")
            write(policy, live.replace(declaration.format(400), declaration.format(7)))
            self.assertEqual(("PASSED", []), (_folder_result(root)["status"], _folder_result(root)["warnings"]))
            write(policy, live.replace(declaration.format(400), declaration.format(6)))
            result = _folder_result(root)
            self.assertEqual("PASSED", result["status"], result)
            self.assertEqual(["Python file exceeds the 6-line decomposition review trigger: scripts/example/_sized.py (7 lines)"],
                             result["warnings"])
            write(policy, live.replace(declaration.format(400), declaration.format(0)))
            result = _folder_result(root)
            self.assertEqual((["Coding principles must declare exactly one positive code_decomposition_review_lines"], []),
                             (result["errors"], result["warnings"]), result)

