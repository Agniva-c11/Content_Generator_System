import asyncio
from playwright.async_api import async_playwright
from typing import List, Dict, Any
from app.utils.helpers import clean_text

class PlaywrightScraper:
    """
    Provides methods to scrape pages that require JS rendering.
    """

    @staticmethod
    async def scrape_dynamic(url: str, timeout: int = 60000) -> Dict[str, Any]:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            try:
                await page.goto(url, timeout=timeout)
            except Exception:
                # try without waiting for full load
                await page.goto(url, timeout=timeout, wait_until="domcontentloaded")

            title = await page.title()
            # inner_text may be large; keep as is
            try:
                content = await page.locator("body").inner_text()
            except Exception:
                content = await page.content()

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
                "published_at": None,
                "author": None,
                "category": None,
                "raw": {
                    "images": images,
                    "videos": videos,
                },
            }

    async def fetch_urls(self, urls: List[str]) -> List[Dict[str, Any]]:
        tasks = [self.scrape_dynamic(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles = []
        for r in results:
            if isinstance(r, Exception):
                continue
            articles.append(r)
        return articles
