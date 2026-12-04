from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from scripts.check_governance_core._declared_paths import resolve_declared_file
from scripts.check_governance_core._documents import (
    AGENTS_DOCS_ROOT, CONSTITUTION_PATH, ORCHESTRATION_PATH, DocumentStore, MarkdownDocument, router_filename,
)
from scripts.check_governance_core._inventory import RepositoryInventory
from scripts.check_governance_core._manifest import MANIFEST_PATH


ROOT_AUTHORITIES = (CONSTITUTION_PATH, ORCHESTRATION_PATH)
_PRINCIPLES_TITLE = "Fundamental Principles (Highest Repository Authority)"
_PRINCIPLES_START = "<!-- fundamental-principles:start -->"
_PRINCIPLES_END = "<!-- fundamental-principles:end -->"
_PRINCIPLES_RANGE = re.compile(r"`### FP-([0-9]{2})` through `### FP-([0-9]{2})`")
_FOUNDATION_ROLES = frozenset({"constitution", "orchestration", "coding_principles", "docs_policy"})
_FOUNDATION_DECLARATION = re.compile(r"([a-z_]+)=([^<>]+)")


@dataclass(frozen=True)
class GovernanceContract:
    root_authorities: tuple[str, ...]
    errors: tuple[str, ...]


@dataclass(frozen=True)
class FoundationContract:
    role_paths: tuple[tuple[str, str], ...]
    errors: tuple[str, ...]

    @property
    def authorities(self) -> tuple[str, ...]:
        return tuple(path for _role, path in self.role_paths)

    def path_for(self, role: str) -> str:
        return dict(self.role_paths)[role]


def _constitution(
    governance_root: Path, store: DocumentStore, inventory: RepositoryInventory
) -> tuple[MarkdownDocument | None, str | None]:
    path, error = inventory.validate_file(governance_root / CONSTITUTION_PATH)
    if error:
        return None, error
    assert path is not None
    return store.markdown(path)


def resolve_governance_contract(
    governance_root: Path, store: DocumentStore, inventory: RepositoryInventory,
) -> GovernanceContract:
    """AGENTS.md routes the lifecycle to exactly one readable Orchestration.md."""

    document, error = _constitution(governance_root, store, inventory)
    if error:
        return GovernanceContract(ROOT_AUTHORITIES, (error,))
    assert document is not None
    declared, marker_errors = document.markers("orchestration-authority:")
    if marker_errors or len(declared) != 1:
        return GovernanceContract(ROOT_AUTHORITIES, ("AGENTS.md must contain exactly one operative orchestration-authority marker",))
    if declared[0] != ORCHESTRATION_PATH:
        return GovernanceContract(ROOT_AUTHORITIES, (f"AGENTS.md orchestration authority must be exactly {ORCHESTRATION_PATH}",))
    path, error = inventory.validate_file(governance_root / ORCHESTRATION_PATH)
    if error is None:
        assert path is not None
        _text, error = store.read_text(path)
    return GovernanceContract(ROOT_AUTHORITIES, (error,) if error else ())


def _foundation_declarations(document: MarkdownDocument) -> tuple[dict[str, str], list[str]]:
    """Parse only the AGENTS-owned membership schema; paths have no defaults."""

    prefix = "AGENTS.md Mandatory Foundations: "
    section = document.section("Mandatory Foundations", level=2)
    if section is None:
        return {}, [prefix + "restore exactly one canonical owner section"]

    def declarations(source: MarkdownDocument) -> tuple[list[str], tuple[tuple[str, ...], tuple[str, ...]]]:
        lines = [line for _number, line in source.operative_lines if not line.lstrip().startswith(">")]
        versions = [line for line in lines if line.lstrip().startswith("foundation_contract_version")]
        return versions, source.markers("foundation-authority:")

    versions, (values, marker_errors) = declarations(document)
    errors: list[str] = []
    if (versions, (values, marker_errors)) != declarations(section):
        errors.append(prefix + "place all operative declarations inside the owner section")
    if versions != ["foundation_contract_version: 1"]:
        errors.append(prefix + "declare exactly one supported foundation_contract_version: 1")
    errors.extend(prefix + error for error in marker_errors)
    declared: dict[str, str] = {}
    seen_paths: set[str] = set()
    for value in values:
        marker = _FOUNDATION_DECLARATION.fullmatch(value)
        if marker is None:
            errors.append(prefix + f"malformed foundation-authority marker: {value!r}")
            continue
        role, path = marker.groups()
        if role not in _FOUNDATION_ROLES:
            errors.append(prefix + f"unsupported foundation role: {role}")
        elif role in declared:
            errors.append(prefix + f"duplicate foundation role: {role}")
        else:
            declared[role] = path
        if path.casefold() in seen_paths:
            errors.append(prefix + f"duplicate foundation path: {path}")
        seen_paths.add(path.casefold())
    missing = sorted(_FOUNDATION_ROLES - declared.keys())
    if missing:
        errors.append(prefix + "missing required foundation role(s): " + ", ".join(missing))
    return ({} if errors else declared), errors


def resolve_foundations(
    governance_root: Path, store: DocumentStore, inventory: RepositoryInventory, contract: GovernanceContract,
) -> FoundationContract:
    """Resolve unconditional startup owners separately from the research corpus."""

    if contract.errors:
        return FoundationContract((), contract.errors)
    document, error = _constitution(governance_root, store, inventory)
    if error:
        return FoundationContract((), (error,))
    assert document is not None
    declared, errors = _foundation_declarations(document)
    if errors:
        return FoundationContract((), tuple(errors))
    for role, expected in zip(("constitution", "orchestration"), contract.root_authorities):
        if declared[role] != expected:
            errors.append(f"AGENTS.md foundation {role} must identify its existing owner: {expected}")
    for role, value in declared.items():
        if Path(value).suffix.lower() != ".md":
            errors.append(f"AGENTS.md foundation {role} must identify a Markdown file: {value}")
            continue
        _path, error = resolve_declared_file(governance_root, value)
        if error is None:
            path, error = inventory.validate_file(governance_root / value)
        if error is None:
            assert path is not None
            _text, error = store.read_text(path)
        if error:
            errors.append(f"AGENTS.md foundation {role}: {error}")
    return FoundationContract(() if errors else tuple(declared.items()), tuple(errors))


def _validate_principles(document: MarkdownDocument) -> list[str]:
    """Check the AGENTS-owned shape, without asserting exact text or compliance."""

    prefix = "AGENTS.md Fundamental Principles: "
    section = document.section(_PRINCIPLES_TITLE, level=2)
    if section is None:
        return [prefix + "restore exactly one canonical owner section"]
    starts = [number for number, line in document.operative_lines if line == _PRINCIPLES_START]
    ends = [number for number, line in document.operative_lines if line == _PRINCIPLES_END]
    if len(starts) != 1 or len(ends) != 1:
        return [prefix + "restore exactly one standalone operative start/end block"]
    start, end = starts[0], ends[0]
    section_lines = section.text.splitlines()
    if start >= end or _PRINCIPLES_START not in section_lines or _PRINCIPLES_END not in section_lines:
        return [prefix + "place the start/end block in order inside its owner section"]
    ranges = _PRINCIPLES_RANGE.findall("\n".join(section_lines[:section_lines.index(_PRINCIPLES_START)]))
    if len(ranges) != 1:
        return [prefix + "restore one owner-declared `### FP-NN` through `### FP-NN` range"]
    first, last = map(int, ranges[0])
    if first > last:
        return [prefix + "restore an ascending owner-declared identifier range"]
    lines = document.text.splitlines()
    operative = {number for number, _line in document.operative_lines}
    if any(number not in operative and lines[number - 1].strip() for number in range(start + 1, end)):
        return [prefix + "restore operative headings and paragraphs; code examples cannot define principles"]
    body = lines[start:end - 1]
    while body and not body[0].strip():
        body.pop(0)
    while body and not body[-1].strip():
        body.pop()
    parts = re.split(r"\n(?:[ \t]*\n)+", "\n".join(body))
    expected = list(range(first, last + 1))
    if len(parts) != len(expected) * 2:
        return [prefix + "restore every declared identifier with exactly one blank-line-delimited MUST paragraph"]
    for identifier, heading, paragraph in zip(expected, parts[::2], parts[1::2]):
        if heading != f"### FP-{identifier:02d}":
            return [prefix + f"restore consecutive unique headings; expected ### FP-{identifier:02d}"]
        if not paragraph.startswith("MUST ") or not paragraph[5:].strip():
            return [prefix + f"restore one paragraph beginning MUST for FP-{identifier:02d}"]
    return []


def check_governance(
    governance_root: Path, contract: GovernanceContract, store: DocumentStore,
    inventory: RepositoryInventory, foundations: FoundationContract,
) -> list[str]:
    errors = list(contract.errors)
    if not errors:
        document, error = _constitution(governance_root, store, inventory)
        errors.extend([error] if error else _validate_principles(document))  # type: ignore[arg-type]
    agents_router = (AGENTS_DOCS_ROOT / router_filename(AGENTS_DOCS_ROOT.name)).as_posix()
    for required in (MANIFEST_PATH, agents_router):
        if not (governance_root / required).is_file():
            errors.append(f"Missing governance authority surface: {required}")
    return list(dict.fromkeys((*errors, *foundations.errors)))
