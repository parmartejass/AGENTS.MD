import re
from collections import namedtuple
from pathlib import Path

from scripts.check_governance_core._declared_paths import resolve_declared
from scripts.check_governance_core._documents import AGENTS_DOCS_ROOT, CONSTITUTION_PATH, ORCHESTRATION_PATH, router_filename
from scripts.check_governance_core._manifest import MANIFEST_PATH
from scripts.check_governance_core._orchestration import validate_orchestration_contract


ROOT_AUTHORITIES = (CONSTITUTION_PATH, ORCHESTRATION_PATH)
_PRINCIPLES_START = "<!-- fundamental-principles:start -->"
_PRINCIPLES_END = "<!-- fundamental-principles:end -->"
_PRINCIPLES_RANGE = re.compile(r"`### FP-([0-9]{2})` through `### FP-([0-9]{2})`")
_PRINCIPLE_HEADING = re.compile(r"### FP-([0-9]{2})")
_FOUNDATION_ROLES = frozenset({"constitution", "orchestration", "coding_principles", "docs_policy"})
_FOUNDATION_DECLARATION = re.compile(r"([a-z_]+)=([^<>]+)")
GovernanceContract = namedtuple("GovernanceContract", "root_authorities errors")


class FoundationContract(namedtuple("FoundationContract", "role_paths errors")):
    @property
    def authorities(self):
        return tuple(path for _role, path in self.role_paths)

    def path_for(self, role):
        return dict(self.role_paths)[role]


def resolve_governance_contract(governance_root, store, inventory):
    document, error = inventory.read(governance_root / CONSTITUTION_PATH, store.markdown)
    if error:
        return GovernanceContract(ROOT_AUTHORITIES, (error,))
    values, marker_errors = document.markers("orchestration-authority:")
    if marker_errors or len(values) != 1:
        return GovernanceContract(ROOT_AUTHORITIES, ("AGENTS.md must contain exactly one operative orchestration-authority marker",))
    if values[0] != ORCHESTRATION_PATH:
        return GovernanceContract(ROOT_AUTHORITIES, (f"AGENTS.md orchestration authority must be exactly {ORCHESTRATION_PATH}",))
    text, error = inventory.read(governance_root / ORCHESTRATION_PATH, store.read_text)
    return GovernanceContract(ROOT_AUTHORITIES, (error,) if error else tuple(validate_orchestration_contract(text)))


def _foundation_lines(document):
    versions = [line for _number, line in document.operative_lines if line.lstrip().startswith("foundation_contract_version")]
    return versions, document.markers("foundation-authority:")


def _foundation_declarations(document):
    prefix = "AGENTS.md Mandatory Foundations: "
    section = document.section("Mandatory Foundations", level=2)
    if section is None:
        return {}, [prefix + "restore exactly one canonical owner section"]
    lines = versions, (values, marker_errors) = _foundation_lines(document)
    errors = [] if lines == _foundation_lines(section) else [prefix + "place all operative declarations inside the owner section"]
    if versions != ["foundation_contract_version: 1"]:
        errors.append(prefix + "declare exactly one supported foundation_contract_version: 1")
    errors.extend(prefix + error for error in marker_errors)
    declared, seen_paths = {}, set()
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
    if missing := sorted(_FOUNDATION_ROLES - declared.keys()):
        errors.append(prefix + "missing required foundation role(s): " + ", ".join(missing))
    return ({} if errors else declared), errors


def resolve_foundations(governance_root, store, inventory, contract):
    if contract.errors:
        return FoundationContract((), contract.errors)
    document, error = inventory.read(governance_root / CONSTITUTION_PATH, store.markdown)
    if error:
        return FoundationContract((), (error,))
    declared, errors = _foundation_declarations(document)
    if errors:
        return FoundationContract((), tuple(errors))
    for role, expected in zip(("constitution", "orchestration"), contract.root_authorities):
        if declared[role] != expected:
            errors.append(f"AGENTS.md foundation {role} must identify its existing owner: {expected}")
    for role, value in declared.items():
        if Path(value).suffix.lower() != ".md":
            errors.append(f"AGENTS.md foundation {role} must identify a Markdown file: {value}")
        elif error := resolve_declared(governance_root, value)[1] or inventory.read(governance_root / value, store.read_text)[1]:
            errors.append(f"AGENTS.md foundation {role}: {error}")
    return FoundationContract(() if errors else tuple(declared.items()), tuple(errors))


def _validate_principles(document):
    prefix = "AGENTS.md Fundamental Principles: "
    section = document.section("Fundamental Principles (Highest Repository Authority)", level=2)
    if section is None:
        return [prefix + "restore exactly one canonical owner section"]
    starts, ends = ([number for number, line in document.operative_lines if line == marker] for marker in (_PRINCIPLES_START, _PRINCIPLES_END))
    if len(starts) != 1 or len(ends) != 1:
        return [prefix + "restore exactly one standalone operative start/end block"]
    (start,), (end,), section_lines = starts, ends, section.text.splitlines()
    if start >= end or _PRINCIPLES_START not in section_lines or _PRINCIPLES_END not in section_lines:
        return [prefix + "place the start/end block in order inside its owner section"]
    declarations = _PRINCIPLES_RANGE.findall("\n".join(section_lines[:section_lines.index(_PRINCIPLES_START)]))
    if len(declarations) != 1:
        return [prefix + "restore one owner-declared `### FP-NN` through `### FP-NN` range"]
    first, last = map(int, declarations[0])
    if first > last:
        return [prefix + "restore an ascending owner-declared identifier range"]
    lines, operative = document.text.splitlines(), {number for number, _line in document.operative_lines}
    if any(number not in operative and lines[number - 1].strip() for number in range(start + 1, end)):
        return [prefix + "restore operative headings and paragraphs; code examples cannot define principles"]
    body_start, body_end = start, end - 1
    while body_start < body_end and not lines[body_start].strip():
        body_start += 1
    while body_end > body_start and not lines[body_end - 1].strip():
        body_end -= 1
    parts = re.split(r"\n(?:[ \t]*\n)+", "\n".join(lines[body_start:body_end]))
    expected = range(first, last + 1)
    if len(parts) != len(expected) * 2:
        return [prefix + "restore every declared identifier with exactly one blank-line-delimited MUST paragraph"]
    for identifier, heading, paragraph in zip(expected, parts[::2], parts[1::2]):
        match = _PRINCIPLE_HEADING.fullmatch(heading)
        if match is None or int(match.group(1)) != identifier:
            return [prefix + f"restore consecutive unique headings; expected ### FP-{identifier:02d}"]
        if not paragraph.startswith("MUST ") or not paragraph[5:].strip():
            return [prefix + f"restore one paragraph beginning MUST for FP-{identifier:02d}"]
    return []


def check_governance(governance_root, contract, store, inventory, foundations):
    errors = list(contract.errors)
    if not errors:
        document, error = inventory.read(governance_root / CONSTITUTION_PATH, store.markdown)
        errors.extend([error] if error else _validate_principles(document))
    for required in (MANIFEST_PATH, (AGENTS_DOCS_ROOT / router_filename(AGENTS_DOCS_ROOT.name)).as_posix()):
        if not (governance_root / required).is_file():
            errors.append(f"Missing governance authority surface: {required}")
    return list(dict.fromkeys((*errors, *foundations.errors)))
