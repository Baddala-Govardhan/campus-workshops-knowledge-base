from __future__ import annotations

import math
from collections import Counter
from datetime import datetime, timezone
from statistics import mean, pstdev
from typing import Dict, List, Optional

from ..models.post import Post
from ..models.report import DerivedMetrics


def _days_between(d1: datetime, d2: datetime) -> float:
    return abs((d2 - d1).total_seconds()) / 86400.0


def compute_derived_metrics(posts: List[Post]) -> DerivedMetrics:
    if not posts:
        return DerivedMetrics()

    interactions = [p.engagement.total_interactions() for p in posts]
    avg_interactions = mean(interactions) if interactions else None

    like_to_view_ratios: List[float] = []
    share_velocities: List[float] = []

    now = datetime.now(timezone.utc)
    for p in posts:
        if p.video and p.video.views and p.video.views > 0:
            like_to_view_ratios.append(p.engagement.likes / p.video.views)
        # share velocity = shares per day since posted
        days_since = max(_days_between(now, p.created_at), 0.25)
        share_velocities.append(p.engagement.shares / days_since)

    like_to_view_ratio = mean(like_to_view_ratios) if like_to_view_ratios else None
    share_velocity_per_day = mean(share_velocities) if share_velocities else None

    content_type_counts = Counter([p.type.value for p in posts])
    total_posts = sum(content_type_counts.values())
    content_type_distribution = {k: v / total_posts for k, v in content_type_counts.items()} if total_posts else {}

    # posting frequency: posts per week over the time span
    sorted_posts = sorted(posts, key=lambda p: p.created_at)
    span_days = max(_days_between(sorted_posts[0].created_at, sorted_posts[-1].created_at), 1.0)
    posting_frequency_per_week = (len(posts) / span_days) * 7.0

    # consistency index: based on stddev of inter-post intervals (lower stddev => more consistent)
    intervals = [_days_between(sorted_posts[i].created_at, sorted_posts[i - 1].created_at) for i in range(1, len(sorted_posts))]
    if intervals:
        std_dev = pstdev(intervals)
        # normalize into 0..1 score, heuristic: map 0 days stddev => 1.0, 14 days stddev => 0
        consistency = max(0.0, 1.0 - (std_dev / 14.0))
    else:
        consistency = None

    return DerivedMetrics(
        average_interactions_per_media=avg_interactions,
        like_to_view_ratio=like_to_view_ratio,
        share_velocity_per_day=share_velocity_per_day,
        content_type_distribution=content_type_distribution,
        posting_frequency_per_week=posting_frequency_per_week,
        posting_consistency_index=consistency,
    )
