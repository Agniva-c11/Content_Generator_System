import requests
from app.services.fetcher_base import NewsFetcher

class GDELTService(NewsFetcher):

    async def fetch(self):
        url = "https://api.gdeltproject.org/api/v2/doc/doc?query=india&mode=artlist&format=json"

        response = requests.get(url)
        data = response.json()

        articles = []

        for item in data.get("articles", []):
            articles.append({
                "source": "GDELT",
                "title": item.get("title"),
                "description": item.get("sextxt"),
                "content": item.get("sextxt"),
                "url": item.get("url"),
                "image_url": item.get("socialimage"),
                "video_url": None,
                "published_at": item.get("seclevel"),
                "author": None,
                "category": item.get("domain"),
                "raw": item,
            })

        return articles
