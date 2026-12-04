import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from x_runtime import media_lines, merge_includes, metrics_line, tweet_text, x_get


logger = logging.getLogger(__name__)

FIELDS = {"max_results": "100",
          "tweet.fields": "id,text,author_id,created_at,conversation_id,in_reply_to_user_id,referenced_tweets,attachments,geo,lang,"
          "public_metrics,possibly_sensitive,reply_settings,source,entities,context_annotations,note_tweet",
          "expansions": "author_id,referenced_tweets.id,referenced_tweets.id.author_id,attachments.media_keys,attachments.poll_ids,"
          "in_reply_to_user_id,entities.mentions.username",
          "user.fields": "id,name,username,created_at,description,profile_image_url,public_metrics,verified,verified_type,url,location",
          "media.fields": "media_key,type,url,preview_image_url,alt_text,duration_ms,height,width,public_metrics,variants",
          "poll.fields": "id,options,duration_minutes,end_datetime,voting_status"}
MAX_RATE_LIMIT_RETRIES = 5


def fetch_current_user(token: str) -> tuple[str, str]:
    data = x_get(token, "https://api.twitter.com/2/users/me", label="User lookup",
                 **dict.fromkeys(("exhausted", "auth", "failed"), "Failed to get user info ({status}): {summary}"))
    return data["data"]["id"], data["data"]["username"]


def fetch_bookmarks(user_id: str, token: str, since: datetime) -> tuple[list[dict], dict[str, dict]]:
    url = f"https://api.x.com/2/users/{user_id}/bookmarks"
    params = dict(FIELDS)
    all_tweets = []
    includes = {}
    page = 0
    logger.info("Fetching bookmarks since %s...", since.strftime("%Y-%m-%d"))
    while True:
        data = x_get(token, url, params, label="Bookmark fetch", max_retries=MAX_RATE_LIMIT_RETRIES,
                     auth="{label} failed ({status}): {summary}", exhausted="Rate limit persisted after {bound} retries.",
                     waiting="Rate limited while fetching bookmarks; waiting {delay} seconds before retry {attempt}/{bound}.")
        if "data" not in data:
            break
        page += 1
        merge_includes(includes, data)
        in_range = [tweet for tweet in data["data"] if datetime.fromisoformat(tweet["created_at"].replace("Z", "+00:00")) >= since]
        all_tweets += in_range
        logger.info("  Page %s: %s tweets (%s in range)", page, len(data["data"]), len(all_tweets))
        next_token = data.get("meta", {}).get("next_token")
        if len(in_range) < len(data["data"]) or not next_token:
            break
        params = {**params, "pagination_token": next_token}
    return all_tweets, includes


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
        lines += [f"[{index}] @{author.get('username', '?')} ({author.get('name', '?')})",
            f"    Date: {tweet.get('created_at', '')[:19].replace('T', ' ')}",
            f"    URL:  {tweet.get('tweet_url', '')}",
            f"    {metrics_line(tweet)}", f"    Text: {tweet_text(tweet)}", *(f"    {line}" for line in media_lines(tweet)),
            "", "-" * 80, ""]
    summary_path = output_dir / f"bookmarks_summary_{timestamp}.txt"
    with summary_path.open("w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    logger.info("Saved summary -> %s", summary_path)
