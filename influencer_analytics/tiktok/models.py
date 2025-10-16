from typing import Optional

from pydantic import BaseModel


class TikTokUser(BaseModel):
    id: Optional[str] = None
    uniqueId: Optional[str] = None
    nickname: Optional[str] = None
    signature: Optional[str] = None


class TikTokUserStats(BaseModel):
    followerCount: Optional[int] = None
    followingCount: Optional[int] = None
    heart: Optional[int] = None
    heartCount: Optional[int] = None
    videoCount: Optional[int] = None
    friendCount: Optional[int] = None


class TikTokUserInfo(BaseModel):
    user: TikTokUser
    stats: TikTokUserStats
