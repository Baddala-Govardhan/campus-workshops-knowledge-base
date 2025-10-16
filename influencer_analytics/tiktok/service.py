from typing import Optional

from ..config import load_tiktok_config
from .api import get_follower_count_api
from .scrape import get_follower_count as get_follower_count_scrape


def get_follower_count(handle_or_url: str, *, prefer: str = "api_then_scrape") -> Optional[int]:
    """Get TikTok follower count by handle or profile URL.

    Strategy:
    - If prefer == "api_then_scrape": try web JSON API, then scrape fallback
    - If prefer == "scrape_only": only scrape
    - If prefer == "api_only": only API

    Auth: Reads env via load_tiktok_config() to support future official API use.
    """
    _ = load_tiktok_config()  # reserved for future official API integration

    prefer = prefer.lower().strip()
    if prefer == "scrape_only":
        return get_follower_count_scrape(handle_or_url)
    if prefer == "api_only":
        return get_follower_count_api(handle_or_url)

    # Default: try API-like web endpoints first, then scrape
    count = get_follower_count_api(handle_or_url)
    if isinstance(count, int):
        return count
    return get_follower_count_scrape(handle_or_url)
