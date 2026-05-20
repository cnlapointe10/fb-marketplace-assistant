import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, uuid_pk

if TYPE_CHECKING:
    from app.models.listing import GeneratedListing


class ExportBatchStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"


class ExportBatch(Base, TimestampMixin):
    __tablename__ = "export_batches"

    id: Mapped[uuid.UUID] = uuid_pk()
    export_path: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    row_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    template_used: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    status: Mapped[ExportBatchStatus] = mapped_column(
        Enum(ExportBatchStatus, name="exportbatchstatus"),
        default=ExportBatchStatus.pending,
        nullable=False,
    )

    listings: Mapped[list["GeneratedListing"]] = relationship(
        "GeneratedListing", back_populates="export_batch"
    )
