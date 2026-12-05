#!/usr/bin/env python3
"""构建期聚合：博客 RSS + memos 公开 API（本地 SQLite 兜底）→ src/data/feed.json

只依赖标准库。任何一路失败都不会中断：保留上一次的结果，只在 stderr 提示。

用法：
    python scripts/fetch_feeds.py
环境变量：
    BLOG_RSS    默认 https://noob.daze.su/rss.xml
    MEMOS_API   默认 https://memos.daze.su/memos.api.MemoService/ListMemos
                （memos 已迁到香港服务器，这里走公开只读 API，匿名即可）
    MEMOS_DB    本地兜底：默认 ../memos/data/memos_prod.db（相对本脚本）
    FEED_LIMIT  每个来源最多取多少条（默认 200）
"""

from __future__ import annotations

import html
import json
import os
import re
import sqlite3
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "data" / "feed.json"
BLOG_RSS = os.environ.get("BLOG_RSS", "https://noob.daze.su/rss.xml")
MEMOS_API = os.environ.get(
    "MEMOS_API", "https://memos.daze.su/memos.api.MemoService/ListMemos"
)
MEMOS_DB = Path(
    os.environ.get("MEMOS_DB", ROOT.parent / "memos" / "data" / "memos_prod.db")
)
LIMIT = int(os.environ.get("FEED_LIMIT", "200"))


def log(msg: str) -> None:
    print(msg.encode("utf-8", "replace").decode("utf-8", "replace"), file=sys.stderr)


def strip_html(text: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def strip_markdown(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_>#]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def parse_date(raw: str) -> str:
    if not raw:
        return ""
    raw = raw.strip()
    for fmt in (
        "%a, %d %b %Y %H:%M:%S %z",
        "%a, %d %b %Y %H:%M:%S GMT",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ):
        try:
            return iso(datetime.strptime(raw, fmt))
        except ValueError:
            continue
    try:
        return iso(datetime.fromisoformat(raw.replace("Z", "+00:00")))
    except ValueError:
        return ""


def fetch_blog() -> list[dict]:
    req = urllib.request.Request(
        BLOG_RSS,
        headers={"User-Agent": "daze-site-fetcher/1.0", "Accept": "application/rss+xml, application/xml"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = resp.read()
    root = ET.fromstring(body)
    items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
    posts: list[dict] = []
    for it in items:
        def text(tag: str, atom: str = "") -> str:
            node = it.find(tag)
            if node is None and atom:
                node = it.find("{http://www.w3.org/2005/Atom}" + atom)
            return (node.text or "").strip() if node is not None else ""

        link = text("link") or text("", "link")
        if not link:
            link_node = it.find("{http://www.w3.org/2005/Atom}link")
            if link_node is not None:
                link = link_node.get("href", "")
        if not link:
            # RSS <link> 有时是子节点形式
            node = it.find("link")
            if node is not None:
                link = (node.text or "").strip()
        title = text("title", "title")
        summary = strip_html(text("description", "summary") or text("content:encoded", "content"))
        cats = [c.text.strip() for c in it.findall("category") if (c.text or "").strip()]
        posts.append(
            {
                "title": title,
                "url": link,
                "date": parse_date(text("pubDate", "updated") or text("", "published")),
                "summary": summary[:180],
                "tags": cats[:4],
            }
        )
    posts = [p for p in posts if p["title"] and p["url"]]
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts[:LIMIT]


def fetch_memos_remote() -> list[dict]:
    """memos 公开只读 API（匿名访客能看到的就是这些）。"""
    body = json.dumps({}).encode()
    req = urllib.request.Request(
        MEMOS_API,
        data=body,
        headers={
            "User-Agent": "daze-site-fetcher/1.0",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    memos: list[dict] = []
    for m in data.get("memos") or []:
        if m.get("state", "NORMAL") != "NORMAL" or m.get("visibility") != "PUBLIC":
            continue
        text = strip_markdown(m.get("content") or "")
        if not text:
            continue
        memos.append(
            {
                "date": parse_date(m.get("createTime") or ""),
                "text": text[:220],
                "tags": [t for t in (m.get("tags") or []) if isinstance(t, str)][:4],
            }
        )
    return memos[:LIMIT]


def fetch_memos() -> list[dict]:
    uri = "file:" + str(MEMOS_DB).replace("\\", "/") + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=5)
    try:
        rows = conn.execute(
            """
            select created_ts, content, payload
            from memo
            where row_status = 'NORMAL' and visibility = 'PUBLIC'
            order by created_ts desc
            limit ?
            """,
            (LIMIT,),
        ).fetchall()
    finally:
        conn.close()

    memos: list[dict] = []
    for created_ts, content, payload in rows:
        try:
            meta = json.loads(payload or "{}")
        except json.JSONDecodeError:
            meta = {}
        tags = [t for t in meta.get("tags") or [] if isinstance(t, str)]
        text = strip_markdown(content or "")
        if not text:
            continue
        memos.append(
            {
                "date": iso(datetime.fromtimestamp(int(created_ts), timezone.utc)),
                "text": text[:220],
                "tags": tags[:4],
            }
        )
    return memos


def main() -> int:
    old = {}
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            old = {}

    posts = old.get("posts") or []
    memos = old.get("memos") or []
    errors: list[str] = []

    try:
        posts = fetch_blog()
        log(f"blog: {len(posts)} posts")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"blog: {exc}")
        log(f"blog failed, keep old: {exc}")

    try:
        memos = fetch_memos_remote()
        log(f"memos(api): {len(memos)} memos")
    except Exception as exc:  # noqa: BLE001
        log(f"memos api failed ({exc}), trying local db")
        try:
            memos = fetch_memos()
            log(f"memos(db): {len(memos)} memos")
        except Exception as exc2:  # noqa: BLE001
            errors.append(f"memos: {exc2}")
            log(f"memos failed, keep old: {exc2}")

    data = {
        "generated_at": iso(datetime.now(timezone.utc)),
        "sources": {
            "blog": BLOG_RSS,
            "memos": MEMOS_API,
        },
        "errors": errors,
        "posts": posts,
        "memos": memos,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(posts)} posts, {len(memos)} memos, {len(errors)} errors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
