from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class Comment(BaseModel):
    id: str
    post_id: str
    author_handle: Optional[str] = None
    text: str
    like_count: int = 0
    reply_count: int = 0
    created_at: datetime
