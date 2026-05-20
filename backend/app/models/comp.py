import enum
import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, uuid_pk

if TYPE_CHECKING:
    from app.models.item import Item


class SearchSource(str, enum.Enum):
    ebay_active = "ebay_active"
    ebay_sold = "ebay_sold"
    retail = "retail"
    manual = "manual"


class SearchStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"


class CompSearch(Base, TimestampMixin):
    __tablename__ = "comp_searches"

    id: Mapped[uuid.UUID] = uuid_pk()
    item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("items.id", ondelete="CASCADE"), nullable=False
    )
    search_query: Mapped[str] = mapped_column(String(500), nullable=False)
    source: Mapped[SearchSource] = mapped_column(
        Enum(SearchSource, name="searchsource"), nullable=False
    )
    status: Mapped[SearchStatus] = mapped_column(
        Enum(SearchStatus, name="searchstatus"),
        default=SearchStatus.pending,
        nullable=False,
    )

    item: Mapped["Item"] = relationship("Item", back_populates="comp_searches")
    results: Mapped[list["CompResult"]] = relationship(
        "CompResult", back_populates="comp_search", cascade="all, delete-orphan"
    )


class CompResult(Base, TimestampMixin):
    __tablename__ = "comp_results"

    id: Mapped[uuid.UUID] = uuid_pk()
    comp_search_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("comp_searches.id", ondelete="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    shipping: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    sold_status: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(1000))
    source_name: Mapped[str] = mapped_column(String(100), nullable=False)

    comp_search: Mapped["CompSearch"] = relationship("CompSearch", back_populates="results")
