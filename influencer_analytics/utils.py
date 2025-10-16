import re
from typing import Optional


_TIKTOK_PROFILE_RE = re.compile(r"https?://(www\.)?tiktok\.com/@(?P<handle>[A-Za-z0-9._]+)")


def extract_handle_from_input(handle_or_url: str) -> str:
    """Return a normalized TikTok handle from either a handle or profile URL."""
    candidate = handle_or_url.strip()
    match = _TIKTOK_PROFILE_RE.match(candidate)
    if match:
        return match.group("handle")
    return candidate.lstrip("@").strip()


def build_profile_url_from_handle(handle: str) -> str:
    return f"https://www.tiktok.com/@{handle}"


def to_int_safe(value: Optional[object]) -> Optional[int]:
    if value is None:
        return None
    try:
        return int(value)  # type: ignore[arg-type]
    except Exception:
        return None
