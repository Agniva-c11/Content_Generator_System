from newspaper import Article
from typing import List, Dict, Any
from app.services.fetcher_base import NewsFetcher
from app.utils.helpers import clean_text
import asyncio

class Newspaper4kService(NewsFetcher):

    def __init__(self, urls: List[str] = None):
        # These are sample article URLs or homepages; newspaper can extract when possible.
        self.urls = urls or [
            "https://www.bbc.com/news",
            "https://www.cnn.com",
            "https://www.aljazeera.com"
        ]

    def _extract_article(self, url: str) -> Dict[str, Any]:
        """Blocking extraction using newspaper3k Article"""
        article = Article(url)
        article.download()
        article.parse()
        # Some sites require .nlp() to get keywords — skip unless needed
        title = article.title or url
        publish_iso = None
        try:
            publish_iso = article.publish_date.isoformat() if article.publish_date else None
        except Exception:
            publish_iso = None

        return {
            "source": "Newspaper4k",
            "title": title,
            "description": article.meta_description,
            "content": article.text,
            "url": url,
            "image_url": article.top_image,
            "video_url": None,
            "published_at": publish_iso,
            "author": ", ".join(article.authors) if article.authors else None,
            "category": None,
            "raw": {
                "meta_keywords": getattr(article, "meta_keywords", None),
                "meta_data": getattr(article, "meta_data", None),
            }
        }

    async def fetch(self) -> List[Dict[str, Any]]:
        tasks = [asyncio.to_thread(self._extract_article, url) for url in self.urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles = []
        for r in results:
            if isinstance(r, Exception):
                # Log or skip errors
                continue
            r["description"] = clean_text(r.get("description"))
            r["content"] = clean_text(r.get("content"))
            articles.append(r)
        return articles

