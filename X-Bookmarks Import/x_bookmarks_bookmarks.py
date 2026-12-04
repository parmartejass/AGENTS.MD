from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

from x_runtime import bearer_get, parse_retry_delay_seconds, summarize_payload


logger = logging.getLogger(__name__)

TWEET_FIELDS = "id,text,author_id,created_at,conversation_id,in_reply_to_user_id,referenced_tweets,attachments,geo,lang,public_metrics,possibly_sensitive,reply_settings,source,entities,context_annotations,note_tweet"
EXPANSIONS = "author_id,referenced_tweets.id,referenced_tweets.id.author_id,attachments.media_keys,attachments.poll_ids,in_reply_to_user_id,entities.mentions.username"
USER_FIELDS = "id,name,username,created_at,description,profile_image_url,public_metrics,verified,verified_type,url,location"
MEDIA_FIELDS = "media_key,type,url,preview_image_url,alt_text,duration_ms,height,width,public_metrics,variants"
POLL_FIELDS = "id,options,duration_minutes,end_datetime,voting_status"
MAX_RATE_LIMIT_RETRIES = 5
INCLUDE_KEYS = (("users", "id"), ("media", "media_key"), ("tweets", "id"), ("polls", "id"))


def fetch_current_user(token: str) -> tuple[str, str]:
    response = bearer_get(token, "https://api.twitter.com/2/users/me")
    if response.status != 200:
        raise RuntimeError(f"Failed to get user info ({response.status}): {summarize_payload(response.data)}")
    return response.data["data"]["id"], response.data["data"]["username"]


def fetch_bookmarks(user_id: str, token: str, since: datetime):
    """Page bookmarks newest first until one predates `since`; 429s retry visibly up to the bound."""

    url = f"https://api.x.com/2/users/{user_id}/bookmarks"
    params = {"max_results": "100", "tweet.fields": TWEET_FIELDS, "expansions": EXPANSIONS,
              "user.fields": USER_FIELDS, "media.fields": MEDIA_FIELDS, "poll.fields": POLL_FIELDS}
    all_tweets: list[dict] = []
    includes: dict[str, dict] = {name: {} for name, _key in INCLUDE_KEYS}
    page = retries = 0
    logger.info("Fetching bookmarks since %s...", since.strftime("%Y-%m-%d"))
    while True:
        response = bearer_get(token, url, params)
        if response.status == 429:
            retries += 1
            if retries > MAX_RATE_LIMIT_RETRIES:
                raise RuntimeError(f"Rate limit persisted after {MAX_RATE_LIMIT_RETRIES} retries.")
            delay = parse_retry_delay_seconds(response.headers, default_seconds=60)
            logger.warning("Rate limited while fetching bookmarks; waiting %s seconds before retry %s/%s.",
                           delay, retries, MAX_RATE_LIMIT_RETRIES)
            time.sleep(delay)
            continue
        retries = 0
        if response.status != 200:
            raise RuntimeError(f"Bookmark fetch failed ({response.status}): {summarize_payload(response.data)}")
        if "data" not in response.data:
            break
        page += 1
        for name, key in INCLUDE_KEYS:
            includes[name].update((item[key], item) for item in response.data.get("includes", {}).get(name, []))
        in_range = [tweet for tweet in response.data["data"]
                    if datetime.fromisoformat(tweet["created_at"].replace("Z", "+00:00")) >= since]
        all_tweets += in_range
        logger.info("  Page %s: %s tweets (%s in range)", page, len(response.data["data"]), len(all_tweets))
        next_token = response.data.get("meta", {}).get("next_token")
        if len(in_range) < len(response.data["data"]) or not next_token:
            break
        params = {**params, "pagination_token": next_token}
    return all_tweets, includes["users"], includes["media"], includes["tweets"], includes["polls"]


def enrich(tweets, users, media, ref_tweets, polls):
    enriched = []
    for tweet in tweets:
        item = dict(tweet)
        author_id = item.get("author_id")
        if author_id and author_id in users:
            item["author"] = users[author_id]
        attachments = item.get("attachments", {})
        if "media_keys" in attachments:
            item["media"] = [media[key] for key in attachments["media_keys"] if key in media]
        if "poll_ids" in attachments:
            item["polls"] = [polls[poll_id] for poll_id in attachments["poll_ids"] if poll_id in polls]
        for ref in item.get("referenced_tweets", []):
            if ref.get("id") in ref_tweets:
                ref_data = dict(ref_tweets[ref["id"]])
                if ref_data.get("author_id") in users:
                    ref_data["author"] = users[ref_data["author_id"]]
                ref["tweet_data"] = ref_data
        username = users.get(author_id, {}).get("username", "")
        if username:
            item["tweet_url"] = f"https://x.com/{username}/status/{item['id']}"
        enriched.append(item)
    return enriched


def save_bookmarks(output_dir: Path, enriched, since: datetime, *, days_back: int) -> None:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"bookmarks_{timestamp}.json"
    payload = {"fetched_at": datetime.now(timezone.utc).isoformat(), "since": since.isoformat(),
               "total_bookmarks": len(enriched), "bookmarks": enriched}
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False, default=str)
    logger.info("Saved %s bookmarks -> %s", len(enriched), json_path)

    lines = [f"X Bookmarks - Last {days_back} Days", f"Fetched: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
             f"Total: {len(enriched)} bookmarks", "=" * 80, ""]
    for index, tweet in enumerate(enriched, 1):
        author = tweet.get("author", {})
        metrics = tweet.get("public_metrics", {})
        lines += [
            f"[{index}] @{author.get('username', '?')} ({author.get('name', '?')})",
            f"    Date: {tweet.get('created_at', '')[:19].replace('T', ' ')}",
            f"    URL:  {tweet.get('tweet_url', '')}",
            f"    Likes: {metrics.get('like_count', 0)} | RTs: {metrics.get('retweet_count', 0)} | "
            f"Replies: {metrics.get('reply_count', 0)} | Views: {metrics.get('impression_count', 'N/A')}",
            f"    Text: {tweet.get('note_tweet', {}).get('text') or tweet.get('text', '')}",
            *(f"    Media [{item.get('type', '?')}]: {item.get('url') or item.get('preview_image_url', '')}"
              for item in tweet.get("media", [])),
            "", "-" * 80, "",
        ]
    summary_path = output_dir / f"bookmarks_summary_{timestamp}.txt"
    with summary_path.open("w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    logger.info("Saved summary -> %s", summary_path)
