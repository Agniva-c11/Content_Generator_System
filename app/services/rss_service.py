import feedparser
from typing import List, Dict, Any
from datetime import datetime
from app.services.fetcher_base import NewsFetcher
from app.utils.helpers import clean_text
from app.utils.time_filter import is_recent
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
        count = 0   #Tracking the limit of 10 per feed

        for entry in feed.entries:
            if count >= 10:   # Limit 10 articles per feed
                break

            # extract published date safely
            publish_date = None
            if hasattr(entry, "publshed_parsed") and entry.published_parsed:
                try:
                    publish_date = datetime(*entry.published_parsed[:6])
                except Exception:
                    publish_date = None

            # 24 Hour Filter
            if not is_recent(publish_date):
                continue

            # Extract Image
            image_url = None
            if hasattr(entry, "media_content") and entry.media_content:
                try:
                    image_url = entry.media_content[0].get("url")
                except Exception:
                    image_url = None

            # Extract video
            video_url = None
            if hasattr(entry, "media_video") and entry.media_video:
                try:
                    video_url = entry.media_video[0].get("url")
                except Exception:
                    video_url = None 

            # Extract content (full text if available)
            content = None
            if "content" in entry and entry.content:
                try:
                    content = entry.content[0].value
                except Exception:
                    content = None
            else:
                content = entry.get("summary")

            # Append filtered entry
            entries.append({
                "source": "RSS",
                "title": entry.get("title"),
                "description": entry.get("summary"),
                "content": clean_text(content),
                "url": entry.get("link"),
                "image_url": image_url,
                "video_url": video_url,
                "published_at": publish_date,
                "author": entry.get("author"),
                "category": entry.get("category"),
                "raw": entry,
            })

            count += 1  # Increase count only for valid 24hr news

        return entries

    async def fetch(self) -> List[Dict[str, Any]]:
        tasks = [asyncio.to_thread(self._parse_feed, url) for url in self.feeds]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles = []
        for result in results:
            if isinstance(result, Exception):
                continue
            articles.extend(result)

        return articles