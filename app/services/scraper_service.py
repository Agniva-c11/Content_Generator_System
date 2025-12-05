from app.services.rss_service import RSSService
from app.services.playwright_service import PlaywrightScraper
from app.services.firecrawl_service import FirecrawlScraper
from app.database import news_collection
from app.utils.helpers import clean_text
import asyncio
import os

class ScraperService:
    """
    Orchestrates all scrapers and returns aggregated article list.
    Provides `run_all_scrapers()` which is awaited by the router.
    """

    def __init__(self):
        # instantiate services
        self.rss = RSSService()
        self.playwright = PlaywrightScraper()
        # Firecrawl requires API key present in env
        api_key = os.getenv("FIRECRAWL_API_KEY")
        self.firecrawl = FirecrawlScraper(api_key=api_key) if api_key else None

        # small lists of pages to run dynamic/static extractors on
        self.dynamic_urls = [
            "https://www.aljazeera.com/news/2024/12/04/us-sanctions-latest",
            "https://www.bbc.com/news/world-us-canada-67012345"
        ]
        self.firecrawl_urls = [
            "https://www.cnn.com/2024/12/06/politics/biden-ukraine-deal/index.html",
            "https://www.bbc.com/news/live/world-middle-east-60967866"
        ]if self.firecrawl else []

    async def run_all_scrapers(self):
        """
        Run all scrapers concurrently, normalize and optionally persist results.
        Returns aggregated list of article dicts.
        """
        tasks = [
            self.rss.fetch()
        ]

        # Playwright dynamic scraping (if any)
        if self.dynamic_urls:
            tasks.append(self.playwright.fetch_urls(self.dynamic_urls))

        # Firecrawl (if available)
        if self.firecrawl:
            tasks.append(self.firecrawl.fetch_urls(self.firecrawl_urls))

        # run all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # flatten results and filter out exceptions
        aggregated = []
        for r in results:
            if isinstance(r, Exception):
                # Optionally log r
                print(f"!!! SCRAPER FAILED: {type(r).__name__}: {r}")
                continue
            if isinstance(r, list):
                if not r:
                    print("!!! SCRAPER RETURNED EMPTY LIST")
                for article in r:
                    
                    # 🔍 Debug null/invalid items returned by scrapers
                    if isinstance(article, Exception) or article is None:
                        print("⚠️ Firecrawl/Playwright returned None or error:", article)
                        continue

                    # basic normalization/cleanup
                    article["title"] = article.get("title") or article.get("url")
                    article["description"] = clean_text(article.get("description"))
                    article["content"] = clean_text(article.get("content"))
                    aggregated.append(article)
            elif isinstance(r, dict):
                aggregated.append(r)

        # Optionally insert into MongoDB (avoid duplicates by url)
        # We'll attempt to upsert by url to avoid duplicates
        for art in aggregated:
            url = art.get("url")
            if not url:
                continue
            
            try:
                # Attempt to insert/update the article
                news_collection.update_one(
                    {"url": url}, 
                    {"$set": art}, 
                    upsert=True
                )
            except Exception as e:
                # 💥 CRITICAL: Print the error to see what went wrong
                print(f"!!! MONGODB ERROR saving URL {url}: {e}")
                continue
        
        return aggregated

