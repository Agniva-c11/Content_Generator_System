from fastapi import APIRouter
from app.services.scraper_service import ScraperService
from app.database import news_collection

router = APIRouter(prefix="/news", tags=["News"])

@router.get("/scrape")
async def scrape_news():
    service = ScraperService()
    result = await service.run_all_scrapers()
    return result

@router.get("/all")
async def get_all_news():
    return list(news_collection.find({}, {"_id": 0}))
