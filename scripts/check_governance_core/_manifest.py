from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scripts.check_governance_core._declared_paths import canonical_relative, resolve_declared_file
from scripts.check_governance_core._documents import DocumentStore
from scripts.check_governance_core._inventory import RepositoryInventory


MANIFEST_PATH = "agents-manifest.yaml"
_TOP_LEVEL_KEYS = {
    "version", "ssot_owner", "update_trigger", "description",
    "routing_mode", "fallback_authorities", "semantic_queries", "profiles",
}
_PROFILE_KEYS = {"detect", "authorities"}
_DETECT_KEYS = {"keywords", "code_patterns", "file_globs", "signals"}


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [key for key, _value in pairs]
    duplicates = sorted({key for key in keys if keys.count(key) > 1})
    if duplicates:
        raise ValueError(f"duplicate mapping key {duplicates[0]!r}")
    return dict(pairs)


def parse_manifest(text: str) -> dict[str, Any]:
    """Parse the manifest, written in the JSON subset of YAML, with the standard-library JSON reader."""

    try:
        parsed = json.loads(text, object_pairs_hook=_unique_keys)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON-subset YAML at line {exc.lineno}: {exc.msg}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("manifest root must be a mapping")
    return parsed


def _canonical_key(value: str) -> str | None:
    declared = canonical_relative(value)
    return None if declared is None else "/".join(part.casefold() for part in declared.parts)


def _string_list(value: object) -> bool:
    return isinstance(value, list) and bool(value) and all(isinstance(item, str) and item.strip() for item in value)


def _structure_errors(data: dict[str, Any]) -> tuple[list[str], list[tuple[str, object]]]:
    errors = [f"missing required top-level key: {key}" for key in sorted(_TOP_LEVEL_KEYS - set(data))]
    errors += [f"unsupported top-level key: {key}" for key in sorted(set(data) - _TOP_LEVEL_KEYS)]
    if data.get("version") != 3:
        errors.append("version must be 3")
    if data.get("ssot_owner") != MANIFEST_PATH:
        errors.append(f"ssot_owner must be {MANIFEST_PATH}")
    for field in ("update_trigger", "description"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"{field} must be a non-empty string")
    if data.get("routing_mode") not in {"union", "first_match"}:
        errors.append("routing_mode must be union or first_match")
    profiles = data.get("profiles")
    if not isinstance(profiles, dict) or not profiles:
        errors.append("profiles must be a non-empty mapping")
        profiles = {}
    semantic = data.get("semantic_queries", {})
    if not isinstance(semantic, dict):
        errors.append("semantic_queries must be a mapping")
        semantic = {}
    authority_lists: list[tuple[str, object]] = [("fallback_authorities", data.get("fallback_authorities"))]
    for name, profile in profiles.items():
        label = f"profiles.{name}"
        if not isinstance(profile, dict):
            errors.append(f"{label} must be a mapping")
            continue
        errors += [f"{label} missing required key: {key}" for key in sorted(_PROFILE_KEYS - set(profile))]
        errors += [f"{label} has unsupported key: {key}" for key in sorted(set(profile) - _PROFILE_KEYS)]
        detect = profile.get("detect")
        if not isinstance(detect, dict) or not detect:
            errors.append(f"{label}.detect must be a non-empty mapping")
        else:
            errors += [f"{label}.detect has unsupported key: {key}" for key in sorted(set(detect) - _DETECT_KEYS)]
            for signal_name, signals in detect.items():
                if not isinstance(signals, list):
                    errors.append(f"{label}.detect.{signal_name} must be a list")
                elif any(not isinstance(signal, str) or not signal for signal in signals):
                    errors.append(f"{label}.detect.{signal_name} contains an invalid signal")
        authority_lists.append((f"{label}.authorities", profile.get("authorities")))
    for name, queries in semantic.items():
        if name not in profiles:
            errors.append(f"semantic_queries.{name} has no profile")
        if not _string_list(queries):
            errors.append(f"semantic_queries.{name} must be a non-empty string list")
    return errors, authority_lists


def validate_manifest(
    governance_root: Path,
    store: DocumentStore,
    inventory: RepositoryInventory,
    mandatory_authorities: tuple[str, ...],
) -> tuple[dict[str, Any] | None, list[str]]:
    path, validation_error = inventory.validate_file(governance_root / MANIFEST_PATH)
    if validation_error:
        return None, [validation_error]
    text, read_error = store.read_text(path)  # type: ignore[arg-type]
    if read_error:
        return None, [read_error]
    try:
        data = parse_manifest(text or "")
    except ValueError as exc:
        return None, [f"{MANIFEST_PATH}: {exc}"]
    errors, authority_lists = _structure_errors(data)
    mandatory = {_canonical_key(value) for value in mandatory_authorities}
    for label, values in authority_lists:
        if not isinstance(values, list) or not values:
            errors.append(f"{label} must be a non-empty list")
            continue
        seen: set[str] = set()
        for value in values:
            key = _canonical_key(value) if isinstance(value, str) else None
            if key is None:
                errors.append(f"{label} contains an invalid authority path: {value!r}")
                continue
            if key in seen:
                errors.append(f"{label} contains a duplicate authority path: {value}")
            seen.add(key)
            if key in mandatory:
                errors.append(f"{label} contains mandatory foundation authority: {value}")
            _candidate, path_error = resolve_declared_file(governance_root, value)
            if path_error:
                errors.append(f"{label} authority {path_error}")
    return data, [f"{MANIFEST_PATH}: {error}" for error in errors]
