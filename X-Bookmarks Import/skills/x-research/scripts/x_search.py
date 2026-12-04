"""X Research Tool: search recent tweets on a topic with full data (app-only bearer token, 7-day window).

Usage: python3 x_search.py "topic" [--days=7] [--limit=100] [--no-retweets] [--lang=en] [--emit=full|compact|json]
Reads X_BEARER_TOKEN through x_runtime.load_env (nearest .env upward from this directory).
"""

import logging
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


X_BOOKMARKS_ROOT = Path(__file__).resolve().parents[3]
if str(X_BOOKMARKS_ROOT) not in sys.path:
    sys.path.insert(0, str(X_BOOKMARKS_ROOT))

from x_runtime import (
    UsageError, configure_logging, enrich_tweet, load_env, media_lines, metrics_line, parse_int_arg, search_recent, tweet_text,
    write_json_stdout, write_stdout_line,
)


configure_logging()
logger = logging.getLogger(__name__)

load_env(Path(__file__).resolve().parent)
BEARER = os.environ.get("X_BEARER_TOKEN", "")
MAX_RATE_LIMIT_RETRIES = 2
FIELDS = {"tweet.fields": "id,text,author_id,created_at,conversation_id,public_metrics,entities,referenced_tweets,attachments,lang,"
          "note_tweet,context_annotations", "expansions": "author_id,referenced_tweets.id,attachments.media_keys",
          "user.fields": "id,name,username,description,public_metrics,verified,verified_type,profile_image_url,location",
          "media.fields": "media_key,type,url,preview_image_url,alt_text,height,width,variants"}


def parse_args():
    opts = {"topic": "", "days": 7, "limit": 100, "no_retweets": False, "lang": "", "emit": next(iter(EMITTERS))}
    positional = []
    for arg in sys.argv[1:]:
        flag, separator, value = arg.partition("=")
        if flag == "--days" and separator:
            opts["days"] = parse_int_arg(value, flag_name="--days", minimum=1, maximum=7)
        elif flag == "--limit" and separator:
            opts["limit"] = parse_int_arg(value, flag_name="--limit", minimum=1, maximum=1000)
        elif arg == "--no-retweets":
            opts["no_retweets"] = True
        elif flag == "--lang" and separator:
            opts["lang"] = value
        elif flag == "--emit" and separator:
            if value not in EMITTERS:
                raise UsageError(f"--emit must be one of: {', '.join(EMITTERS)}.")
            opts["emit"] = value
        else:
            positional.append(arg)
    opts["topic"] = " ".join(positional)
    return opts


def search(topic, days, limit, no_retweets, lang):
    query = topic + (" -is:retweet" if no_retweets else "") + (f" lang:{lang}" if lang else "")
    return search_recent(BEARER, query, days=days, limit=limit, max_retries=MAX_RATE_LIMIT_RETRIES, fields=FIELDS)


def score_tweet(tweet):
    metrics = tweet.get("public_metrics", {})
    engagement = (metrics.get("like_count", 0) + metrics.get("retweet_count", 0) * 2 + metrics.get("reply_count", 0) * 1.5
                  + metrics.get("quote_count", 0) * 3 + metrics.get("bookmark_count", 0) * 2)
    velocity = engagement / max(metrics.get("impression_count", 1), 1) * 1000
    recency = 1.0
    if tweet.get("created_at"):
        try:
            created = datetime.fromisoformat(tweet["created_at"].replace("Z", "+00:00"))
            recency = max(0.5, 1.5 - (datetime.now(timezone.utc) - created).total_seconds() / 3600 / 168)
        except ValueError:
            logger.warning("Could not parse created_at for tweet %s; using neutral recency.", tweet.get("id", "?"))
    return round((engagement * 0.6 + velocity * 100 * 0.4) * recency, 2)


def enrich(tweets, includes):
    enriched = [enrich_tweet(tweet, includes) for tweet in tweets]
    for tweet in enriched:
        tweet["_score"] = score_tweet(tweet)
    return sorted(enriched, key=lambda item: item["_score"], reverse=True)


def _metric(tweet, name, default=0):
    return tweet.get("public_metrics", {}).get(name, default)


def emit_full(tweets, topic, days):
    out = write_stdout_line
    out(f"# X Research: {topic}")
    out(f"**Last {days} days** | {len(tweets)} results | {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    out()
    themes = Counter(annotation.get("entity", {}).get("name", "") for tweet in tweets
                     for annotation in tweet.get("context_annotations", []))
    themes.pop("", None)
    if themes:
        out("## Trending Themes")
        for name, count in sorted(themes.items(), key=lambda item: -item[1])[:10]:
            out(f"- {name} ({count})")
        out()
    links: dict[str, dict] = {}
    for tweet in tweets:
        for url_info in tweet.get("entities", {}).get("urls", []):
            expanded = url_info.get("expanded_url", "")
            if expanded and "twitter.com" not in expanded and "x.com" not in expanded:
                links[expanded] = {"title": url_info.get("title", expanded[:60]),
                                   "count": links.get(expanded, {}).get("count", 0) + 1}
    if links:
        out("## Most Shared Links")
        for url, info in sorted(links.items(), key=lambda item: -item[1]["count"])[:10]:
            out(f"- [{info['title']}]({url}) (shared {info['count']}x)")
        out()
    out(f"## Top {min(len(tweets), 25)} Posts")
    out()
    for index, tweet in enumerate(tweets[:25], 1):
        author = tweet.get("author", {})
        out(f"### [{index}] @{author.get('username', '?')} ({author.get('name', '?')})")
        if author.get("description"):
            out(f"*{author['description'][:120]}*")
        out(f"Score: {tweet['_score']} | {tweet.get('created_at', '')[:16].replace('T', ' ')}")
        out(metrics_line(tweet))
        out()
        out(f"> {tweet_text(tweet)}")
        out()
        for line in media_lines(tweet):
            out(line)
        if tweet.get("tweet_url", ""):
            out(f"[Link]({tweet['tweet_url']})")
        out()
    totals = [sum(_metric(tweet, name) for tweet in tweets) for name in ("like_count", "retweet_count", "impression_count")]
    out(f"---\n**Totals:** {len(tweets)} posts | {totals[0]:,} likes | {totals[1]:,} RTs | {totals[2]:,} views")


def emit_compact(tweets, topic, days):
    write_stdout_line(f"# X: {topic} (last {days}d, {len(tweets)} results)")
    write_stdout_line()
    for index, tweet in enumerate(tweets[:15], 1):
        write_stdout_line(f"{index}. @{tweet.get('author', {}).get('username', '?')} [{tweet['_score']}] "
                          f"L:{_metric(tweet, 'like_count')} RT:{_metric(tweet, 'retweet_count')} "
                          f"V:{_metric(tweet, 'impression_count', 'N/A')}")
        write_stdout_line(f"   {tweet_text(tweet)[:200]}")
        if tweet.get("tweet_url"):
            write_stdout_line(f"   {tweet['tweet_url']}")
        write_stdout_line()


def emit_json(tweets, topic, days):
    write_json_stdout({"topic": topic, "days": days, "fetched_at": datetime.now(timezone.utc).isoformat(),
                       "total": len(tweets), "tweets": tweets})


EMITTERS = {"full": emit_full, "compact": emit_compact, "json": emit_json}


def _usage():
    return ('Usage: python3 x_search.py "topic" [--days=7] [--limit=100] '
            f'[--no-retweets] [--lang=en] [--emit={"|".join(EMITTERS)}]')


def main():
    if not sys.argv[1:] or sys.argv[1] in {"--help", "-h"}:
        return write_stdout_line(_usage())
    opts = parse_args()
    if not BEARER:
        logger.error("X_BEARER_TOKEN not found in .env.")
        raise SystemExit(1)
    if not opts["topic"]:
        raise UsageError(_usage())
    logger.info("Searching X for: %s (last %s days, limit %s)...", opts["topic"], opts["days"], opts["limit"])
    tweets, includes = search(opts["topic"], opts["days"], opts["limit"], opts["no_retweets"], opts["lang"])
    if not tweets:
        logger.info("No results found.")
        return
    EMITTERS[opts["emit"]](enrich(tweets, includes), opts["topic"], opts["days"])


if __name__ == "__main__":
    try:
        main()
    except (UsageError, RuntimeError) as exc:
        logger.error("%s", exc)
        raise SystemExit(1) from exc
