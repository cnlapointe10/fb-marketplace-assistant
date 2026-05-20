import uuid
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

from app.models.item import ItemStatus
from app.schemas.photo import PhotoRead
from app.schemas.analysis import DealAnalysisRead
from app.schemas.listing import ListingRead

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class ItemCreate(BaseModel):
    raw_description: str | None = None


class ItemUpdate(BaseModel):
    raw_description: str | None = None
    status: ItemStatus | None = None
    extracted_title: str | None = None
    extracted_brand: str | None = None
    extracted_model: str | None = None
    extracted_condition: str | None = None
    estimated_category: str | None = None


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    status: ItemStatus
    raw_description: str | None
    extracted_title: str | None
    extracted_brand: str | None
    extracted_model: str | None
    extracted_condition: str | None
    estimated_category: str | None
    ai_confidence: float | None


class ItemDetail(ItemRead):
    photos: list[PhotoRead] = []
    analysis: DealAnalysisRead | None = None
    listing: ListingRead | None = None
