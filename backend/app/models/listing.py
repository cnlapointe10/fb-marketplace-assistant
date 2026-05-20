import enum
import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, uuid_pk

if TYPE_CHECKING:
    from app.models.export import ExportBatch
    from app.models.item import Item


class ConditionEnum(str, enum.Enum):
    new = "new"
    like_new = "like_new"
    good = "good"
    fair = "fair"
    poor = "poor"


class ExportStatus(str, enum.Enum):
    draft = "draft"
    queued = "queued"
    exported = "exported"


class GeneratedListing(Base, TimestampMixin):
    __tablename__ = "generated_listings"

    id: Mapped[uuid.UUID] = uuid_pk()
    item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("items.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    generated_title: Mapped[str] = mapped_column(String(80), nullable=False)
    generated_description: Mapped[str] = mapped_column(Text, nullable=False)
    generated_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    condition: Mapped[ConditionEnum] = mapped_column(
        Enum(ConditionEnum, name="conditionenum"), nullable=False
    )
    tags: Mapped[list[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    shipping_notes: Mapped[str | None] = mapped_column(Text)
    pickup_notes: Mapped[str | None] = mapped_column(Text)
    export_status: Mapped[ExportStatus] = mapped_column(
        Enum(ExportStatus, name="exportstatus"),
        default=ExportStatus.draft,
        nullable=False,
    )
    user_edited: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    export_batch_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("export_batches.id", ondelete="SET NULL")
    )

    item: Mapped["Item"] = relationship("Item", back_populates="listing")
    export_batch: Mapped["ExportBatch | None"] = relationship(
        "ExportBatch", back_populates="listings"
    )
