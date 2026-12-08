import hashlib
import json
import math
import re
from typing import Any, Dict, List, Optional, Type, TypeVar

import httpx
from pydantic import BaseModel

from app.core.config import get_settings

T = TypeVar("T", bound=BaseModel)


def deterministic_embedding(text: str, dims: int = 128) -> List[float]:
    """Deterministic unit-normalized feature hash embedding for offline / demo RAG."""
    vec = [0.0] * dims
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if not tokens:
        return vec
    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % dims
        sign = 1.0 if (digest[4] % 2 == 0) else -1.0
        weight = 1.0 + min(len(tok), 12) / 12.0
        vec[idx] += sign * weight
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


def cosine_similarity(a: Optional[List[float]], b: Optional[List[float]]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb)))


class GeminiProvider:
    """Server-side LLM and embedding provider abstraction with deterministic fallback."""

    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def is_live(self) -> bool:
        return self.settings.ai_live_enabled

    def embed_text(self, text: str) -> List[float]:
        if not self.is_live:
            return deterministic_embedding(text)
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.GEMINI_EMBEDDING_MODEL}:embedContent"
        )
        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.post(
                    url,
                    headers={"x-goog-api-key": self.settings.GEMINI_API_KEY},
                    json={"content": {"parts": [{"text": text[:6000]}]}},
                )
                resp.raise_for_status()
                values = resp.json().get("embedding", {}).get("values")
                if isinstance(values, list) and values:
                    return values
        except Exception:
            pass
        return deterministic_embedding(text)

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        schema_cls: Type[T],
    ) -> Optional[T]:
        if not self.is_live:
            return None
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.GEMINI_MODEL}:generateContent"
        )
        schema_json = json.dumps(schema_cls.model_json_schema(), indent=2)
        combined_prompt = (
            f"{system_prompt}\n\n"
            f"Return ONLY valid JSON conforming to this JSON Schema:\n{schema_json}\n\n"
            f"Task Input:\n{user_prompt}"
        )
        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(
                    url,
                    headers={"x-goog-api-key": self.settings.GEMINI_API_KEY},
                    json={
                        "contents": [{"parts": [{"text": combined_prompt}]}],
                        "generationConfig": {
                            "temperature": 0.15,
                            "responseMimeType": "application/json",
                        },
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                )
                if not text:
                    return None
                parsed = json.loads(text)
                return schema_cls.model_validate(parsed)
        except Exception:
            return None

    def generate_text(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        if not self.is_live:
            return None
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.GEMINI_MODEL}:generateContent"
        )
        try:
            with httpx.Client(timeout=25.0) as client:
                resp = client.post(
                    url,
                    headers={"x-goog-api-key": self.settings.GEMINI_API_KEY},
                    json={
                        "systemInstruction": {"parts": [{"text": system_prompt}]},
                        "contents": [{"parts": [{"text": user_prompt}]}],
                        "generationConfig": {"temperature": 0.2},
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                return (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
        except Exception:
            return None


gemini_provider = GeminiProvider()
