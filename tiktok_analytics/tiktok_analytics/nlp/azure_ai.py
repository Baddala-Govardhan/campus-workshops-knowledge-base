from __future__ import annotations

import logging
from typing import List, Optional, Dict

from openai import AzureOpenAI

from ..models.post import Post

logger = logging.getLogger(__name__)


class AzureAIClient:
    def __init__(self, api_key: Optional[str], endpoint: Optional[str], api_version: str, deployment: str):
        self.enabled = bool(api_key and endpoint)
        if self.enabled:
            self.client = AzureOpenAI(api_key=api_key, azure_endpoint=endpoint, api_version=api_version)
            self.deployment = deployment
        else:
            self.client = None
            self.deployment = ""

    def analyze(self, posts: List[Post]) -> Dict:
        if not self.enabled or not self.client:
            logger.warning("Azure AI not configured; returning empty AI insights")
            return {}

        # Prepare a compact context: recent captions and top engagement posts
        sorted_posts = sorted(posts, key=lambda p: p.engagement.total_interactions(), reverse=True)
        sample = sorted_posts[:8]
        captions = [p.caption or "" for p in sample]
        metrics_lines = [
            f"Post {i+1}: type={p.type.value}, likes={p.engagement.likes}, comments={p.engagement.comments}, shares={p.engagement.shares}, saves={p.engagement.saves}, views={p.video.views if p.video else 'NA'}"
            for i, p in enumerate(sample)
        ]

        system_prompt = (
            "You are an expert social media analyst. Assess content quality, style, voice, authenticity, and comments' authenticity. "
            "Provide concise, actionable insights with scores 0-100 for authenticity and comment quality."
        )
        user_prompt = (
            "Analyze the TikTok influencer below and return a compact JSON with keys: "
            "content_quality_style_notes, voice_communication_style_notes, content_authenticity_score, "
            "comment_quality_authenticity_score, sentiment (object with positive/neutral/negative fractions), collaboration_summary, summary.\n\n"
            f"Captions (most engaged first):\n- " + "\n- ".join(captions) + "\n\n"
            f"Metrics (most engaged first):\n" + "\n".join(metrics_lines) + "\n\n"
            "Scoring rules: 0=very poor, 100=excellent. Sentiment fractions should sum to ~1. Keep notes under 80 words each."
        )

        try:
            completion = self.client.chat.completions.create(
                model=self.deployment,
                temperature=0.2,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = completion.choices[0].message.content
            import json
            return json.loads(content)
        except Exception as e:
            logger.exception("Azure AI analysis failed: %s", e)
            return {}
