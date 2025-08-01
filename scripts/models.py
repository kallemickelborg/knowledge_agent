from pydantic import BaseModel, HttpUrl
from typing import List, Optional, Dict, Any


class Source(BaseModel):
    type: str
    url: HttpUrl


class Interest(BaseModel):
    topic: str
    description: str
    domain: List[str]
    example_response: Optional[str] = None


class UserConfig(BaseModel):
    interests: List[Interest]
    filters: dict
    context: Optional[Dict[str, Any]] = None


class ContentItem(BaseModel):
    title: str
    url: HttpUrl
    content: str
    source_type: str
    relevance_score: Optional[float] = None
    interest: Optional[Interest] = None
    domain: Optional[List[str]] = None


class Summary(BaseModel):
    items: List[ContentItem]
    summary_text: str


class Trend(BaseModel):
    topic: str
    frequency: int
    description: Optional[str] = None


class NotionPayload(BaseModel):
    title: str
    content: str
    url: Optional[HttpUrl] = None
