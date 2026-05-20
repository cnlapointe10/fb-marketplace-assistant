import uuid

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.listing import GeneratedListing
from app.schemas.listing import ListingUpdate


class ListingService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_item_id(self, item_id: uuid.UUID) -> GeneratedListing | None:
        result = await self.db.execute(
            select(GeneratedListing).where(GeneratedListing.item_id == item_id)
        )
        return result.scalar_one_or_none()

    async def get_or_404(self, item_id: uuid.UUID) -> GeneratedListing:
        listing = await self.get_by_item_id(item_id)
        if listing is None:
            raise HTTPException(404, f"No listing found for item {item_id}")
        return listing

    async def update(
        self,
        item_id: uuid.UUID,
        listing_in: ListingUpdate,
        user_edited: bool = True,
    ) -> GeneratedListing:
        listing = await self.get_or_404(item_id)
        for field, value in listing_in.model_dump(exclude_unset=True).items():
            setattr(listing, field, value)
        if user_edited:
            listing.user_edited = True
        await self.db.flush()
        await self.db.refresh(listing)
        return listing

    async def create_or_replace(
        self,
        item_id: uuid.UUID,
        data: dict,
        preserve_if_user_edited: bool = True,
    ) -> GeneratedListing:
        existing = await self.get_by_item_id(item_id)
        if existing is not None:
            if preserve_if_user_edited and existing.user_edited:
                return existing
            await self.db.delete(existing)
            await self.db.flush()

        listing = GeneratedListing(item_id=item_id, **data)
        self.db.add(listing)
        await self.db.flush()
        await self.db.refresh(listing)
        return listing
