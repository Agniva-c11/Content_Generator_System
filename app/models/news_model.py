from typing import Optional, List
from pydantic import BaseModel

class NewsArticle(BaseModel):
    source: str
    title: str
    description: Optional[str]
    content: Optional[str]
    url: str
    image_url: Optional[str]
    video_url: Optional[str]
    published_at: Optional[str]
    author: Optional[str]
    category: Optional[str]
    raw: dict