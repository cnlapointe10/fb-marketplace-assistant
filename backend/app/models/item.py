import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, Float, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, uuid_pk

if TYPE_CHECKING:
    from app.models.analysis import DealAnalysis
    from app.models.comp import CompSearch
    from app.models.listing import GeneratedListing
    from app.models.photo import Photo


class ItemStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    analyzed = "analyzed"
    listed = "listed"
    exported = "exported"
    archived = "archived"


class Item(Base, TimestampMixin):
    __tablename__ = "items"

    id: Mapped[uuid.UUID] = uuid_pk()
    status: Mapped[ItemStatus] = mapped_column(
        Enum(ItemStatus, name="itemstatus"), default=ItemStatus.pending, nullable=False
    )
    raw_description: Mapped[str | None] = mapped_column(Text)
    extracted_title: Mapped[str | None] = mapped_column(String(200))
    extracted_brand: Mapped[str | None] = mapped_column(String(100))
    extracted_model: Mapped[str | None] = mapped_column(String(100))
    extracted_condition: Mapped[str | None] = mapped_column(String(50))
    estimated_category: Mapped[str | None] = mapped_column(String(100))
    ai_confidence: Mapped[float | None] = mapped_column(Float)

    photos: Mapped[list["Photo"]] = relationship(
        "Photo", back_populates="item", cascade="all, delete-orphan"
    )
    comp_searches: Mapped[list["CompSearch"]] = relationship(
        "CompSearch", back_populates="item", cascade="all, delete-orphan"
    )
    analysis: Mapped["DealAnalysis | None"] = relationship(
        "DealAnalysis", back_populates="item", uselist=False, cascade="all, delete-orphan"
    )
    listing: Mapped["GeneratedListing | None"] = relationship(
        "GeneratedListing", back_populates="item", uselist=False, cascade="all, delete-orphan"
    )
