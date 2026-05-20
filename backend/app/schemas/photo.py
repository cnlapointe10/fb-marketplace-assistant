import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PhotoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    item_id: uuid.UUID
    created_at: datetime
    file_path: str
    processed_path: str | None
    original_filename: str
    file_size: int
    metadata_json: dict | None
