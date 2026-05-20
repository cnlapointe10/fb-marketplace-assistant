from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass
class ItemIdentification:
    title: str
    brand: str | None = None
    model: str | None = None
    condition: str | None = None
    category: str | None = None
    keywords: list[str] = field(default_factory=list)
    confidence: float = 0.5


@dataclass
class ListingDraft:
    title: str
    description: str
    price: Decimal
    category: str
    condition: str
    tags: list[str] = field(default_factory=list)
    shipping_notes: str | None = None
    pickup_notes: str | None = None


@dataclass
class PricingAnalysis:
    estimated_market_value: Decimal
    recommended_listing_price: Decimal
    estimated_profit: Decimal | None = None
    max_buy_price: Decimal | None = None
    deal_score: float = 5.0
    confidence_score: float = 0.5
    reasoning: str = ""
    comp_count: int = 0


class AIProvider(ABC):
    @abstractmethod
    async def identify_item(
        self,
        image_paths: list[str],
        description: str | None = None,
    ) -> ItemIdentification: ...

    @abstractmethod
    async def generate_listing(
        self,
        item_data: dict,
        analysis_data: dict | None = None,
    ) -> ListingDraft: ...

    @abstractmethod
    async def analyze_pricing(
        self,
        item_data: dict,
        comp_prices: list[float],
    ) -> PricingAnalysis: ...
