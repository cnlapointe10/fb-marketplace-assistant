from __future__ import annotations

import base64
import json
from decimal import Decimal
from pathlib import Path

from openai import AsyncOpenAI

from app.services.ai.base import AIProvider, ItemIdentification, ListingDraft, PricingAnalysis
from app.services.ai.prompts import (
    ANALYZE_PRICING_PROMPT,
    GENERATE_LISTING_PROMPT,
    IDENTIFY_ITEM_PROMPT,
)

MAX_IMAGES = 4


def _encode_image(path: str) -> str:
    with open(path, "rb") as f:
        return base64.standard_b64encode(f.read()).decode()


def _image_media_type(path: str) -> str:
    suffix = Path(path).suffix.lower()
    return {"jpg": "image/jpeg", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".png": "image/png", ".webp": "image/webp"}.get(suffix, "image/jpeg")


class OpenAIProvider(AIProvider):
    def __init__(self, api_key: str, model: str = "gpt-4o") -> None:
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def identify_item(
        self,
        image_paths: list[str],
        description: str | None = None,
    ) -> ItemIdentification:
        content: list[dict] = [
            {
                "type": "text",
                "text": IDENTIFY_ITEM_PROMPT.format(description=description or "Not provided"),
            }
        ]
        for path in image_paths[:MAX_IMAGES]:
            media_type = _image_media_type(path)
            content.append(
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{media_type};base64,{_encode_image(path)}",
                        "detail": "high",
                    },
                }
            )

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": content}],
            response_format={"type": "json_object"},
            max_tokens=1000,
            temperature=0.1,
        )
        data = json.loads(response.choices[0].message.content)
        return ItemIdentification(
            title=str(data.get("title", "Unknown Item"))[:80],
            brand=data.get("brand"),
            model=data.get("model"),
            condition=data.get("condition"),
            category=data.get("category"),
            keywords=data.get("keywords", []),
            confidence=float(data.get("confidence", 0.5)),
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
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_tokens=800,
            temperature=0.3,
        )
        data = json.loads(response.choices[0].message.content)
        return ListingDraft(
            title=str(data.get("title", "Item for Sale"))[:80],
            description=str(data.get("description", "")),
            price=Decimal(str(data.get("price", 10))),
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
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_tokens=600,
            temperature=0.1,
        )
        data = json.loads(response.choices[0].message.content)

        def to_decimal(val: object) -> Decimal | None:
            if val is None:
                return None
            return Decimal(str(val))

        market_val = to_decimal(data.get("estimated_market_value")) or Decimal("0")
        listing_price = to_decimal(data.get("recommended_listing_price")) or market_val

        return PricingAnalysis(
            estimated_market_value=market_val,
            recommended_listing_price=listing_price,
            estimated_profit=to_decimal(data.get("estimated_profit")),
            max_buy_price=to_decimal(data.get("max_buy_price")),
            deal_score=float(data.get("deal_score", 5.0)),
            confidence_score=float(data.get("confidence_score", 0.5)),
            reasoning=str(data.get("reasoning", "")),
            comp_count=len(comp_prices),
        )
