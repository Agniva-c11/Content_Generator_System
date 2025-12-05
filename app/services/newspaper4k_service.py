from newspaper import Article
from typing import List, Dict, Any
from app.services.fetcher_base import NewsFetcher
from app.utils.helpers import clean_text
from app.utils.time_filter import is_recent    # <-- 24hr filter
import asyncio


class Newspaper4kService(NewsFetcher):
    """
    Extracts articles using newspaper4k, filters last 24hrs, returns max 10 items.
    """

    def __init__(self, urls: List[str] = None):
        # Default URLs (you can override via constructor)
        self.urls = urls or [
            "https://www.bbc.com/news",
            "https://www.cnn.com",
            "https://www.aljazeera.com"
        ]

    # ---------------- BLOCKING SINGLE EXTRACTION (runs inside thread) ----------------
    def _extract_article(self, url: str) -> Dict[str, Any]:
        article = Article(url)
        article.download()
        article.parse()

        # Extract publish date safely
        publish_date = None
        try:
            publish_date = article.publish_date
        except Exception:
            publish_date = None

        # ⛔ Skip if not recent (outside 24hrs)
        if not is_recent(publish_date):
            return None  # Mark to skip

        # Build normalized article object
        title = article.title or url
        return {
            "source": "Newspaper4k",
            "title": title,
            "description": clean_text(article.meta_description),
            "content": clean_text(article.text),
            "url": url,
            "image_url": article.top_image,
            "video_url": None,
            "published_at": publish_date,
            "author": ", ".join(article.authors) if article.authors else None,
            "category": None,
            "raw": {
                "meta_keywords": getattr(article, "meta_keywords", None),
                "meta_data": getattr(article, "meta_data", None),
            }
        }

    # ---------------- ASYNC WRAPPER FOR MULTIPLE URL FETCHES ----------------
    async def fetch(self) -> List[Dict[str, Any]]:
        # Run each article extraction in a thread
        tasks = [asyncio.to_thread(self._extract_article, url) for url in self.urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles = []
        for result in results:
            # Skip failures or non-recent articles
            if not result or isinstance(result, Exception):
                continue
            articles.append(result)

            # ⛔ Limit 10 articles
            if len(articles) >= 10:
                break

        return articles


