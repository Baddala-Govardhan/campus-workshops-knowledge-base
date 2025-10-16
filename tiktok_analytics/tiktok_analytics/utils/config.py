from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class AzureAISettings:
    api_key: Optional[str]
    endpoint: Optional[str]
    api_version: str
    deployment: str


@dataclass(frozen=True)
class TikTokSettings:
    client_key: Optional[str]
    client_secret: Optional[str]
    access_token: Optional[str]


@dataclass(frozen=True)
class AppSettings:
    log_level: str
    use_mock: bool
    request_timeout_seconds: int
    azure_ai: AzureAISettings
    tiktok: TikTokSettings

    @staticmethod
    def from_env() -> "AppSettings":
        log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        use_mock_str = os.getenv("USE_MOCK", "true").lower()
        use_mock = use_mock_str in {"1", "true", "yes"}
        timeout = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "30"))

        azure_ai = AzureAISettings(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-08-01-preview"),
            deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini"),
        )

        tiktok = TikTokSettings(
            client_key=os.getenv("TIKTOK_CLIENT_KEY"),
            client_secret=os.getenv("TIKTOK_CLIENT_SECRET"),
            access_token=os.getenv("TIKTOK_ACCESS_TOKEN"),
        )

        return AppSettings(
            log_level=log_level,
            use_mock=use_mock,
            request_timeout_seconds=timeout,
            azure_ai=azure_ai,
            tiktok=tiktok,
        )
