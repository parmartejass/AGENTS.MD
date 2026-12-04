import ast
import re
from collections import namedtuple
from pathlib import Path, PurePosixPath
from urllib.parse import unquote


_HEADING = re.compile(r"^[ ]{0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
_FENCE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$")
_NUMBERED_FOLDER = re.compile(r"^[0-9]{2}-(?P<name>.+)$")
_DATED_FOLDER = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}-.+$")
_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
MAX_ROUTED_DOCUMENTS = 10_000
CONSTITUTION_PATH = "AGENTS.md"
ORCHESTRATION_PATH = "Orchestration.md"
DOCS_ROOT = Path("docs")
AGENTS_DOCS_ROOT = DOCS_ROOT / "agents"
PROJECT_DOCS_ROOT = DOCS_ROOT / "project"
SKILL_FILENAME = "SKILL.md"
Heading = namedtuple("Heading", "level title line")
PythonModule = namedtuple("PythonModule", "tree imports")


class MarkdownDocument(namedtuple("MarkdownDocument", "text operative_lines headings")):
    def section(self, title, *, level=None):
        matches = [heading for heading in self.headings if heading.title == title and level in (None, heading.level)]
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
            if token in line and not line.lstrip().startswith(">"):
                match = pattern.fullmatch(line.strip())
                if match:
                    values.append(match.group(1))
                else:
                    errors.append(f"malformed {token.rstrip(':')} marker: {line.strip()!r}")
        return tuple(values), tuple(errors)

    def positive_integer_declaration(self, key, owner_label):
        declarations = [line for _number, line in self.operative_lines if line.strip().startswith(key)]
        match = len(declarations) == 1 and re.fullmatch(rf"{re.escape(key)}: ([1-9][0-9]*)", declarations[0])
        if not match:
            return None, [f"{owner_label} must declare exactly one positive {key}"]
        try:
            return int(match.group(1)), []
        except ValueError:
            return None, [f"{owner_label} {key} is not a supported integer"]


class DocumentStore:
    def __init__(self):
        self._resolved, self._text, self._markdown, self._python = {}, {}, {}, {}

    def read_text(self, path):
        resolved = self._resolve(path)
        if resolved not in self._text:
            try:
                with resolved.open("r", encoding="utf-8", newline="") as handle:
                    result = handle.read(), None
            except FileNotFoundError:
                result = None, f"Missing required file: {path}"
            except UnicodeDecodeError as exc:
                result = None, f"Invalid UTF-8 in {path}: byte {exc.start}"
            except OSError as exc:
                result = None, f"Unable to read {path}: {exc}"
            self._text[resolved] = result
        return self._text[resolved]

    def markdown(self, path):
        resolved = self._resolve(path)
        if resolved not in self._markdown:
            text, error = self.read_text(path)
            self._markdown[resolved] = (parse_markdown(text), None) if text is not None else (None, error)
        return self._markdown[resolved]

    def python_module(self, path, text):
        key = (self._resolve(path), text)
        if key not in self._python:
            try:
                tree = ast.parse(text, filename=str(path))
            except SyntaxError as exc:
                self._python[key] = None, exc
            else:
                nodes = [tree]
                for node in nodes:
                    nodes.extend(child for child in ast.iter_child_nodes(node)
                                 if isinstance(child, (ast.stmt, ast.excepthandler, ast.match_case)))
                imports = tuple(node for node in nodes if isinstance(node, (ast.Import, ast.ImportFrom)))
                self._python[key] = PythonModule(tree, imports), None
        return self._python[key]

    def _resolve(self, path):
        if path not in self._resolved:
            self._resolved[path] = path.resolve()
        return self._resolved[path]


def parse_markdown(text):
    operative, headings, fence = [], [], None
    for line_no, line in enumerate(text.splitlines(), start=1):
        match = _FENCE.match(line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
        elif fence is None and not line.startswith(("    ", "\t")):
            operative.append((line_no, line))
            heading = _HEADING.match(line)
            if heading:
                headings.append(Heading(len(heading.group(1)), heading.group(2).strip(), line_no))
    return MarkdownDocument(text, tuple(operative), tuple(headings))


def router_filename(folder_name):
    numbered = _NUMBERED_FOLDER.match(folder_name)
    name = numbered.group("name") if numbered else "evidence" if _DATED_FOLDER.match(folder_name) else folder_name
    return f"{name}_index.md"


def primary_leaf_filename(folder_name):
    return router_filename(folder_name)[:-len("_index.md")] + ".md"


def normalize_link(raw_target):
    target = unquote(raw_target.strip())
    if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith(("//", "/")):
        return None
    target = target.split("?", 1)[0].split("#", 1)[0].replace("\\", "/")
    while target.startswith("./"):
        target = target[2:]
    parts = [part for part in target.split("/") if part not in {"", "."}]
    return None if ".." in parts else "/".join(parts) or None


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
        match = _LINK.search(stripped)
        target = match and normalize_link(match.group(1))
        if not match:
            errors.append(f"line {line_no}: route is missing a Markdown link")
        elif target is None:
            errors.append(f"line {line_no}: invalid or out-of-bounds route target {match.group(1)!r}")
        else:
            targets.append(target)
    return targets, errors


def routed_markdown_corpus(governance_root, store, available_markdown, *, reserved_paths=()):
    docs_root = governance_root / AGENTS_DOCS_ROOT
    available, directories = {}, set()
    for path in available_markdown:
        try:
            available[path.relative_to(governance_root).as_posix()] = path
        except ValueError:
            continue
        directories.update(parent.relative_to(governance_root).as_posix() for parent in (path.parent, *path.parent.parents)
                           if parent == docs_root or docs_root in parent.parents)
    folded_directories = {key.casefold() for key in directories}
    errors, leaves, visited_routers, active_routers, identities = [], {}, set(), set(), {}

    def register_identity(path):
        try:
            metadata = path.stat(follow_symlinks=False)
        except OSError as exc:
            errors.append(f"Unable to inspect routed governance document {path}: {exc}")
            return False
        prior = identities.setdefault((metadata.st_dev, metadata.st_ino), path)
        if prior != path:
            errors.append(f"Governance document aliases another routed path: {path} -> {prior}")
        return prior == path

    for reserved in reserved_paths:
        register_identity(reserved)

    def visit(router):
        if router in active_routers:
            return errors.append(f"Governance docs router cycle detected at {router}")
        if router in visited_routers:
            return errors.append(f"Governance docs router is referenced more than once: {router}")
        router = available.get(router.relative_to(governance_root).as_posix()) or errors.append(
            f"Governance docs router is missing or aliased: {router}")
        if router is None or not register_identity(router):
            return
        if len(visited_routers) + len(leaves) >= MAX_ROUTED_DOCUMENTS:
            return errors.append(f"Governance docs topology exceeded {MAX_ROUTED_DOCUMENTS} Markdown documents")
        visited_routers.add(router)
        document, read_error = store.markdown(router)
        if read_error:
            return errors.append(read_error)
        active_routers.add(router)
        targets, route_errors = router_targets(document)
        errors.extend(f"{router}: {error}" for error in route_errors)
        seen_targets = set()
        for value in targets:
            if value.casefold() in seen_targets:
                errors.append(f"{router}: duplicate route target {value}")
                continue
            seen_targets.add(value.casefold())
            candidate = router.parent.joinpath(*PurePosixPath(value).parts)
            try:
                key = candidate.relative_to(docs_root) and candidate.relative_to(governance_root).as_posix()
            except ValueError:
                errors.append(f"{router}: route target escapes governance docs root: {value}")
                continue
            if key in directories:
                visit(candidate / router_filename(candidate.name))
            elif key.casefold() in folded_directories:
                errors.append(f"{router}: route target has noncanonical spelling: {value}")
            elif candidate.suffix.lower() != ".md":
                if candidate.is_dir():
                    errors.append(f"{router}: directory route is missing its canonical child router: {value}")
                elif not candidate.exists():
                    errors.append(f"{router}: route target does not exist: {value}")
            elif key not in available:
                errors.append(f"{router}: Markdown route target is missing, aliased, unreadable, or noncanonical: {value}")
            elif available[key].name == router_filename(available[key].parent.name):
                visit(available[key])
            elif key in leaves:
                errors.append(f"Governance document is routed more than once: {available[key]}")
            elif register_identity(available[key]):
                read_error = store.markdown(available[key])[1]
                if read_error:
                    errors.append(read_error)
                else:
                    leaves[key] = None
        active_routers.remove(router)

    visit(docs_root / router_filename(docs_root.name))
    return tuple(leaves), errors


def frontmatter(text):
    lines, values = text.splitlines(), {}
    for line in lines[1:] if lines and lines[0].strip() == "---" else ():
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
