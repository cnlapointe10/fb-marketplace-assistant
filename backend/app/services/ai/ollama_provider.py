"""
Ollama provider for local/homelab AI inference.

Configure via environment:
  OLLAMA_BASE_URL=http://192.168.1.50:11434
  OLLAMA_MODEL=llava          # vision-capable model for identify_item
  OLLAMA_TEXT_MODEL=mistral   # text-only model for generate/analyze

The implementation uses the Ollama /api/generate endpoint with base64-encoded
images for vision tasks. Adjust prompts and model names to match your setup.
"""

from __future__ import annotations

import base64
import json
import re
from decimal import Decimal
from pathlib import Path

import httpx

from app.services.ai.base import AIProvider, ItemIdentification, ListingDraft, PricingAnalysis
from app.services.ai.prompts import (
    ANALYZE_PRICING_PROMPT,
    GENERATE_LISTING_PROMPT,
    IDENTIFY_ITEM_PROMPT,
)


def _encode_image(path: str) -> str:
    with open(path, "rb") as f:
        return base64.standard_b64encode(f.read()).decode()


def _extract_json(text: str) -> dict:
    """Extract first JSON object from a string (handles model preamble text)."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group())
    raise ValueError(f"No JSON found in response: {text[:200]}")


class OllamaProvider(AIProvider):
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "llava",
        text_model: str = "mistral",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.text_model = text_model

    async def _generate(self, prompt: str, model: str, images: list[str] | None = None) -> str:
        payload: dict = {"model": model, "prompt": prompt, "stream": False}
        if images:
            payload["images"] = images

        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(f"{self.base_url}/api/generate", json=payload)
            resp.raise_for_status()
            return resp.json()["response"]

    async def identify_item(
        self,
        image_paths: list[str],
        description: str | None = None,
    ) -> ItemIdentification:
        images = [_encode_image(p) for p in image_paths[:4]]
        prompt = IDENTIFY_ITEM_PROMPT.format(description=description or "Not provided")
        try:
            text = await self._generate(prompt, self.model, images)
            data = _extract_json(text)
        except Exception:
            return ItemIdentification(title="Unidentified Item", confidence=0.0)

        return ItemIdentification(
            title=str(data.get("title", "Unknown Item"))[:80],
            brand=data.get("brand"),
            model=data.get("model"),
            condition=data.get("condition"),
            category=data.get("category"),
            keywords=data.get("keywords", []),
            confidence=float(data.get("confidence", 0.4)),
        )

    async def generate_listing(
        self,
        item_data: dict,
        analysis_data: dict | None = None,
    ) -> ListingDraft:
        suggested_price = (
            analysis_data.get("recommended_listing_price") if analysis_data else "unknown"
        )
        prompt = GENERATE_LISTING_PROMPT.format(
            title=item_data.get("extracted_title", "Unknown"),
            brand=item_data.get("extracted_brand", "Unknown"),
            model=item_data.get("extracted_model", "Unknown"),
            condition=item_data.get("extracted_condition", "good"),
            category=item_data.get("estimated_category", "General"),
            suggested_price=suggested_price,
        )
        try:
            text = await self._generate(prompt, self.text_model)
            data = _extract_json(text)
        except Exception:
            return ListingDraft(
                title=item_data.get("extracted_title", "Item for Sale")[:80],
                description="Item in good condition. See photos for details.",
                price=Decimal("10"),
                category=item_data.get("estimated_category", "General"),
                condition="good",
            )

        def to_decimal(v: object) -> Decimal:
            try:
                return Decimal(str(v))
            except Exception:
                return Decimal("10")

        return ListingDraft(
            title=str(data.get("title", "Item for Sale"))[:80],
            description=str(data.get("description", "")),
            price=to_decimal(data.get("price", 10)),
            category=str(data.get("category", "General")),
            condition=str(data.get("condition", "good")),
            tags=data.get("tags", []),
            shipping_notes=data.get("shipping_notes"),
            pickup_notes=data.get("pickup_notes"),
        )

    async def analyze_pricing(
        self,
        item_data: dict,
        comp_prices: list[float],
    ) -> PricingAnalysis:
        comps_text = "\n".join(f"- ${p:.2f}" for p in comp_prices[:30]) or "No comps available"
        prompt = ANALYZE_PRICING_PROMPT.format(
            item_title=item_data.get("extracted_title", "Unknown"),
            condition=item_data.get("extracted_condition", "good"),
            comps_text=comps_text,
        )
        try:
            text = await self._generate(prompt, self.text_model)
            data = _extract_json(text)
        except Exception:
            avg = sum(comp_prices) / len(comp_prices) if comp_prices else 0
            market = Decimal(str(round(avg, 2)))
            return PricingAnalysis(
                estimated_market_value=market,
                recommended_listing_price=market,
                comp_count=len(comp_prices),
            )

        def to_decimal(v: object) -> Decimal | None:
            if v is None:
                return None
            try:
                return Decimal(str(v))
            except Exception:
                return None

        mv = to_decimal(data.get("estimated_market_value")) or Decimal("0")
        lp = to_decimal(data.get("recommended_listing_price")) or mv

        return PricingAnalysis(
            estimated_market_value=mv,
            recommended_listing_price=lp,
            estimated_profit=to_decimal(data.get("estimated_profit")),
            max_buy_price=to_decimal(data.get("max_buy_price")),
            deal_score=float(data.get("deal_score", 5.0)),
            confidence_score=float(data.get("confidence_score", 0.5)),
            reasoning=str(data.get("reasoning", "")),
            comp_count=len(comp_prices),
        )
