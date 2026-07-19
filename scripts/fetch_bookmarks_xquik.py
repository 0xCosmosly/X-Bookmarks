#!/usr/bin/env python3
"""
Fetch X/Twitter bookmarks through Xquik.

Use this backend when Xquik is already configured and you want bookmark reads
without browser cookies or an X Developer app.

Usage:
    python3 fetch_bookmarks_xquik.py [--count 20] [--all] [--folder-id ID]

Output: JSON array of bookmarks matching the bird CLI and X API helpers as
closely as the upstream response shape allows.

Environment:
    XQUIK_API_KEY - required
    XQUIK_BASE_URL - optional, defaults to https://xquik.com
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "https://xquik.com"
BOOKMARKS_PATH = "/api/v1/x/bookmarks"


def build_headers(api_key: str) -> dict[str, str]:
    if api_key.startswith("xq_"):
        return {"x-api-key": api_key}
    return {"Authorization": f"Bearer {api_key}"}


def request_bookmarks_page(
    api_key: str,
    *,
    base_url: str,
    cursor: str | None = None,
    folder_id: str | None = None,
) -> Any:
    params: dict[str, str] = {}
    if cursor:
        params["cursor"] = cursor
    if folder_id:
        params["folderId"] = folder_id

    query = urllib.parse.urlencode(params)
    url = f"{base_url.rstrip('/')}{BOOKMARKS_PATH}"
    if query:
        url = f"{url}?{query}"

    req = urllib.request.Request(url)
    for key, value in build_headers(api_key).items():
        req.add_header(key, value)

    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def first_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if not isinstance(value, dict):
        return []

    candidates: list[Any] = [
        value.get("data"),
        value.get("bookmarks"),
        value.get("tweets"),
        value.get("items"),
        value.get("results"),
    ]
    data = value.get("data")
    if isinstance(data, dict):
        candidates.extend(
            [
                data.get("bookmarks"),
                data.get("tweets"),
                data.get("items"),
                data.get("results"),
            ]
        )

    for candidate in candidates:
        if isinstance(candidate, list):
            return candidate
    return []


def next_cursor(value: Any) -> str | None:
    if not isinstance(value, dict):
        return None

    containers: list[Any] = [value, value.get("meta"), value.get("pagination")]
    data = value.get("data")
    if isinstance(data, dict):
        containers.extend([data, data.get("meta"), data.get("pagination")])

    keys = ("next_cursor", "nextCursor", "cursor", "nextToken", "pagination_token")
    for container in containers:
        if not isinstance(container, dict):
            continue
        for key in keys:
            cursor = container.get(key)
            if isinstance(cursor, str) and cursor:
                return cursor
    return None


def metric(source: dict[str, Any], metrics: dict[str, Any], *keys: str) -> int:
    for key in keys:
        value = source.get(key, metrics.get(key))
        if isinstance(value, int):
            return value
    return 0


def normalize_media(source: dict[str, Any]) -> list[dict[str, str]]:
    media = source.get("media")
    if not isinstance(media, list):
        attachments = source.get("attachments")
        if isinstance(attachments, dict):
            media = attachments.get("media")
        elif isinstance(attachments, list):
            media = attachments
    if not isinstance(media, list):
        return []

    normalized: list[dict[str, str]] = []
    for item in media:
        if not isinstance(item, dict):
            continue
        media_url = (
            item.get("mediaUrl")
            or item.get("media_url_https")
            or item.get("url")
            or item.get("previewImageUrl")
            or item.get("preview_image_url")
            or ""
        )
        normalized.append(
            {
                "type": str(item.get("type") or item.get("mediaType") or "photo"),
                "url": str(media_url),
            }
        )
    return normalized


def normalize_bookmark(item: Any) -> Any:
    if not isinstance(item, dict):
        return item

    source = item
    for key in ("tweet", "post", "data"):
        nested = item.get(key)
        if isinstance(nested, dict) and (nested.get("id") or nested.get("text")):
            source = nested
            break

    bookmark_id = source.get("id") or source.get("tweetId") or item.get("id")
    text = source.get("text") or source.get("fullText") or source.get("content")
    if not bookmark_id and not text:
        return item

    author = source.get("author") or source.get("user") or item.get("author") or {}
    if not isinstance(author, dict):
        author = {}
    metrics = source.get("public_metrics") or source.get("metrics") or {}
    if not isinstance(metrics, dict):
        metrics = {}

    result: dict[str, Any] = {
        "id": str(bookmark_id or ""),
        "text": str(text or ""),
        "createdAt": source.get("createdAt") or source.get("created_at") or "",
        "replyCount": metric(source, metrics, "replyCount", "reply_count"),
        "retweetCount": metric(source, metrics, "retweetCount", "retweet_count"),
        "likeCount": metric(source, metrics, "likeCount", "like_count"),
        "bookmarkCount": metric(source, metrics, "bookmarkCount", "bookmark_count"),
        "viewCount": metric(source, metrics, "viewCount", "view_count", "impression_count"),
        "author": {
            "username": author.get("username") or author.get("screen_name") or "",
            "name": author.get("name") or author.get("displayName") or "",
        },
        "media": normalize_media(source),
    }

    quoted = source.get("quotedTweet") or source.get("quoted_tweet")
    if quoted:
        result["quotedTweet"] = quoted
    return result


def items_before_marker(page: list[Any], since_id: str | None) -> tuple[list[Any], bool]:
    if not since_id:
        return page, False

    items: list[Any] = []
    for item in page:
        if isinstance(item, dict) and str(item.get("id", "")) == since_id:
            return items, True
        items.append(item)
    return items, False


def fetch_bookmarks(
    *,
    api_key: str,
    base_url: str,
    count: int,
    all_pages: bool,
    since_id: str | None,
    folder_id: str | None,
) -> list[Any]:
    bookmarks: list[Any] = []
    cursor: str | None = None
    seen_cursors: set[str] = set()

    while True:
        payload = request_bookmarks_page(
            api_key,
            base_url=base_url,
            cursor=cursor,
            folder_id=folder_id,
        )
        page = [normalize_bookmark(item) for item in first_list(payload)]
        new_items, marker_found = items_before_marker(page, since_id)
        bookmarks.extend(new_items)

        if not all_pages and len(bookmarks) >= count:
            return bookmarks[:count]
        if marker_found:
            break

        cursor = next_cursor(payload)
        if not cursor or cursor in seen_cursors:
            break
        seen_cursors.add(cursor)

    return bookmarks if all_pages else bookmarks[:count]


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch X bookmarks via Xquik")
    parser.add_argument("-n", "--count", type=int, default=20, help="Number of bookmarks")
    parser.add_argument("--all", action="store_true", help="Fetch all available pages")
    parser.add_argument("--since-id", help="Only return bookmarks after this tweet ID")
    parser.add_argument("--folder-id", help="Optional X bookmark folder ID")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args()

    api_key = os.environ.get("XQUIK_API_KEY", "")
    if not api_key:
        print("XQUIK_API_KEY is required for the Xquik backend.", file=sys.stderr)
        sys.exit(1)

    try:
        bookmarks = fetch_bookmarks(
            api_key=api_key,
            base_url=os.environ.get("XQUIK_BASE_URL", DEFAULT_BASE_URL),
            count=args.count,
            all_pages=args.all,
            since_id=args.since_id,
            folder_id=args.folder_id,
        )
    except urllib.error.HTTPError as exc:
        print(f"Xquik request failed with HTTP {exc.code}.", file=sys.stderr)
        sys.exit(1)

    indent = 2 if args.pretty else None
    print(json.dumps(bookmarks, indent=indent, ensure_ascii=False))


if __name__ == "__main__":
    main()
