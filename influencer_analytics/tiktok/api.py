from typing import Any, Dict, Optional, Tuple

import requests

from ..http_client import create_requests_session, request_json
from ..utils import extract_handle_from_input


def _try_user_detail_api(session: requests.Session, handle: str) -> Tuple[Optional[int], Optional[Dict[str, Any]]]:
    # Unofficial web API endpoint commonly used by the site
    url = f"https://www.tiktok.com/api/user/detail/?uniqueId={handle}"
    headers = {
        "Referer": f"https://www.tiktok.com/@{handle}",
        "Accept": "application/json",
    }
    try:
        data = request_json(session, url, headers=headers)
        user_info = data.get("userInfo") if isinstance(data, dict) else None
        if isinstance(user_info, dict):
            stats = user_info.get("stats")
            if isinstance(stats, dict) and isinstance(stats.get("followerCount"), (int, float)):
                return int(stats["followerCount"]), user_info
    except Exception:
        pass
    return None, None


def _try_share_user_node(session: requests.Session, handle: str) -> Tuple[Optional[int], Optional[Dict[str, Any]]]:
    # Legacy endpoint used by share pages
    url = f"https://www.tiktok.com/node/share/user/@{handle}"
    headers = {
        "Referer": f"https://www.tiktok.com/@{handle}",
        "Accept": "application/json",
    }
    try:
        data = request_json(session, url, headers=headers)
        user_info = data.get("userInfo") if isinstance(data, dict) else None
        if isinstance(user_info, dict):
            stats = user_info.get("stats")
            if isinstance(stats, dict) and isinstance(stats.get("followerCount"), (int, float)):
                return int(stats["followerCount"]), user_info
    except Exception:
        pass
    return None, None


def get_follower_count_api(handle_or_url: str) -> Optional[int]:
    """Attempt to fetch follower count using web JSON APIs without login.

    This does not require OAuth and may be subject to rate limiting or changes.
    """
    session = create_requests_session()
    handle = extract_handle_from_input(handle_or_url)

    for fn in (_try_user_detail_api, _try_share_user_node):
        count, _payload = fn(session, handle)
        if isinstance(count, int):
            return count
    return None
