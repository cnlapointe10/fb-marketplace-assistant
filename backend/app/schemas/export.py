import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.export import ExportBatchStatus


class ExportBatchCreate(BaseModel):
    listing_ids: list[uuid.UUID]


class ExportBatchRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    export_path: str
    row_count: int
    template_used: str
    status: ExportBatchStatus


class ExportTaskResponse(BaseModel):
    batch_id: uuid.UUID
    task_id: str
    status: str = "queued"
