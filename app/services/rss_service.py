import feedparser
from typing import List, Dict, Any
from app.services.fetcher_base import NewsFetcher
from app.utils.helpers import clean_text
import asyncio

class RSSService(NewsFetcher):

    def __init__(self, feeds: List[str] = None):
        self.feeds = feeds or [
            "https://rss.cnn.com/rss/edition.rss",
            "https://feeds.bbci.co.uk/news/rss.xml",
            "https://www.aljazeera.com/xml/rss/all.xml"
        ]

    def _parse_feed(self, feed_url: str) -> List[Dict[str, Any]]:
        feed = feedparser.parse(feed_url)
        entries = []
        for entry in feed.entries:
            # media_content and media_video are often lists; guard safely
            image_url = None
            if hasattr(entry, "media_content") and entry.media_content:
                try:
                    image_url = entry.media_content[0].get("url")
                except Exception:
                    image_url = None

            video_url = None
            if hasattr(entry, "media_video") and entry.media_video:
                try:
                    video_url = entry.media_video[0].get("url")
                except Exception:
                    video_url = None

            content = None
            if "content" in entry and entry.content:
                try:
                    content = entry.content[0].value
                except Exception:
                    content = None
            else:
                content = entry.get("summary")

            entries.append({
                "source": "RSS",
                "title": entry.get("title"),
                "description": entry.get("summary"),
                "content": clean_text(content),
                "url": entry.get("link"),
                "image_url": image_url,
                "video_url": video_url,
                "published_at": entry.get("published"),
                "author": entry.get("author"),
                "category": entry.get("category"),
                "raw": entry,
            })
        return entries

    async def fetch(self) -> List[Dict[str, Any]]:
        tasks = [asyncio.to_thread(self._parse_feed, url) for url in self.feeds]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles = []
        for r in results:
            if isinstance(r, Exception):
                continue
            articles.extend(r)
        return articles

