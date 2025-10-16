from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class Gender(str, Enum):
    male = "male"
    female = "female"
    other = "other"
    unknown = "unknown"


class ContentType(str, Enum):
    video = "video"
    image = "image"
    carousel = "carousel"
    live = "live"
    unknown = "unknown"


class Distribution(BaseModel):
    # Maps bucket name (e.g., "18-24") or label (e.g., country code) to percentage (0..1)
    buckets: Dict[str, float] = Field(default_factory=dict)

    def normalized(self) -> "Distribution":
        total = sum(self.buckets.values())
        if total <= 0:
            return self
        return Distribution(buckets={k: v / total for k, v in self.buckets.items()})

    def top_n(self, n: int) -> List[tuple[str, float]]:
        return sorted(self.buckets.items(), key=lambda kv: kv[1], reverse=True)[:n]
