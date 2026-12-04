import json
import logging
import os
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


logger = logging.getLogger(__name__)
DEFAULT_HTTP_TIMEOUT = 30
DEFAULT_RETRY_DELAY_SECONDS = 60
MAX_RETRY_DELAY_SECONDS = 300
SENSITIVE_KEYS = {"access_token", "authorization", "client_secret", "refresh_token", "token"}
SEARCH_URL = "https://api.x.com/2/tweets/search/recent"
INCLUDE_KEYS = (("users", "id"), ("media", "media_key"), ("tweets", "id"), ("polls", "id"))


@dataclass(frozen=True)
class JsonResponse:
    status: int
    data: Any
    headers: dict[str, str]


class RuntimeRequestError(RuntimeError):
    pass


class UsageError(ValueError):
    pass


def configure_logging() -> None:
    if not logging.getLogger().handlers:
        logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stderr)


def load_env(start_dir: Path, *, max_levels: int = 8) -> Path | None:
    """Load the nearest `.env` upward from start_dir without overriding process variables."""

    resolved = start_dir.resolve()
    for current in (resolved, *resolved.parents)[:max_levels]:
        env_path = current / ".env"
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                key, separator, value = line.strip().partition("=")
                if separator and not key.startswith("#"):
                    os.environ.setdefault(key.strip(), value.strip().strip("'\""))
            return env_path
    return None


def request_json(method: str, url: str, *, headers: Mapping[str, str] | None = None,
                 params: Mapping[str, str] | None = None, form_data: Mapping[str, str] | None = None, context: str) -> JsonResponse:
    request_headers = dict(headers or {})
    body = None
    if form_data is not None:
        body = urlencode(form_data).encode()
        request_headers.setdefault("Content-Type", "application/x-www-form-urlencoded")
    request = Request(url + ("?" + urlencode(params) if params else ""), data=body, headers=request_headers, method=method.upper())
    try:
        with urlopen(request, timeout=DEFAULT_HTTP_TIMEOUT) as response:
            data = _decode(response.read(), f"{context} response", strict=True)
            return JsonResponse(int(response.status), data, dict(response.headers.items()))
    except HTTPError as exc:
        data = _decode(exc.read() if exc.fp else str(exc).encode(), f"{context} error response", strict=False)
        return JsonResponse(int(exc.code), data, dict(exc.headers.items()) if exc.headers is not None else {})
    except URLError as exc:
        raise RuntimeRequestError(f"{context} request failed: {exc.reason}") from exc


def x_get(token: str, url: str, params: Mapping[str, str] | None = None, *, label: str, max_retries: int = 0,
          **wording: str) -> Any:
    """``wording`` overrides message templates; they format label, status, bound, summary, delay, and attempt."""

    messages = {"waiting": "{label} rate limited; waiting {delay} seconds before retry {attempt}/{bound}.",
                "exhausted": "{label} rate limit persisted after bounded retries.",
                "auth": "{label} authentication failed ({status}): {summary}", "failed": "{label} failed ({status}): {summary}", **wording}

    def message(key: str, **values: object) -> str:
        return messages[key].format(label=label, status=response.status, bound=max_retries, **values)

    for attempt in range(1, max_retries + 2):
        response = request_json("GET", url, headers={"Authorization": f"Bearer {token}"}, params=params, context=f"GET {url}")
        if response.status != 429:
            break
        if attempt > max_retries:
            raise RuntimeError(message("exhausted", summary=summarize_payload(response.data)))
        delay = parse_retry_delay_seconds(response.headers)
        logger.warning(message("waiting", delay=delay, attempt=attempt))
        time.sleep(delay)
    if response.status != 200:
        raise RuntimeError(message("auth" if response.status in {401, 403} else "failed", summary=summarize_payload(response.data)))
    return response.data


def merge_includes(includes: dict[str, dict], data: Mapping[str, Any]) -> None:
    for name, key in INCLUDE_KEYS:
        includes.setdefault(name, {}).update((item[key], item) for item in data.get("includes", {}).get(name, []))


def search_recent(token: str, query: str, *, days: int, limit: int, fields: Mapping[str, str], max_retries: int
                  ) -> tuple[list[dict], dict[str, dict]]:
    params = {"query": query, "max_results": "",
              "start_time": (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "sort_order": "relevancy", **fields}
    tweets = []
    includes = {}
    page = 0
    while len(tweets) < limit:
        params["max_results"] = str(max(10, min(limit - len(tweets), 100)))
        data = x_get(token, SEARCH_URL, params, label="Search", max_retries=max_retries)
        if "data" not in data:
            break
        page += 1
        merge_includes(includes, data)
        tweets += data["data"]
        logger.info("  Page %s: +%s tweets (total: %s)", page, len(data["data"]), len(tweets))
        if not data.get("meta", {}).get("next_token"):
            break
        params["pagination_token"] = data["meta"]["next_token"]
    return tweets, includes


def enrich_tweet(tweet: dict, includes: Mapping[str, dict], *, nested: bool = True) -> dict:
    """nested=False keeps the x_search shape: no polls, no referenced-tweet authors."""
    users, item = includes.get("users", {}), dict(tweet)
    if item.get("author_id") in users:
        item["author"] = users[item["author_id"]]
    for field, name in (("media_keys", "media"), ("poll_ids", "polls"))[:1 + nested]:
        if field in item.get("attachments", {}):
            item[name] = [includes[name][key] for key in item["attachments"][field] if key in includes.get(name, {})]
    for ref in item.get("referenced_tweets", []):
        if ref.get("id") in includes.get("tweets", {}):
            ref["tweet_data"] = dict(includes["tweets"][ref["id"]])
            if nested and ref["tweet_data"].get("author_id") in users:
                ref["tweet_data"]["author"] = users[ref["tweet_data"]["author_id"]]
    if users.get(item.get("author_id"), {}).get("username"):
        item["tweet_url"] = f"https://x.com/{users[item['author_id']]['username']}/status/{item['id']}"
    return item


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


def summarize_payload(value: Any) -> str:
    sanitized = sanitize_payload(value)
    rendered = (json.dumps(sanitized, ensure_ascii=False, sort_keys=True, default=str)
                if isinstance(sanitized, (dict, list)) else str(sanitized))
    return rendered if len(rendered) <= 300 else rendered[:297] + "..."


def _chmod(path: Path, label: str) -> None:
    try:
        os.chmod(path, 0o600)
    except OSError:
        logger.debug("Could not set %s mode for %s", label, path, exc_info=True)


def atomic_write_text(target: Path, content: str) -> None:  # owner-only (0600) token storage
    target.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=str(target.parent), delete=False,
                                         prefix=f".{target.name}.", suffix=".tmp") as handle:
            temp_path = Path(handle.name)
            _chmod(temp_path, "temporary file")
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        temp_path.replace(target)
        _chmod(target, "file")
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink(missing_ok=True)


def tweet_text(tweet: Mapping[str, Any]) -> str:
    return tweet.get("note_tweet", {}).get("text") or tweet.get("text", "")


def metrics_line(tweet: Mapping[str, Any]) -> str:
    metrics = tweet.get("public_metrics", {})
    return (f"Likes: {metrics.get('like_count', 0)} | RTs: {metrics.get('retweet_count', 0)} | "
            f"Replies: {metrics.get('reply_count', 0)} | Views: {metrics.get('impression_count', 'N/A')}")


def media_lines(tweet: Mapping[str, Any]) -> list[str]:
    return [f"Media [{item.get('type', '?')}]: {item.get('url') or item.get('preview_image_url', '')}" for item in tweet.get("media", [])]


def write_stdout_line(text: str = "") -> None:
    sys.stdout.write(f"{text}\n")


def write_json_stdout(payload: Any) -> None:
    write_stdout_line(json.dumps(payload, indent=2, ensure_ascii=False, default=str))


def parse_retry_delay_seconds(headers: Mapping[str, str] | None) -> int:
    normalized = {str(key).lower(): str(value) for key, value in (headers or {}).items()}
    for name, offset in (("Retry-After", 0), ("X-Rate-Limit-Reset", int(time.time()))):
        raw = normalized.get(name.lower())
        if raw:
            try:
                return max(1, min(int(float(raw)) - offset, MAX_RETRY_DELAY_SECONDS))
            except ValueError:
                logger.debug("Ignoring non-numeric %s header: %s", name, raw)
    return DEFAULT_RETRY_DELAY_SECONDS


def parse_int_arg(raw_value: str, *, flag_name: str, minimum: int, maximum: int) -> int:
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise UsageError(f"{flag_name} must be an integer.") from exc
    if value < minimum:
        raise UsageError(f"{flag_name} must be >= {minimum}.")
    if value > maximum:
        raise UsageError(f"{flag_name} must be <= {maximum}.")
    return value
