"""Export the last DAYS_BACK days of X bookmarks with full data (OAuth 2.0 PKCE, standard library only).

The first run opens a browser for authorization and saves the token; later runs reuse or refresh it.
Usage: python3 fetch_bookmarks.py
"""

from __future__ import annotations

import logging
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from x_bookmarks_auth import AuthConfig, get_access_token
from x_bookmarks_bookmarks import enrich, fetch_bookmarks, fetch_current_user, save_bookmarks
from x_runtime import configure_logging, load_env


configure_logging()
logger = logging.getLogger(__name__)

DAYS_BACK = 15
SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SCRIPT_DIR / "data"
OUTPUT_DIR.mkdir(exist_ok=True)
TOKEN_FILE = SCRIPT_DIR / ".x_token.json"
REDIRECT_URI = "http://127.0.0.1:8765/callback"
SCOPES = "bookmark.read tweet.read users.read offline.access"

load_env(SCRIPT_DIR)
CLIENT_ID = os.environ.get("X_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("X_CLIENT_SECRET", "")


def main() -> None:
    if not CLIENT_ID or not CLIENT_SECRET:
        logger.error("X_CLIENT_ID and X_CLIENT_SECRET are required in .env.")
        raise SystemExit(1)
    since = datetime.now(timezone.utc) - timedelta(days=DAYS_BACK)
    token = get_access_token(AuthConfig(CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, SCOPES, TOKEN_FILE))
    user_id, username = fetch_current_user(token)
    logger.info("Logged in as @%s (ID: %s)", username, user_id)
    tweets, users, media, ref_tweets, polls = fetch_bookmarks(user_id, token, since)
    if not tweets:
        logger.info("No bookmarks in the last %s days.", DAYS_BACK)
        return
    enriched = enrich(tweets, users, media, ref_tweets, polls)
    enriched.sort(key=lambda tweet: tweet.get("created_at", ""), reverse=True)
    save_bookmarks(OUTPUT_DIR, enriched, since, days_back=DAYS_BACK)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        logger.error("%s", exc)
        raise SystemExit(1) from exc
