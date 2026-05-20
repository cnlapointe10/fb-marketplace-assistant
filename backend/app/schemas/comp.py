import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.comp import SearchSource, SearchStatus


class CompResultRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    comp_search_id: uuid.UUID
    created_at: datetime
    title: str
    price: Decimal
    shipping: Decimal | None
    sold_status: bool
    source_url: str | None
    source_name: str


class CompSearchRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    item_id: uuid.UUID
    created_at: datetime
    search_query: str
    source: SearchSource
    status: SearchStatus
    results: list[CompResultRead] = []
