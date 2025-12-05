import asyncio
from datetime import datetime
from typing import List, Dict, Any
from playwright.async_api import async_playwright
from app.utils.helpers import clean_text
from app.utils.time_filter import is_recent  # <-- 24-hour filter


class PlaywrightScraper:
    """
    Scrapes JS-rendered web pages using Playwright.
    Filters only recent articles (24h) and limits to max 10 items.
    """

    # ----------------------- SINGLE PAGE SCRAPER -----------------------
    @staticmethod
    async def scrape_dynamic(url: str, timeout: int = 60000) -> Dict[str, Any]:
        """
        Scrapes a single URL with JS execution and extracts metadata.
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()

            try:
                await page.goto(url, timeout=timeout)
            except Exception:
                await page.goto(url, timeout=timeout, wait_until="domcontentloaded")

            # Get published date from meta tags
            publish_date = await page.evaluate("""
                () => (
                    document.querySelector('meta[property="article:published_time"]')?.content ||
                    document.querySelector('meta[name="pubdate"]')?.content ||
                    document.querySelector('meta[itemprop="datePublished"]')?.content ||
                    document.querySelector('time[datetime]')?.dateTime ||
                    document.querySelector('time')?.getAttribute('datetime')
                )
            """)

            try:
                if publish_date:
                    publish_date = datetime.fromisoformat(publish_date.replace("Z", ""))
            except Exception:
                publish_date = None

            # Skip if not recent news
            if not is_recent(publish_date):
                await browser.close()
                return None

            # Extract Title
            try:
                title = await page.title()
            except Exception:
                title = url

            # Extract Body Content
            try:
                content = await page.locator("body").inner_text()
            except Exception:
                content = await page.content()

            # Extract Media
            try:
                images = await page.locator("img").evaluate_all("els => els.map(e => e.src)")
            except Exception:
                images = []

            try:
                videos = await page.locator("video").evaluate_all("els => els.map(e => e.src)")
            except Exception:
                videos = []

            await browser.close()

            return {
                "source": "playwright",
                "title": title or url,
                "description": None,
                "content": clean_text(content),
                "url": url,
                "image_url": images[0] if images else None,
                "video_url": videos[0] if videos else None,
                "published_at": publish_date,
                "author": None,
                "category": None,
                "raw": {
                    "images": images,
                    "videos": videos,
                },
            }

    # ----------------------- MULTIPLE PAGE SCRAPER -----------------------
    async def fetch_urls(self, urls: List[str]) -> List[Dict[str, Any]]:
        """
        Scrapes multiple URLs using Playwright, filtered & limited.
        """
        tasks = [self.scrape_dynamic(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles = []
        for res in results:
            if isinstance(res, Exception) or res is None:
                continue
            articles.append(res)
            if len(articles) >= 10:
                break

        return articles

