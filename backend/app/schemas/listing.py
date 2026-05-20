import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, field_validator

from app.models.listing import ConditionEnum, ExportStatus


class ListingUpdate(BaseModel):
    generated_title: str | None = None
    generated_description: str | None = None
    generated_price: Decimal | None = None
    category: str | None = None
    condition: ConditionEnum | None = None
    tags: list[str] | None = None
    shipping_notes: str | None = None
    pickup_notes: str | None = None

    @field_validator("generated_title")
    @classmethod
    def title_max_length(cls, v: str | None) -> str | None:
        if v is not None and len(v) > 80:
            raise ValueError("Title must be 80 characters or fewer (Facebook Marketplace limit)")
        return v


class ListingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    item_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    generated_title: str
    generated_description: str
    generated_price: Decimal
    category: str
    condition: ConditionEnum
    tags: list[str]
    shipping_notes: str | None
    pickup_notes: str | None
    export_status: ExportStatus
    user_edited: bool
    export_batch_id: uuid.UUID | None


class GenerateListingResponse(BaseModel):
    task_id: str
    status: str = "queued"
