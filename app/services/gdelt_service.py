import requests
from typing import List, Dict, Any
from app.services.fetcher_base import NewsFetcher
from app.utils.helpers import clean_text
import asyncio

class GDELTService(NewsFetcher):

    async def fetch(self) -> List[Dict[str, Any]]:
        """
        Uses requests (blocking) so run network call in a thread.
        Returns a list of normalized article dicts.
        """
        def _fetch_sync():
            url = "https://api.gdeltproject.org/api/v2/doc/doc?query=india&mode=artlist&format=json"
            resp = requests.get(url, timeout=20)
            resp.raise_for_status()
            return resp.json()

        data = await asyncio.to_thread(_fetch_sync)

        articles = []
        for item in data.get("articles", []):
            title = item.get("title") or item.get("title_normalized")
            description = item.get("sextxt") or item.get("summary") or ""
            articles.append({
                "source": "GDELT",
                "title": title,
                "description": clean_text(description),
                "content": clean_text(item.get("sextxt") or item.get("sextxt") or ""),
                "url": item.get("url"),
                "image_url": item.get("socialimage"),
                "video_url": None,
                "published_at": item.get("seendate") or item.get("seclevel"),
                "author": None,
                "category": item.get("domain"),
                "raw": item,
            })

        return articles

