"""Influencer analytics core package.

Exports convenience functions for common tasks.
"""
from .tiktok.service import get_follower_count

__all__ = [
    "get_follower_count",
]

__version__ = "0.1.0"
