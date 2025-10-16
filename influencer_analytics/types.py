from typing import Optional

from pydantic import BaseModel


class CreatorProfileBasic(BaseModel):
    platform: str
    handle: str
    profile_url: str
    full_name: Optional[str] = None
    bio: Optional[str] = None
    follower_count: Optional[int] = None
    following_count: Optional[int] = None
    likes_count: Optional[int] = None
