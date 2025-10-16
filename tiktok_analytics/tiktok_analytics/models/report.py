from __future__ import annotations

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from .profile import Profile
from .post import Post


class DerivedMetrics(BaseModel):
    average_interactions_per_media: Optional[float] = None
    like_to_view_ratio: Optional[float] = None
    share_velocity_per_day: Optional[float] = None
    content_type_distribution: Dict[str, float] = Field(default_factory=dict)
    posting_frequency_per_week: Optional[float] = None
    posting_consistency_index: Optional[float] = None  # 0..1 higher is more consistent


class AIInsights(BaseModel):
    content_quality_style_notes: Optional[str] = None
    voice_communication_style_notes: Optional[str] = None
    content_authenticity_score: Optional[int] = None  # 0..100
    comment_quality_authenticity_score: Optional[int] = None  # 0..100
    sentiment: Dict[str, float] = Field(default_factory=dict)  # pos/neu/neg fractions
    collaboration_summary: Optional[str] = None
    summary: Optional[str] = None


class InfluencerReport(BaseModel):
    profile: Profile
    posts: List[Post]

    totals: Dict[str, Any] = Field(default_factory=dict)
    derived: DerivedMetrics = Field(default_factory=DerivedMetrics)
    ai: AIInsights = Field(default_factory=AIInsights)
