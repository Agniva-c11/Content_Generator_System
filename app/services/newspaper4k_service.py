from newspaper import Article
from app.services.fetcher_base import NewsFetcher

class Newspaper4kService(NewsFetcher):

    def __init__(self):
        self.urls = [
            "https://www.bbc.com/news",
            "https://www.cnn.com",
            "https://www.aljazeera.com",
        ]

    async def fetch(self):
        articles_data = []

        for url in self.urls:
            try:
                article = Article(url)
                article.download()
                article.parse()

                articles_data.append({
                    "source": "Newspaper4k",
                    "title": article.title,
                    "description": article.meta_description,
                    "content": article.text,
                    "url": url,
                    "image_url": article.top_image,
                    "video_url": None,
                    "published_at": article.publish_date.isoformat() if article.publish_date else None,
                    "author": ", ".join(article.authors),
                    "category": None,
                    "raw": {
                        "meta_keywords": article.meta_keywords,
                        "meta_data": article.meta_data,
                    }
                })
            except Exception as e:
                print("Error extracting:", e)

        return articles_data
