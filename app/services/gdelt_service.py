import requests
from typing import List, Dict, Any
from app.services.fetcher_base import NewsFetcher
from app.utils.helpers import clean_text
from app.utils.time_filter import is_recent   # <-- 24hr filter
from datetime import datetime
import asyncio


class GDELTService(NewsFetcher):
    """
    Fetches latest news from GDELT and filters only last 24hours.
    Limits to 10 articles max.
    """

    async def fetch(self) -> List[Dict[str, Any]]:
        # ----------------- GDELT Fetch in Thread (blocking requests) -----------------
        def _fetch_sync():
            url = "https://api.gdeltproject.org/api/v2/doc/doc?query=india&mode=artlist&format=json"
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            return resp.json()

        data = await asyncio.to_thread(_fetch_sync)

        articles = []
        for item in data.get("articles", []):
            if len(articles) >= 10:
                break

            # Parse publish time (GDELT uses "seendate" like "20250101103000")
            publish_raw = item.get("seendate") or item.get("seclevel")  # fallback
            publish_date = None

            if publish_raw:
                try:
                    # Format example: "20250201142300" → "%Y%m%d%H%M%S"
                    publish_date = datetime.strptime(publish_raw, "%Y%m%d%H%M%S")
                except Exception:
                    publish_date = None

            # Filter 24hrs only
            if not is_recent(publish_date):
                continue

            title = item.get("title") or item.get("title_normalized")
            description = item.get("sextxt") or item.get("summary") or ""
            content = item.get("sextxt") or ""

            articles.append({
                "source": "GDELT",
                "title": title,
                "description": clean_text(description),
                "content": clean_text(content),
                "url": item.get("url"),
                "image_url": item.get("socialimage"),
                "video_url": None,
                "published_at": publish_date,
                "author": None,
                "category": item.get("domain"),
                "raw": item,
            })

        return articles


