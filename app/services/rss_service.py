import feedparser
from app.services.fetcher_base import NewsFetcher

class RSSService(NewsFetcher):

    def __init__(self):
        self.feeds = [
            "https://rss.cnn.com/rss/edition.rss",
            "https://feeds.bbci.co.uk/news/rss.xml",
            "https://www.aljazeera.com/xml/rss/all.xml"
        ]

    async def fetch(self):
        articles = []

        for feed_url in self.feeds:
            feed = feedparser.parse(feed_url)

            for entry in feed.entries:
                articles.append({
                    "source": "RSS",
                    "title": entry.get("title"),
                    "description": entry.get("summary"),
                    "content": entry.get("content")[0].value if "content" in entry else entry.get("summary"),
                    "url": entry.get("link"),
                    "image_url": entry.media_content[0]['url'] if hasattr(entry, "media_content") else None,
                    "video_url": entry.media_video[0]['url'] if hasattr(entry, "media_video") else None,
                    "published_at": entry.get("published"),
                    "author": entry.get("author"),
                    "category": entry.get("category"),
                    "raw": entry,
                })

        return articles
