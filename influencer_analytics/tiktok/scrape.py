import json
import re
from typing import Any, Dict, Optional

import requests
from bs4 import BeautifulSoup  # type: ignore

from ..http_client import create_requests_session, request_text
from ..utils import build_profile_url_from_handle, extract_handle_from_input


_SIGI_STATE_RE = re.compile(
    r"<script[^>]+id=\"SIGI_STATE\"[^>]*>(?P<json>{[\s\S]*?})</script>",
    re.IGNORECASE,
)


def _extract_sigi_state(html: str) -> Optional[Dict[str, Any]]:
    match = _SIGI_STATE_RE.search(html)
    if not match:
        # Fallback: try to find JSON script tag heuristically
        soup = BeautifulSoup(html, "lxml")
        script = soup.find("script", {"id": "SIGI_STATE"})
        if not script or not script.text:
            return None
        try:
            return json.loads(script.text)
        except Exception:
            return None
    try:
        return json.loads(match.group("json"))
    except Exception:
        return None


def _stats_from_user_module(sigi: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    user_module = sigi.get("UserModule") or sigi.get("userModule")
    if not isinstance(user_module, dict):
        return None
    stats_by_id = user_module.get("stats")
    if isinstance(stats_by_id, dict):
        # Return first stats block
        for _uid, stats in stats_by_id.items():
            if isinstance(stats, dict):
                return stats
    # Sometimes it's under userInfo
    user_info = user_module.get("userInfo")
    if isinstance(user_info, dict):
        stats = user_info.get("stats")
        if isinstance(stats, dict):
            return stats
    return None


def _stats_from_user_page(sigi: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    user_page = sigi.get("UserPage") or sigi.get("userPage")
    if not isinstance(user_page, dict):
        return None
    user_info = user_page.get("userInfo")
    if isinstance(user_info, dict):
        stats = user_info.get("stats")
        if isinstance(stats, dict):
            return stats
    return None


def get_profile_html(handle_or_url: str, session: Optional[requests.Session] = None) -> str:
    handle = extract_handle_from_input(handle_or_url)
    url = build_profile_url_from_handle(handle)
    sess = session or create_requests_session()
    headers = {
        "Referer": "https://www.tiktok.com/",
    }
    return request_text(sess, url, headers=headers)


def get_follower_count_from_html(html: str) -> Optional[int]:
    sigi = _extract_sigi_state(html)
    if not sigi:
        return None
    for extractor in (_stats_from_user_module, _stats_from_user_page):
        stats = extractor(sigi)
        if stats and isinstance(stats.get("followerCount"), (int, float)):
            return int(stats["followerCount"])  # type: ignore[call-overload]
    # Fallback: quick regex for followerCount
    m = re.search(r"\"followerCount\"\s*:\s*(\d+)", html)
    if m:
        try:
            return int(m.group(1))
        except Exception:
            return None
    return None


def get_follower_count(handle_or_url: str) -> Optional[int]:
    html = get_profile_html(handle_or_url)
    return get_follower_count_from_html(html)
