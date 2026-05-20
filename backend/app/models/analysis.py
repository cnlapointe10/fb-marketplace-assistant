import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, Integer, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, uuid_pk

if TYPE_CHECKING:
    from app.models.item import Item


class DealAnalysis(Base, TimestampMixin):
    __tablename__ = "deal_analyses"

    id: Mapped[uuid.UUID] = uuid_pk()
    item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("items.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    estimated_market_value: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    recommended_listing_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    estimated_profit: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    max_buy_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    deal_score: Mapped[float | None] = mapped_column(Float)
    confidence_score: Mapped[float | None] = mapped_column(Float)
    reasoning: Mapped[str | None] = mapped_column(Text)
    comp_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    item: Mapped["Item"] = relationship("Item", back_populates="analysis")
