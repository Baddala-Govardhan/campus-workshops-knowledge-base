from __future__ import annotations

import hashlib
import logging
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import List, Optional

import httpx

from ..models.profile import Profile, AudienceInsights
from ..models.post import Post, EngagementMetrics, VideoStats, CollaborationData
from ..models.common import ContentType, Distribution, Gender

logger = logging.getLogger(__name__)


@dataclass
class TikTokAuth:
    client_key: Optional[str]
    client_secret: Optional[str]
    access_token: Optional[str]


class BaseTikTokClient:
    def get_profile_by_handle(self, handle: str) -> Profile:
        raise NotImplementedError

    def get_profile_by_url(self, channel_url: str) -> Profile:
        raise NotImplementedError

    def list_posts(self, handle: str, limit: int = 30) -> List[Post]:
        raise NotImplementedError

    def get_audience_insights(self, handle: str) -> AudienceInsights | None:
        return None


class RealTikTokClient(BaseTikTokClient):
    """
    Skeleton for real TikTok API integrations.

    WARNING: TikTok offers multiple APIs (Open API, Business/Marketing API, Creator Marketplace).
    Endpoints and OAuth flows vary by product and permissions. Implement the following methods with
    the specific API you have access to. This class intentionally avoids scraping.
    """

    def __init__(self, auth: TikTokAuth, timeout_seconds: int = 30):
        self.auth = auth
        self.client = httpx.Client(timeout=timeout_seconds)

    def get_profile_by_handle(self, handle: str) -> Profile:
        raise NotImplementedError("Implement using TikTok API you are provisioned for.")

    def get_profile_by_url(self, channel_url: str) -> Profile:
        raise NotImplementedError("Implement using TikTok API you are provisioned for.")

    def list_posts(self, handle: str, limit: int = 30) -> List[Post]:
        raise NotImplementedError("Implement using TikTok API you are provisioned for.")

    def get_audience_insights(self, handle: str) -> AudienceInsights | None:
        return None


class MockTikTokClient(BaseTikTokClient):
    def __init__(self, seed: Optional[int] = None):
        self.random = random.Random(seed)

    def _seed_from_handle(self, handle: str) -> int:
        return int(hashlib.sha256(handle.encode()).hexdigest(), 16) % (2**32)

    def get_profile_by_handle(self, handle: str) -> Profile:
        self.random.seed(self._seed_from_handle(handle))
        follower_count = self.random.randint(10_000, 2_000_000)
        genders = [Gender.male, Gender.female, Gender.other]
        audience = AudienceInsights(
            age=Distribution(buckets={"13-17": 0.1, "18-24": 0.4, "25-34": 0.3, "35-44": 0.15, "45+": 0.05}).normalized(),
            gender=Distribution(buckets={g.value: self.random.random() for g in genders}).normalized(),
            location=Distribution(buckets={"US": 0.35, "GB": 0.1, "IN": 0.2, "CA": 0.07, "BR": 0.08, "DE": 0.05, "Other": 0.15}).normalized(),
        )
        return Profile(
            platform="tiktok",
            handle=handle,
            channel_url=f"https://www.tiktok.com/@{handle}",
            full_name=handle.title(),
            bio="Example creator in mock mode.",
            creator_age=self.random.randint(18, 40),
            creator_gender=self.random.choice(genders),
            creator_location=self.random.choice(["US", "GB", "IN", "CA", "BR"]),
            follower_count=follower_count,
            audience=audience,
        )

    def get_profile_by_url(self, channel_url: str) -> Profile:
        # extract handle from URL
        handle = channel_url.rstrip("/").split("@")[-1]
        return self.get_profile_by_handle(handle)

    def list_posts(self, handle: str, limit: int = 30) -> List[Post]:
        self.random.seed(self._seed_from_handle(handle) + 1)
        now = datetime.now(timezone.utc)
        posts: List[Post] = []
        for i in range(limit):
            created_at = now - timedelta(days=self.random.randint(1, 90), hours=self.random.randint(0, 23))
            post_type = self.random.choice([ContentType.video, ContentType.image, ContentType.carousel])
            likes = self.random.randint(100, 100_000)
            comments = self.random.randint(int(likes * 0.02), int(likes * 0.2))
            shares = self.random.randint(int(likes * 0.01), int(likes * 0.1))
            saves = self.random.randint(int(likes * 0.01), int(likes * 0.1))
            views = self.random.randint(max(likes * 2, 1000), likes * 20)
            impressions = int(views * self.random.uniform(1.0, 1.5))
            completion_rate = self.random.uniform(0.2, 0.95) if post_type == ContentType.video else None

            post_id = f"{handle}-{i}"
            url = f"https://www.tiktok.com/@{handle}/video/{self.random.randint(10**9, 10**10-1)}"
            media_urls = [f"https://cdn.example.com/{post_id}.mp4"] if post_type == ContentType.video else [
                f"https://cdn.example.com/{post_id}-1.jpg",
                f"https://cdn.example.com/{post_id}-2.jpg",
            ]

            posts.append(
                Post(
                    id=post_id,
                    url=url,
                    created_at=created_at,
                    type=post_type,
                    caption=f"Mock caption {i} for @{handle}",
                    media_urls=media_urls,
                    engagement=EngagementMetrics(likes=likes, comments=comments, shares=shares, saves=saves),
                    video=VideoStats(views=views, impressions=impressions, completion_rate=completion_rate) if post_type == ContentType.video else None,
                    collaboration=CollaborationData(
                        is_branded_content=self.random.random() < 0.2,
                        brand_names=[self.random.choice(["BrandA", "BrandB", "BrandC"])],
                        sponsor_tags=["#ad", "#sponsored"] if self.random.random() < 0.2 else [],
                    ),
                )
            )
        posts.sort(key=lambda p: p.created_at, reverse=True)
        return posts

    def get_audience_insights(self, handle: str) -> AudienceInsights | None:
        return self.get_profile_by_handle(handle).audience
