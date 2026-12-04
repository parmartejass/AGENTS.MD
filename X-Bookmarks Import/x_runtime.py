from __future__ import annotations

import json
import logging
import os
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


logger = logging.getLogger(__name__)
DEFAULT_HTTP_TIMEOUT = 30
MAX_RETRY_DELAY_SECONDS = 300
SENSITIVE_KEYS = {"access_token", "authorization", "client_secret", "refresh_token", "token"}


@dataclass(frozen=True)
class JsonResponse:
    status: int
    data: Any
    headers: dict[str, str]


class RuntimeRequestError(RuntimeError):
    """Raised when a runtime HTTP request fails or returns invalid JSON."""


class UsageError(ValueError):
    """Raised for controlled CLI usage failures."""


def configure_logging(*, level: int = logging.INFO) -> None:
    if not logging.getLogger().handlers:
        logging.basicConfig(level=level, format="%(message)s", stream=sys.stderr)


def load_env(start_dir: Path, *, max_levels: int = 8) -> Path | None:
    """Load the nearest `.env` upward from start_dir without overriding process variables."""

    current = start_dir.resolve()
    for _ in range(max_levels):
        env_path = current / ".env"
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                key, separator, value = line.strip().partition("=")
                if separator and not key.startswith("#"):
                    os.environ.setdefault(key.strip(), value.strip().strip("'\""))
            return env_path
        if current.parent == current:
            break
        current = current.parent
    return None


def request_json(method: str, url: str, *, headers: Mapping[str, str] | None = None,
                 params: Mapping[str, str] | None = None, form_data: Mapping[str, str] | None = None,
                 timeout: int = DEFAULT_HTTP_TIMEOUT, context: str) -> JsonResponse:
    request_headers = dict(headers or {})
    body = None
    if form_data is not None:
        body = urlencode(form_data).encode()
        request_headers.setdefault("Content-Type", "application/x-www-form-urlencoded")
    full_url = url + ("?" + urlencode(params) if params else "")
    request = Request(full_url, data=body, headers=request_headers, method=method.upper())
    try:
        with urlopen(request, timeout=timeout) as response:
            data = _decode(response.read(), f"{context} response", strict=True)
            return JsonResponse(int(response.status), data, dict(response.headers.items()))
    except HTTPError as exc:
        data = _decode(exc.read() if exc.fp else str(exc).encode(), f"{context} error response", strict=False)
        return JsonResponse(int(exc.code), data, dict(exc.headers.items()) if exc.headers is not None else {})
    except URLError as exc:
        raise RuntimeRequestError(f"{context} request failed: {exc.reason}") from exc


def bearer_get(token: str, url: str, params: Mapping[str, str] | None = None) -> JsonResponse:
    return request_json("GET", url, headers={"Authorization": f"Bearer {token}"}, params=params, context=f"GET {url}")


def _decode(raw: bytes, context: str, *, strict: bool) -> Any:
    try:
        return json.loads(raw.decode("utf-8", "strict" if strict else "replace"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        if strict:
            raise RuntimeRequestError(f"{context} was not valid JSON.") from exc
        logger.warning("%s was not valid JSON; using text payload.", context)
        return raw.decode("utf-8", "replace")


def sanitize_payload(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: "<redacted>" if str(key).lower() in SENSITIVE_KEYS else sanitize_payload(item)
                for key, item in value.items()}
    if isinstance(value, list):
        return [sanitize_payload(item) for item in value]
    return value


def summarize_payload(value: Any, *, max_length: int = 300) -> str:
    sanitized = sanitize_payload(value)
    rendered = (json.dumps(sanitized, ensure_ascii=False, sort_keys=True, default=str)
                if isinstance(sanitized, (dict, list)) else str(sanitized))
    return rendered if len(rendered) <= max_length else rendered[: max_length - 3] + "..."


def _chmod(path: Path, mode: int) -> None:
    try:
        os.chmod(path, mode)
    except OSError:
        logger.debug("Could not set file mode for %s", path, exc_info=True)


def atomic_write_text(target: Path, content: str, *, encoding: str = "utf-8", mode: int = 0o600) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding=encoding, dir=str(target.parent), delete=False,
                                         prefix=f".{target.name}.", suffix=".tmp") as handle:
            temp_path = Path(handle.name)
            _chmod(temp_path, mode)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        temp_path.replace(target)
        _chmod(target, mode)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink(missing_ok=True)


def write_stdout_line(text: str = "") -> None:
    sys.stdout.write(f"{text}\n")


def write_json_stdout(payload: Any) -> None:
    write_stdout_line(json.dumps(payload, indent=2, ensure_ascii=False, default=str))


def parse_retry_delay_seconds(headers: Mapping[str, str] | None, *, default_seconds: int = 60,
                              max_seconds: int = MAX_RETRY_DELAY_SECONDS) -> int:
    """Bound the wait from Retry-After, else X-Rate-Limit-Reset, else the default."""

    normalized = {str(key).lower(): str(value) for key, value in (headers or {}).items()}
    for name, offset in (("retry-after", 0), ("x-rate-limit-reset", int(time.time()))):
        raw = normalized.get(name)
        if raw:
            try:
                return max(1, min(int(float(raw)) - offset, max_seconds))
            except ValueError:
                logger.debug("Ignoring non-numeric %s header: %s", name, raw)
    return max(1, min(default_seconds, max_seconds))


def parse_int_arg(raw_value: str, *, flag_name: str, minimum: int | None = None, maximum: int | None = None) -> int:
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise UsageError(f"{flag_name} must be an integer.") from exc
    if minimum is not None and value < minimum:
        raise UsageError(f"{flag_name} must be >= {minimum}.")
    if maximum is not None and value > maximum:
        raise UsageError(f"{flag_name} must be <= {maximum}.")
    return value
