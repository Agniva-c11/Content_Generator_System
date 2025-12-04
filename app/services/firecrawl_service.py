import os
from typing import List, Dict, Any
from dotenv import load_dotenv
from app.utils.helpers import clean_text
import asyncio

# Firecrawl Python SDK name/usage may vary depending on installed package.
# This code assumes `firecrawl` package exposes `FirecrawlApp` with `.extract()` method.
try:
    from firecrawl import FirecrawlApp
except Exception:
    FirecrawlApp = None

load_dotenv()

class FirecrawlScraper:
    def __init__(self, api_key: str = None):
        api_key = api_key or os.getenv("FIRECRAWL_API_KEY")
        if FirecrawlApp is None:
            raise RuntimeError("firecrawl package not available. Install it or adjust this service.")
        self.app = FirecrawlApp(api_key=api_key)

    def _extract_sync(self, url: str) -> Dict[str, Any]:
        """Synchronous wrapper for firecrawl.extract"""
        result = self.app.extract(
            url=url,
            formats=["markdown", "og", "links", "screenshot"]
        )
        # Normalize result into our article schema
        return {
            "source": "firecrawl",
            "title": (result.get("og") or {}).get("title") or result.get("title") or url,
            "description": (result.get("og") or {}).get("description"),
            "content": result.get("markdown"),
            "url": url,
            "image_url": (result.get("og") or {}).get("image"),
            "video_url": None,
            "published_at": (result.get("og") or {}).get("published_time"),
            "author": (result.get("og") or {}).get("author"),
            "category": (result.get("og") or {}).get("type"),
            "raw": result,
        }

    async def fetch_urls(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Async wrapper that extracts multiple pages (runs extraction in threads)."""
        tasks = [asyncio.to_thread(self._extract_sync, url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles = []
        for r in results:
            if isinstance(r, Exception):
                # skip errors but continue
                continue
            # clean text fields
            r["description"] = clean_text(r.get("description"))
            r["content"] = clean_text(r.get("content"))
            articles.append(r)
        return articles

