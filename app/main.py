from fastapi import FastAPI
from app.routers.news_router import router as news_router

app = FastAPI(title="News Scraper API", version="1.0.0")

app.include_router(news_router)

@app.get("/")
def home():
    return {"status": "News Scraper API Running"}   