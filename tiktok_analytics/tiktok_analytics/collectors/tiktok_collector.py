from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import List, Optional

from ..clients.tiktok import BaseTikTokClient
from ..models.profile import Profile
from ..models.post import Post

logger = logging.getLogger(__name__)


@dataclass
class TikTokCollected:
    profile: Profile
    posts: List[Post]


class TikTokCollector:
    def __init__(self, client: BaseTikTokClient):
        self.client = client

    def collect(self, handle: Optional[str] = None, channel_url: Optional[str] = None, limit_posts: int = 30) -> TikTokCollected:
        if not handle and not channel_url:
            raise ValueError("Either handle or channel_url must be provided")

        if handle:
            profile = self.client.get_profile_by_handle(handle)
        else:
            profile = self.client.get_profile_by_url(channel_url)  # type: ignore[arg-type]
            handle = profile.handle

        posts = self.client.list_posts(handle, limit=limit_posts)

        return TikTokCollected(profile=profile, posts=posts)
