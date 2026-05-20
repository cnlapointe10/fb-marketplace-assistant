import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class DealAnalysisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    item_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    estimated_market_value: Decimal | None
    recommended_listing_price: Decimal | None
    estimated_profit: Decimal | None
    max_buy_price: Decimal | None
    deal_score: float | None
    confidence_score: float | None
    reasoning: str | None
    comp_count: int


class AnalysisTriggerResponse(BaseModel):
    task_id: str
    status: str = "queued"
