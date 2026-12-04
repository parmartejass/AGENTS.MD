import json
import re

from scripts.check_governance_core._declared_paths import canonical_relative, resolve_declared


class ManifestSyntaxError(ValueError):
    pass


MANIFEST_PATH = "agents-manifest.yaml"
_KEY = re.compile(r"^[A-Za-z0-9_]+$")
_TOP_LEVEL_KEYS = {"version", "ssot_owner", "update_trigger", "description", "routing_mode", "fallback_authorities",
                   "semantic_queries", "profiles"}
_PROFILE_KEYS = {"detect", "authorities"}
_DETECT_KEYS = {"keywords", "code_patterns", "file_globs", "signals"}


def _strip_comment(value):
    quote, escaped = None, False
    for index, char in enumerate(value):
        if escaped:
            escaped = False
        elif quote == '"' and char == "\\":
            escaped = True
        elif char in "\"'":
            quote = None if quote == char else char if quote is None else quote
        elif char == "#" and quote is None and (index == 0 or value[index - 1].isspace()):
            return value[:index].rstrip()
    if quote is not None:
        raise ManifestSyntaxError("unterminated quoted scalar")
    return value.rstrip()


def _scalar(raw, line_no):
    value = _strip_comment(raw).strip()
    if value in ("[]", "{}"):
        return [] if value == "[]" else {}
    if value.startswith('"'):
        try:
            return json.loads(value)
        except json.JSONDecodeError as exc:
            raise ManifestSyntaxError(f"line {line_no}: invalid double-quoted scalar: {exc.msg}") from exc
    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            raise ManifestSyntaxError(f"line {line_no}: unterminated single-quoted scalar")
        if "'" in value[1:-1].replace("''", ""):
            raise ManifestSyntaxError(f"line {line_no}: invalid single-quoted scalar")
        return value[1:-1].replace("''", "'")
    if value.endswith(":") or "\t" in value or re.search(r":\s|[][{}\"]", value) or value.startswith(("!", "&", "*")):
        raise ManifestSyntaxError(f"line {line_no}: unsupported or malformed scalar {value!r}")
    if value in {"true", "false"}:
        return value == "true"
    if re.fullmatch(r"[0-9]+", value):
        return int(value)
    if not value:
        raise ManifestSyntaxError(f"line {line_no}: missing scalar")
    return value


def parse_manifest(text):
    raw_lines, tokens, index = text.splitlines(), [], 0
    while index < len(raw_lines):
        line_no, line = index + 1, raw_lines[index]
        index += 1
        if "\t" in line[: len(line) - len(line.lstrip())]:
            raise ManifestSyntaxError(f"line {line_no}: tabs are not valid indentation")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent % 2:
            raise ManifestSyntaxError(f"line {line_no}: indentation must use two-space steps")
        content = line[indent:]
        if content.endswith(("|", ">-", ">")):
            match = re.fullmatch(r"([A-Za-z0-9_]+):\s*(\||>-|>)", content)
            if not match:
                raise ManifestSyntaxError(f"line {line_no}: malformed block scalar")
            parts = []
            while index < len(raw_lines):
                child = raw_lines[index]
                child_indent = len(child) - len(child.lstrip(" "))
                if child.strip() and child_indent <= indent:
                    break
                index += 1
                if child.strip() and child_indent != indent + 2:
                    raise ManifestSyntaxError(f"line {index}: block scalar content must use exactly two additional spaces")
                if child.strip():
                    parts.append(child[indent + 2:].strip())
            rendered = ("\n" if match.group(2) == "|" else " ").join(parts)
            content = f"{match.group(1)}: {json.dumps(rendered)}"
        tokens.append((line_no, indent, content))

    def parse_node(position, indent):
        if position >= len(tokens) or tokens[position][1] != indent:
            raise ManifestSyntaxError("unexpected end of nested value")
        node = [] if tokens[position][2].startswith("- ") else {}
        while position < len(tokens) and tokens[position][1] >= indent:
            line_no, current_indent, content = tokens[position]
            position += 1
            if current_indent > indent:
                raise ManifestSyntaxError(f"line {line_no}: unexpected indentation")
            if isinstance(node, list):
                if not content.startswith("- "):
                    raise ManifestSyntaxError(f"line {line_no}: cannot mix mapping and list entries")
                if not content[2:].strip():
                    raise ManifestSyntaxError(f"line {line_no}: nested list items are unsupported")
                node.append(_scalar(content[2:].strip(), line_no))
                continue
            if content.startswith("- ") or ":" not in content:
                raise ManifestSyntaxError(f"line {line_no}: expected mapping entry")
            key, raw = content.split(":", 1)
            key = key.strip()
            if not _KEY.fullmatch(key):
                raise ManifestSyntaxError(f"line {line_no}: invalid mapping key {key!r}")
            if key in node:
                raise ManifestSyntaxError(f"line {line_no}: duplicate mapping key {key!r}")
            if raw.strip():
                node[key] = _scalar(raw.strip(), line_no)
            elif position >= len(tokens) or tokens[position][1] <= indent:
                raise ManifestSyntaxError(f"line {line_no}: missing nested value for {key}")
            elif tokens[position][1] != indent + 2:
                raise ManifestSyntaxError(f"line {tokens[position][0]}: invalid nesting depth")
            else:
                node[key], position = parse_node(position, indent + 2)
        return node, position

    if not tokens:
        raise ManifestSyntaxError("manifest is empty")
    if tokens[0][1] != 0:
        raise ManifestSyntaxError(f"line {tokens[0][0]}: top-level content must not be indented")
    parsed, consumed = parse_node(0, 0)
    if consumed != len(tokens) or not isinstance(parsed, dict):
        raise ManifestSyntaxError("manifest root must be a mapping")
    return parsed


def _canonical_key(value):
    declared = canonical_relative(value)
    return declared and declared.as_posix().casefold()


def validate_manifest(governance_root, store, inventory, mandatory_authorities):
    text, error = inventory.read(governance_root / MANIFEST_PATH, store.read_text)
    if error:
        return None, [error]
    try:
        data = parse_manifest(text)
    except ManifestSyntaxError as exc:
        return None, [f"{MANIFEST_PATH}: {exc}"]
    errors = []

    def e(message):
        errors.append(f"{MANIFEST_PATH}: {message}")

    for key in sorted(_TOP_LEVEL_KEYS - set(data)):
        e(f"missing required top-level key: {key}")
    for key in sorted(set(data) - _TOP_LEVEL_KEYS):
        e(f"unsupported top-level key: {key}")
    if data.get("version") != 3:
        e("version must be 3")
    if data.get("ssot_owner") != MANIFEST_PATH:
        e(f"ssot_owner must be {MANIFEST_PATH}")
    for field in ("update_trigger", "description"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            e(f"{field} must be a non-empty string")
    if data.get("routing_mode") not in {"union", "first_match"}:
        e("routing_mode must be union or first_match")
    profiles, fallback, semantic = data.get("profiles"), data.get("fallback_authorities"), data.get("semantic_queries", {})
    if not isinstance(profiles, dict) or not profiles:
        e("profiles must be a non-empty mapping")
        profiles = {}
    if not isinstance(fallback, list) or not fallback:
        e("fallback_authorities must be a non-empty list")
        fallback = []
    if not isinstance(semantic, dict):
        e("semantic_queries must be a mapping")
        semantic = {}
    authority_lists = [("fallback_authorities", fallback)]
    for name, profile in profiles.items():
        if not isinstance(profile, dict):
            e(f"profiles.{name} must be a mapping")
            continue
        for key in sorted(_PROFILE_KEYS - set(profile)):
            e(f"profiles.{name} missing required key: {key}")
        for key in sorted(set(profile) - _PROFILE_KEYS):
            e(f"profiles.{name} has unsupported key: {key}")
        detect = profile.get("detect")
        if not isinstance(detect, dict) or not detect:
            e(f"profiles.{name}.detect must be a non-empty mapping")
        else:
            for signal_name in sorted(set(detect) - _DETECT_KEYS):
                e(f"profiles.{name}.detect has unsupported key: {signal_name}")
            for signal_name, signals in detect.items():
                if not isinstance(signals, list):
                    e(f"profiles.{name}.detect.{signal_name} must be a list")
                elif any(not isinstance(signal, str) or not signal for signal in signals):
                    e(f"profiles.{name}.detect.{signal_name} contains an invalid signal")
        authority_lists.append((f"profiles.{name}.authorities", profile.get("authorities")))
    for name, queries in semantic.items():
        if name not in profiles:
            e(f"semantic_queries.{name} has no profile")
        if not isinstance(queries, list) or not queries or any(not isinstance(item, str) or not item.strip() for item in queries):
            e(f"semantic_queries.{name} must be a non-empty string list")
    mandatory_keys = {_canonical_key(value) for value in mandatory_authorities}
    mandatory_targets = [target for target, _error in (resolve_declared(governance_root, value) for value in mandatory_authorities) if target]
    for label, values in authority_lists:
        if not isinstance(values, list) or not values:
            e(f"{label} must be a non-empty list")
            continue
        seen, seen_targets = set(), []
        for value in values:
            if not isinstance(value, str):
                e(f"{label} contains a non-string authority")
                continue
            key = _canonical_key(value)
            if key is None:
                e(f"{label} contains an invalid authority path: {value!r}")
                continue
            if key in seen:
                e(f"{label} contains a duplicate authority path: {value}")
            seen.add(key)
            if key in mandatory_keys:
                e(f"{label} contains mandatory foundation authority: {value}")
            candidate, path_error = resolve_declared(governance_root, value)
            if path_error:
                e(f"{label} authority {path_error}")
                continue
            if any(map(candidate.samefile, mandatory_targets)) and key not in mandatory_keys:
                e(f"{label} aliases a mandatory foundation authority: {value}")
            if any(map(candidate.samefile, seen_targets)):
                e(f"{label} aliases an earlier authority: {value}")
            seen_targets.append(candidate)
    return data, errors
