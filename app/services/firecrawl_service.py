import os
import asyncio
from typing import List, Dict, Any
from dotenv import load_dotenv
from datetime import datetime

from app.utils.helpers import clean_text
from app.utils.time_filter import is_recent  # <-- 24-hour filter

# Firecrawl Python SDK import
try:
    from firecrawl import FirecrawlApp
except Exception:
    FirecrawlApp = None

load_dotenv()


class FirecrawlScraper:
    """
    Fetches article content using Firecrawl API.
    Limits 10 valid articles per source & filters only 24-hour news.
    """

    def __init__(self, api_key: str = None):
        api_key = api_key or os.getenv("FIRECRAWL_API_KEY")
        if FirecrawlApp is None:
            raise RuntimeError("Firecrawl SDK not installed. Install using: pip install firecrawl")
        self.app = FirecrawlApp(api_key=api_key)

    # --------------------------- PRIVATE EXTRACTOR ---------------------------
    def _extract_sync(self, url: str) -> Dict[str, Any]:
        """Synchronous extraction using Firecrawl."""
        try:
            result = self.app.extract(
                url=url,
                formats=["markdown", "og", "links", "screenshot"]
            )
        except Exception:
            return None

        # Parse publish time safely
        published = None
        og = result.get("og") or {}
        if og.get("published_time"):
            try:
                published = datetime.fromisoformat(og.get("published_time").replace("Z", ""))
            except Exception:
                published = None

        # 🚨 Allow missing dates (assume recent)
        if published is None:
            published = datetime.utcnow()

        # Skip if not recent 24hr news
        if not is_recent(published):
            return None

        return {
            "source": "firecrawl",
            "title": og.get("title") or result.get("title") or url,
            "description": clean_text(og.get("description")),
            "content": clean_text(result.get("markdown")),
            "url": url,
            "image_url": og.get("image"),
            "video_url": None,
            "published_at": published,
            "author": og.get("author"),
            "category": og.get("type"),
            "raw": result,
        }

    # --------------------------- PUBLIC MULTI FETCH ---------------------------
    async def fetch_urls(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Fetches up to 10 valid, filtered articles"""
        tasks = [asyncio.to_thread(self._extract_sync, url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles = []
        for res in results:
            if isinstance(res, Exception) or res is None:
                continue
            articles.append(res)
            if len(articles) >= 10:  # Limit 10 per source
                break

        return articles
