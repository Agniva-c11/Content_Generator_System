# import aiohttp
# from config import settings
# from services.fetcher_base import NewsFetcher

# class NewsAPIService(NewsFetcher):
    
#     async def fetch(self):
#         url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={settings.NEWSAPI_KEY}"
        
#         async with aiohttp.ClientSession() as session:
#             async with session.get(url) as resp:
#                 data = await resp.json()

#         articles = []

#         for item in data.get("articles", []):
#             articles.append({
#                 "source": "NewsAPI",
#                 "title": item.get("title"),
#                 "description": item.get("description"),
#                 "content": item.get("content"),
#                 "url": item.get("url"),
#                 "image_url": item.get("urlToImage"),
#                 "video_url": None,
#                 "published_at": item.get("publishedAt"),
#                 "author": item.get("author"),
#                 "category": None,
#                 "raw": item,
#             })

#         return articles
