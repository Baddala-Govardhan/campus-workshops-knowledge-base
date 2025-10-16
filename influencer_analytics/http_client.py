import os
import random
import time
from typing import Any, Dict, Optional

import requests


_DEFAULT_USER_AGENTS = [
    # Desktop Chrome UAs
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_6_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]


def create_requests_session(random_user_agent: bool = True) -> requests.Session:
    session = requests.Session()
    user_agent = (
        random.choice(_DEFAULT_USER_AGENTS) if random_user_agent else _DEFAULT_USER_AGENTS[0]
    )
    session.headers.update(
        {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/ *;q=0.8",  # noqa: E231
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
        }
    )

    http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
    https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
    if http_proxy or https_proxy:
        session.proxies.update({
            k: v
            for k, v in {
                "http": http_proxy,
                "https": https_proxy or http_proxy,
            }.items()
            if v
        })

    session.timeout = 15  # type: ignore[attr-defined]
    return session


def request_text(
    session: requests.Session,
    url: str,
    *,
    headers: Optional[Dict[str, str]] = None,
    max_retries: int = 3,
    backoff_seconds: float = 0.8,
) -> str:
    last_error: Optional[Exception] = None
    for attempt in range(1, max_retries + 1):
        try:
            response = session.get(url, headers=headers, timeout=getattr(session, "timeout", 15))
            response.raise_for_status()
            return response.text
        except Exception as exc:  # noqa: PERF203
            last_error = exc
            if attempt < max_retries:
                time.sleep(backoff_seconds * attempt)
            else:
                raise
    # This is never reached, but keeps type-checkers happy
    if last_error:
        raise last_error
    raise RuntimeError("request_text: unknown error")


def request_json(
    session: requests.Session,
    url: str,
    *,
    headers: Optional[Dict[str, str]] = None,
    max_retries: int = 3,
    backoff_seconds: float = 0.8,
) -> Dict[str, Any]:
    last_error: Optional[Exception] = None
    for attempt in range(1, max_retries + 1):
        try:
            effective_headers = {"Accept": "application/json"}
            if headers:
                effective_headers.update(headers)
            response = session.get(url, headers=effective_headers, timeout=getattr(session, "timeout", 15))
            response.raise_for_status()
            return response.json()
        except Exception as exc:  # noqa: PERF203
            last_error = exc
            if attempt < max_retries:
                time.sleep(backoff_seconds * attempt)
            else:
                raise
    if last_error:
        raise last_error
    raise RuntimeError("request_json: unknown error")
