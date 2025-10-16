import json
import os
from typing import Iterable, List

try:
    from openai import AzureOpenAI  # type: ignore
except Exception:  # pragma: no cover - optional at runtime
    AzureOpenAI = None  # type: ignore


def _get_azure_openai_client():
    if AzureOpenAI is None:
        raise RuntimeError("openai package not installed. Add 'openai' to requirements.")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
    if not api_key or not endpoint:
        raise RuntimeError("Missing AZURE_OPENAI_API_KEY or AZURE_OPENAI_ENDPOINT in environment")
    return AzureOpenAI(api_key=api_key, api_version=api_version, azure_endpoint=endpoint)


def analyze_sentiment(texts: Iterable[str]) -> List[str]:
    """Return coarse sentiment labels [positive|neutral|negative] using Azure OpenAI.

    This is a minimal, synchronous helper intended as a building block. It uses
    a small prompt; for production, prefer batch inference and structured outputs.
    Requires env: AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT
    """
    client = _get_azure_openai_client()
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
    if not deployment:
        raise RuntimeError("Missing AZURE_OPENAI_DEPLOYMENT env variable")

    outputs: List[str] = []
    for text in texts:
        prompt = (
            "Classify the sentiment of the following text strictly as one of: "
            "positive, neutral, negative.\n\nText:\n" + (text or "")
        )
        resp = client.chat.completions.create(
            model=deployment,
            messages=[
                {"role": "system", "content": "You are a precise sentiment classifier."},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
            max_tokens=4,
        )
        label = (resp.choices[0].message.content or "").strip().lower()
        # Normalize to our 3 labels
        if "pos" in label:
            outputs.append("positive")
        elif "neg" in label:
            outputs.append("negative")
        else:
            outputs.append("neutral")
    return outputs


def summarize(texts: Iterable[str]) -> str:
    """Return a concise summary across texts using Azure OpenAI."""
    client = _get_azure_openai_client()
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
    if not deployment:
        raise RuntimeError("Missing AZURE_OPENAI_DEPLOYMENT env variable")

    joined = "\n\n".join(texts)
    resp = client.chat.completions.create(
        model=deployment,
        messages=[
            {"role": "system", "content": "You produce concise, factual summaries."},
            {"role": "user", "content": f"Summarize the following content in 5-7 bullet points.\n\n{joined}"},
        ],
        temperature=0.2,
        max_tokens=400,
    )
    return (resp.choices[0].message.content or "").strip()
