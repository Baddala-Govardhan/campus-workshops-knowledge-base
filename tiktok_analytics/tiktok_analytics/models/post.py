from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, HttpUrl, Field

from .common import ContentType


class VideoStats(BaseModel):
    views: Optional[int] = None
    impressions: Optional[int] = None
    completion_rate: Optional[float] = None  # 0..1
    average_watch_time_seconds: Optional[float] = None


class EngagementMetrics(BaseModel):
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0

    def total_interactions(self) -> int:
        return self.likes + self.comments + self.shares + self.saves


class CollaborationData(BaseModel):
    is_branded_content: bool = False
    brand_names: List[str] = Field(default_factory=list)
    sponsor_tags: List[str] = Field(default_factory=list)


class Post(BaseModel):
    id: str
    url: Optional[HttpUrl] = None
    created_at: datetime
    type: ContentType = ContentType.video
    caption: Optional[str] = None
    media_urls: List[HttpUrl] = Field(default_factory=list)

    engagement: EngagementMetrics = Field(default_factory=EngagementMetrics)
    video: VideoStats | None = None
    collaboration: CollaborationData | None = None
