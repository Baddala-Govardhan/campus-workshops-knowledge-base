from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, HttpUrl

from .common import Gender, Distribution


class AudienceInsights(BaseModel):
    age: Distribution | None = None
    gender: Distribution | None = None
    location: Distribution | None = None  # e.g., country code -> percent


class Profile(BaseModel):
    platform: str
    handle: str
    channel_url: Optional[HttpUrl] = None

    full_name: Optional[str] = None
    bio: Optional[str] = None

    creator_age: Optional[int] = None
    creator_gender: Optional[Gender] = None
    creator_location: Optional[str] = None

    follower_count: Optional[int] = None

    audience: Optional[AudienceInsights] = None
