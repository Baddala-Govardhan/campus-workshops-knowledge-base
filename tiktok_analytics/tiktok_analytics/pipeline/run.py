from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Optional

from ..utils.config import AppSettings
from ..utils.logger import setup_logging
from ..clients.tiktok import MockTikTokClient, RealTikTokClient, TikTokAuth
from ..collectors.tiktok_collector import TikTokCollector
from ..analytics.metrics import compute_derived_metrics
from ..nlp.azure_ai import AzureAIClient
from ..models.report import InfluencerReport, AIInsights


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Generate TikTok influencer analytics report")
    parser.add_argument("--platform", default="tiktok", choices=["tiktok"], help="Platform name")
    parser.add_argument("--handle", help="Creator handle (without @)")
    parser.add_argument("--url", help="Creator channel URL")
    parser.add_argument("--limit-posts", type=int, default=30, help="Number of recent posts to analyze")
    parser.add_argument("--out", default="outputs/report.json", help="Path to output JSON report")

    args = parser.parse_args(argv)

    settings = AppSettings.from_env()
    setup_logging(settings.log_level)

    if not args.handle and not args.url:
        raise SystemExit("Provide --handle or --url")

    # Choose client
    if settings.use_mock:
        client = MockTikTokClient()
    else:
        auth = TikTokAuth(
            client_key=settings.tiktok.client_key,
            client_secret=settings.tiktok.client_secret,
            access_token=settings.tiktok.access_token,
        )
        client = RealTikTokClient(auth=auth, timeout_seconds=settings.request_timeout_seconds)

    collector = TikTokCollector(client)
    collected = collector.collect(handle=args.handle, channel_url=args.url, limit_posts=args.limit_posts)

    derived = compute_derived_metrics(collected.posts)

    ai_client = AzureAIClient(
        api_key=settings.azure_ai.api_key,
        endpoint=settings.azure_ai.endpoint,
        api_version=settings.azure_ai.api_version,
        deployment=settings.azure_ai.deployment,
    )
    ai_raw = ai_client.analyze(collected.posts)

    ai = AIInsights(**ai_raw) if ai_raw else AIInsights()

    totals = {
        "num_posts": len(collected.posts),
        "total_likes": sum(p.engagement.likes for p in collected.posts),
        "total_comments": sum(p.engagement.comments for p in collected.posts),
        "total_shares": sum(p.engagement.shares for p in collected.posts),
        "total_saves": sum(p.engagement.saves for p in collected.posts),
        "total_views": sum((p.video.views or 0) for p in collected.posts if p.video),
        "total_impressions": sum((p.video.impressions or 0) for p in collected.posts if p.video),
    }

    report = InfluencerReport(
        profile=collected.profile,
        posts=collected.posts,
        totals=totals,
        derived=derived,
        ai=ai,
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(report.model_dump(mode="json"), f, ensure_ascii=False, indent=2, default=str)

    logging.getLogger(__name__).info("Report written to %s", out_path)


if __name__ == "__main__":
    main()
