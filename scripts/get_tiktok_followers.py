#!/usr/bin/env python3
import argparse
import json
import os
from typing import Optional

try:
    from dotenv import load_dotenv  # type: ignore

    load_dotenv()
except Exception:
    pass

from influencer_analytics.tiktok.service import get_follower_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch TikTok follower count for a handle or profile URL")
    parser.add_argument("handle_or_url", help="TikTok handle (with or without @) or full profile URL")
    parser.add_argument(
        "--prefer",
        default="api_then_scrape",
        choices=["api_then_scrape", "scrape_only", "api_only"],
        help="Fetch strategy",
    )
    args = parser.parse_args()

    count: Optional[int] = get_follower_count(args.handle_or_url, prefer=args.prefer)

    result = {
        "platform": "tiktok",
        "input": args.handle_or_url,
        "follower_count": count,
    }
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
