import os
from dataclasses import dataclass
from typing import Optional

try:
    # Optional: load from .env if present
    from dotenv import load_dotenv  # type: ignore

    load_dotenv()
except Exception:
    pass


@dataclass
class TikTokAuthConfig:
    client_key: Optional[str]
    client_secret: Optional[str]
    access_token: Optional[str]


def load_tiktok_config() -> TikTokAuthConfig:
    """Load TikTok auth from environment variables.

    Environment variables:
    - TIKTOK_CLIENT_KEY
    - TIKTOK_CLIENT_SECRET
    - TIKTOK_ACCESS_TOKEN (optional; if present, used directly)
    """
    return TikTokAuthConfig(
        client_key=os.getenv("TIKTOK_CLIENT_KEY"),
        client_secret=os.getenv("TIKTOK_CLIENT_SECRET"),
        access_token=os.getenv("TIKTOK_ACCESS_TOKEN"),
    )
