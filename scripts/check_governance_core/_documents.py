import ast
import re
from collections import namedtuple
from pathlib import Path, PurePosixPath
from urllib.parse import unquote


_HEADING = re.compile(r"^[ ]{0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
_FENCE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$")
_DATED_FOLDER = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}-.+$")
_NUMBERED_FOLDER = re.compile(r"^[0-9]{2}-(?P<name>.+)$")
_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
MAX_ROUTED_DOCUMENTS = 10_000
CONSTITUTION_PATH = "AGENTS.md"
ORCHESTRATION_PATH = "Orchestration.md"
DOCS_ROOT = Path("docs")
AGENTS_DOCS_ROOT = DOCS_ROOT / "agents"
PROJECT_DOCS_ROOT = DOCS_ROOT / "project"
SKILL_FILENAME = "SKILL.md"


PythonModule = namedtuple("PythonModule", "tree imports")


def unique_pairs(pairs):
    seen = set()
    for key, _value in pairs:
        if key in seen:
            raise KeyError(key)
        seen.add(key)
    return dict(pairs)


def parse_python(text, filename):
    try:
        tree = ast.parse(text, filename=filename)
    except SyntaxError as exc:
        return None, exc
    return PythonModule(tree, tuple(node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom)))), None


Heading = namedtuple("Heading", "level title line")


class MarkdownDocument(namedtuple("MarkdownDocument", "text operative_lines headings")):
    def section(self, title, *, level=None):
        matches = [heading for heading in self.headings if heading.title == title and level in {None, heading.level}]
        if len(matches) != 1:
            return None
        start = matches[0]
        end_line = next((heading.line for heading in self.headings if heading.line > start.line and heading.level <= start.level),
                        len(self.text.splitlines()) + 1)
        return parse_markdown("\n".join(line for number, line in self.operative_lines if start.line < number < end_line))

    def markers(self, token):
        pattern = re.compile(rf"<!-- {re.escape(token)} (\S(?:.*\S)?) -->")
        values, errors = [], []
        for _number, line in self.operative_lines:
            if token not in line or line.lstrip().startswith(">"):
                continue
            match = pattern.fullmatch(line.strip())
            if match is None:
                errors.append(f"malformed {token.rstrip(':')} marker: {line.strip()!r}")
            else:
                values.append(match.group(1))
        return tuple(values), tuple(errors)

    def positive_integer_declaration(self, key, owner_label):
        declarations = [line for _number, line in self.operative_lines if line.strip().startswith(key)]
        match = re.fullmatch(rf"{re.escape(key)}: ([1-9][0-9]*)", declarations[0]) if len(declarations) == 1 else None
        if match is None:
            return None, [f"{owner_label} must declare exactly one positive {key}"]
        return int(match.group(1)), []


class DocumentStore:
    def __init__(self):
        self._text, self._markdown, self._python = {}, {}, {}

    def read_text(self, path):
        if path in self._text:
            return self._text[path]
        try:
            with path.open("r", encoding="utf-8", newline="") as handle:
                result = (handle.read(), None)
        except FileNotFoundError:
            result = (None, f"Missing required file: {path}")
        except UnicodeDecodeError as exc:
            result = (None, f"Invalid UTF-8 in {path}: byte {exc.start}")
        except OSError as exc:
            result = (None, f"Unable to read {path}: {exc}")
        self._text[path] = result
        return result

    def markdown(self, path):
        if path not in self._markdown:
            text, error = self.read_text(path)
            self._markdown[path] = (parse_markdown(text), None) if text is not None else (None, error)
        return self._markdown[path]

    def python_module(self, path, text):
        key = (path, text)
        if key not in self._python:
            self._python[key] = parse_python(text, str(path))
        return self._python[key]


def parse_markdown(text):
    operative, headings, fence_char, fence_length = [], [], None, 0
    for line_no, line in enumerate(text.splitlines(), start=1):
        fence = _FENCE.match(line)
        if fence:
            marker = fence.group(1)
            if fence_char is None:
                fence_char, fence_length = marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_length:
                fence_char, fence_length = None, 0
            continue
        if fence_char is not None or line.startswith(("    ", "\t")):
            continue
        operative.append((line_no, line))
        match = _HEADING.match(line)
        if match:
            headings.append(Heading(len(match.group(1)), match.group(2).strip(), line_no))
    return MarkdownDocument(text, tuple(operative), tuple(headings))


def _authority_name(folder_name):
    numbered = _NUMBERED_FOLDER.match(folder_name)
    return numbered.group("name") if numbered else "evidence" if _DATED_FOLDER.match(folder_name) else folder_name


def router_filename(folder_name):
    return f"{_authority_name(folder_name)}_index.md"


def primary_leaf_filename(folder_name):
    return f"{_authority_name(folder_name)}.md"


def normalize_link(raw_target):
    target = unquote(raw_target.strip())
    if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("/"):
        return None
    target = target.split("?", 1)[0].split("#", 1)[0].replace("\\", "/")
    parts = [part for part in target.split("/") if part not in {"", "."}]
    if any(part == ".." for part in parts):
        return None
    return "/".join(parts) or None


def router_targets(document):
    errors, targets = [], []
    content = [(line_no, line) for line_no, line in document.operative_lines if line.strip()]
    if not content or not _HEADING.match(content[0][1]):
        return targets, ["Router must begin with a Markdown heading."]
    for line_no, line in content[1:]:
        stripped = line.strip()
        if not stripped.startswith("- "):
            errors.append(f"line {line_no}: router must remain routing-only (title and route bullets)")
            continue
        if "Required when:" not in stripped:
            errors.append(f"line {line_no}: route is missing 'Required when:'")
        if not (match := _LINK.search(stripped)):
            errors.append(f"line {line_no}: route is missing a Markdown link")
            continue
        if (target := normalize_link(match.group(1))) is None:
            errors.append(f"line {line_no}: invalid or out-of-bounds route target {match.group(1)!r}")
            continue
        targets.append(target)
    return targets, errors


def routed_markdown_corpus(governance_root, store, available_markdown, *,
                           reserved_paths=()):
    docs_root = governance_root / AGENTS_DOCS_ROOT
    available = {path.relative_to(governance_root).as_posix(): path for path in available_markdown
                 if docs_root in path.parents}
    directories = {parent.relative_to(governance_root).as_posix()
                   for path in available.values() for parent in (path.parent, *path.parent.parents)
                   if parent == docs_root or docs_root in parent.parents}
    folded = {key.casefold() for key in (*directories, *available)}
    errors, leaves, visited, active = [], [], set(reserved_paths), set()

    def visit(router):
        key = router.relative_to(governance_root).as_posix()
        if router in active:
            errors.append(f"Governance docs router cycle detected at {router}")
            return
        if router in visited:
            errors.append(f"Governance docs router is referenced more than once: {router}")
            return
        if key not in available:
            errors.append(f"Governance docs router is missing or aliased: {router}")
            return
        if len(visited) >= MAX_ROUTED_DOCUMENTS:
            errors.append(f"Governance docs topology exceeded {MAX_ROUTED_DOCUMENTS} Markdown documents")
            return
        visited.add(router)
        active.add(router)
        document, read_error = store.markdown(router)
        targets, route_errors = router_targets(document) if document else ([], [read_error or ""])
        errors.extend(f"{router}: {error}" for error in route_errors)
        if len({value.casefold() for value in targets}) != len(targets):
            errors.append(f"{router}: duplicate route target")
        for value in dict.fromkeys(targets):
            candidate = router.parent.joinpath(*PurePosixPath(value).parts)
            candidate_key = candidate.relative_to(governance_root).as_posix()
            if not candidate_key.startswith(AGENTS_DOCS_ROOT.as_posix() + "/"):
                errors.append(f"{router}: route target escapes governance docs root: {value}")
            elif candidate_key in directories:
                visit(candidate / router_filename(candidate.name))
            elif candidate_key not in available and candidate_key.casefold() in folded:
                errors.append(f"{router}: route target has noncanonical spelling: {value}")
            elif candidate.suffix.lower() != ".md":
                if candidate.is_dir():
                    errors.append(f"{router}: directory route is missing its canonical child router: {value}")
                elif not candidate.exists():
                    errors.append(f"{router}: route target does not exist: {value}")
            elif candidate_key not in available:
                errors.append(f"{router}: Markdown route target is missing, aliased, or unreadable: {value}")
            elif candidate.name == router_filename(candidate.parent.name):
                visit(candidate)
            elif candidate in visited:
                errors.append(f"Governance document is routed more than once: {candidate}")
            else:
                _leaf, read_error = store.markdown(candidate)
                if read_error:
                    errors.append(read_error)
                    continue
                visited.add(candidate)
                leaves.append(candidate_key)
        active.remove(router)

    visit(docs_root / router_filename(docs_root.name))
    return tuple(leaves), errors


def frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    values = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return values
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if match:
            values[match.group(1)] = match.group(2).strip() or "<nested>"
    return {}


def declared_doc_types(policy_text):
    matches = re.findall(r"^[ ]{0,3}doc_type:\s*([a-z]+(?:\|[a-z]+)+)\s*$", policy_text, re.MULTILINE)
    values = tuple(dict.fromkeys(matches[0].split("|"))) if matches else ()
    return values if all(match.split("|") == list(values) for match in matches) else ()
