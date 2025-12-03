# from services.newsapi_service import NewsAPIService
from app.services.newspaper4k_service import Newspaper4kService
from app.services.rss_service import RSSService
from app.services.gdelt_service import GDELTService

from app.database import news_collection

class ScraperService:

    def __init__(self):
        self.scrapers = [
            # NewsAPIService(),
            Newspaper4kService(),
            RSSService(),
            GDELTService()
        ]

    async def run_all_scrapers(self):
        all_articles = []

        for scraper in self.scrapers:
            articles = await scraper.fetch()
            all_articles.extend(articles)

        if all_articles:
            news_collection.insert_many(all_articles)

        return {"stored": len(all_articles)}
